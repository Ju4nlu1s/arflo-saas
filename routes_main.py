from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from models import db, User, Tender # Asegúrate de importar User y db

main_bp = Blueprint('main', __name__)

# --- RUTA DASHBOARD (CON VALIDACIÓN REAL) ---
@main_bp.route('/dashboard')
@login_required
def dashboard():
    # 1. USAMOS LA NUEVA PROPIEDAD DEL MODELO
    if not current_user.has_active_plan:
        # Si no tiene plan activo, lo mandamos a elegir uno (pricing)
        flash("Tu suscripción ha vencido o no tienes un plan activo. Por favor selecciona uno.", "warning")
        return redirect(url_for('main.pricing'))

    # ... (Aquí sigue tu lógica normal de carga de datos del dashboard) ...
    # Ejemplo de lo que ya tenías:
    now = datetime.utcnow()
    tenders = Tender.query.filter(Tender.closing_date >= now).order_by(Tender.closing_date.asc()).all()
    
    # KPIs ficticios o reales
    active_count = len(tenders)
    total_budget = sum(t.budget for t in tenders if t.budget)
    closing_today = sum(1 for t in tenders if t.closing_date.date() == now.date())

    return render_template('dashboard.html', 
                           tenders=tenders, 
                           now=now,
                           active_count=active_count,
                           total_budget=total_budget,
                           closing_today=closing_today,
                           # Pasamos filtros vacíos si no los usas aún en esta vista simplificada
                           current_filters={}, 
                           regions=[])

# --- RUTA PRICING (ELEGIR PLAN) ---
@main_bp.route('/pricing')
def pricing():
    # Si el usuario YA tiene plan, le ofrecemos ir al Dashboard
    if current_user.is_authenticated and current_user.has_active_plan:
        flash(f"Ya tienes activo el {current_user.plan_name_display}.", "info")
        # Opcional: return redirect(url_for('main.dashboard')) 
    
    return render_template('pricing.html') # Asegúrate de tener este template

# --- HERRAMIENTA SECRETA DE ADMINISTRADOR ---
# Esta ruta te permitirá cambiar tu plan escribiendo la URL directamente
@main_bp.route('/admin/set_plan/<plan_type>')
@login_required
def admin_set_plan(plan_type):
    # 1. SEGURIDAD: Solo tú puedes usar esto
    if current_user.email != 'vflores@arflo.cl':
        flash("Acceso denegado.", "error")
        return redirect(url_for('main.dashboard'))
    
    # 2. VALIDAR PLAN SOLICITADO
    validos = ['mensual', 'semestral', 'anual', 'free']
    if plan_type not in validos:
        return f"Plan no válido. Usa: {validos}"
    
    # 3. APLICAR CAMBIOS
    current_user.subscription_status = plan_type
    
    if plan_type == 'free':
        # Si es free, lo vencemos ayer
        current_user.subscription_end_date = datetime.utcnow() - timedelta(days=1)
    else:
        # Si es de pago, le damos 1 año de vigencia para pruebas
        current_user.subscription_end_date = datetime.utcnow() + timedelta(days=365)
        # Rellenamos datos falsos de pago para que el sistema no se queje
        current_user.stripe_customer_id = "manual_admin_override"

    db.session.commit()
    
    flash(f"ADMIN: Plan cambiado forzosamente a {plan_type.upper()}", "success")
    return redirect(url_for('main.dashboard'))