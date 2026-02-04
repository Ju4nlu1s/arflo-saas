import os
import stripe
from flask import Blueprint, request, redirect, url_for, flash, jsonify, render_template, abort
from flask_login import current_user, login_required
from functools import wraps
from datetime import datetime
from models import db, User  # Importar de tu archivo models.py

payment_bp = Blueprint('payment', __name__)

# Configuración de Stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET')

# --- TAREA 3: El Decorador de Protección ---
def subscription_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 1. Verificar si está logueado
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        
        # 2. Verificar estado y fecha
        is_active = current_user.subscription_status == 'active'
        
        # Verificar fecha (manejar caso donde sea None)
        has_time_left = False
        if current_user.subscription_end_date:
            has_time_left = current_user.subscription_end_date > datetime.utcnow()
        
        if not is_active or not has_time_left:
            flash("Tu suscripción ha expirado o no está activa. Por favor renueva.", "warning")
            return redirect(url_for('payment.pricing'))
            
        return f(*args, **kwargs)
    return decorated_function

# --- TAREA 4: Vista de Precios (Render) ---
@payment_bp.route('/pricing')
def pricing():
    return render_template('pricing.html')

# --- TAREA 1: Crear Sesión de Checkout ---
@payment_bp.route('/create-checkout-session', methods=['POST'])
@login_required
def create_checkout_session():
    price_id = request.form.get('price_id')
    
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            # CRÍTICO: Vinculamos la sesión al ID de tu usuario en BD
            client_reference_id=str(current_user.id), 
            # Si el usuario ya tiene ID de Stripe, lo reutilizamos para no duplicarlo en Stripe
            customer=current_user.stripe_customer_id if current_user.stripe_customer_id else None,
            line_items=[
                {
                    'price': price_id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=url_for('main.dashboard', _external=True) + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=url_for('payment.pricing', _external=True),
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        flash(f"Error al conectar con Stripe: {str(e)}", "error")
        return redirect(url_for('payment.pricing'))

# --- TAREA 2: Webhooks ---
@payment_bp.route('/stripe_webhook', methods=['POST'])
def stripe_webhook():
    payload = request.get_data(as_text=True)
    sig_header = request.headers.get('Stripe-Signature')
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        return 'Invalid payload', 400
    except stripe.error.SignatureVerificationError as e:
        return 'Invalid signature', 400

    # Manejo de Eventos
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        # Recuperamos el user_id que enviamos en Tarea 1
        user_id = session.get('client_reference_id')
        stripe_customer_id = session.get('customer')
        
        user = User.query.get(user_id)
        if user:
            user.stripe_customer_id = stripe_customer_id
            user.subscription_status = 'active'
            # Nota: La fecha exacta se actualiza mejor en invoice.payment_succeeded,
            # pero activamos aquí para dar acceso inmediato.
            db.session.commit()
            print(f"Usuario {user_id} activado tras checkout.")

    elif event['type'] == 'invoice.payment_succeeded':
        invoice = event['data']['object']
        stripe_customer_id = invoice.get('customer')
        
        # Buscar usuario por stripe_customer_id (ya que invoice no trae client_reference_id)
        user = User.query.filter_by(stripe_customer_id=stripe_customer_id).first()
        
        if user:
            # Obtener el final del periodo desde la línea de la factura (más preciso que calcularlo manual)
            # Stripe envía timestamp Unix
            period_end_timestamp = invoice['lines']['data'][0]['period']['end']
            new_end_date = datetime.fromtimestamp(period_end_timestamp)
            
            user.subscription_end_date = new_end_date
            user.subscription_status = 'active'
            db.session.commit()
            print(f"Suscripción renovada para {user.email} hasta {new_end_date}")

    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        stripe_customer_id = subscription.get('customer')
        
        user = User.query.filter_by(stripe_customer_id=stripe_customer_id).first()
        if user:
            user.subscription_status = 'canceled' # O 'inactive'
            user.subscription_end_date = datetime.utcnow() # Cortar acceso inmediatamente
            db.session.commit()
            print(f"Suscripción cancelada para {user.email}")

    return jsonify(success=True)