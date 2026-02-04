import io
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from weasyprint import HTML 
from models import db, Quote, QuoteItem, Client, Tender
# Importamos func para contar registros si fuera necesario, pero usaremos python simple
from sqlalchemy import func

quotes_bp = Blueprint('quotes', __name__, url_prefix='/quotes')

# --- Helper ---
def parse_items_from_summary(summary_data):
    items = []
    text = ""
    if isinstance(summary_data, dict): text = summary_data.get('extracted_summary', '')
    elif isinstance(summary_data, str): text = summary_data
    if not text: return [{'description': '', 'quantity': 1}]
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines:
        qty = 1
        desc = line.replace('•', '').strip()
        if "(Cant:" in desc:
            try:
                parts = desc.rsplit("(Cant:", 1)
                desc = parts[0].strip()
                qty = int(parts[1].replace(')', '').strip())
            except: pass
        items.append({'description': desc[:255], 'quantity': qty})
    return items if items else [{'description': '', 'quantity': 1}]

# --- RUTAS ---

@quotes_bp.route('/list', methods=['GET'])
@login_required
def my_quotes():
    quotes = Quote.query.filter_by(user_id=current_user.id).order_by(Quote.issue_date.desc()).all()
    return render_template('quotes_list.html', quotes=quotes)

@quotes_bp.route('/sales', methods=['GET'])
@login_required
def my_sales():
    sales = Quote.query.filter_by(user_id=current_user.id, status='Won').order_by(Quote.issue_date.desc()).all()
    total_venta = sum(s.total_amount for s in sales)
    total_costo = sum(s.total_cost for s in sales)
    margen_total = total_venta - (total_venta * 0.19) - total_costo
    return render_template('sales_list.html', sales=sales, total_venta=total_venta, margen_total=margen_total)

@quotes_bp.route('/new', defaults={'tender_id': None}, methods=['GET'])
@quotes_bp.route('/new/<int:tender_id>', methods=['GET'])
@login_required
def new_quote(tender_id):
    # --- VALIDACIÓN VISUAL DE LÍMITE ---
    plan = current_user.subscription_status or 'mensual'
    if plan == 'mensual':
        # Calcular primer día del mes actual
        today = datetime.utcnow()
        first_day = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        # Contar cotizaciones creadas este mes
        count = Quote.query.filter(Quote.user_id == current_user.id, Quote.issue_date >= first_day).count()
        if count >= 50:
            flash("Has alcanzado tu límite de 50 cotizaciones mensuales. Actualiza a Plan Semestral para ilimitadas.", "warning")
            return redirect(url_for('quotes.my_quotes'))

    next_folio = current_user.next_quote_number
    if tender_id:
        tender = Tender.query.get_or_404(tender_id)
        items = parse_items_from_summary(tender.items_summary)
        client_name = tender.client_name if tender.client_name else tender.name
        client_rut = tender.client_rut if tender.client_rut else ""
        client_address = tender.delivery_address if tender.delivery_address else ""
    else:
        tender = None
        items = [{'description': '', 'quantity': 1, 'unit_price': ''}]
        client_name = ""
        client_rut = ""
        client_address = ""

    context = {
        'quote': None,
        'tender': tender,
        'items': items,
        'today': datetime.utcnow().date(),
        'valid_until': datetime.utcnow().date() + timedelta(days=15),
        'client_name': client_name,
        'client_rut': client_rut,
        'client_address': client_address,
        'next_folio': next_folio
    }
    return render_template('quote_form.html', **context)

@quotes_bp.route('/edit/<int:quote_id>', methods=['GET'])
@login_required
def edit_quote(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    if quote.user_id != current_user.id: return redirect(url_for('quotes.my_quotes'))
    
    context = {
        'quote': quote,
        'tender': None,
        'items': quote.items,
        'today': quote.issue_date.date(),
        'valid_until': quote.due_date.date() if quote.due_date else datetime.utcnow().date(),
        'client_name': quote.client.name if quote.client else "",
        'client_rut': quote.client.identifier if quote.client else "",
        'client_address': quote.client.address if quote.client else "",
        'next_folio': int(quote.quote_number)
    }
    return render_template('quote_form.html', **context)

@quotes_bp.route('/save', methods=['POST'])
@login_required
def save_quote():
    try:
        quote_id = request.form.get('quote_id')
        
        # Cliente
        c_name = request.form.get('client_name')
        client = Client.query.filter_by(user_id=current_user.id, name=c_name).first()
        if not client:
            client = Client(user_id=current_user.id, name=c_name, identifier=request.form.get('client_identifier'), address=request.form.get('client_address'), city=request.form.get('client_city'))
            db.session.add(client)
            db.session.flush()
        else:
            client.identifier = request.form.get('client_identifier')
            client.address = request.form.get('client_address')

        # Items
        descriptions = request.form.getlist('desc[]')
        quantities = request.form.getlist('qty[]')
        prices = request.form.getlist('price[]')
        costs = request.form.getlist('cost[]')
        
        total_neto = 0.0
        new_items = []
        if len(costs) < len(descriptions): costs += ['0'] * (len(descriptions) - len(costs))

        for d, q, p, c in zip(descriptions, quantities, prices, costs):
            if not d.strip(): continue
            qty = int(q)
            price = float(p)
            cost = float(c) if c else 0.0
            total = qty * price
            total_neto += total
            new_items.append(QuoteItem(description=d, quantity=qty, unit_price=price, cost_price=cost, total=total))

        iva = total_neto * 0.19
        total_final = total_neto + iva
        
        delivery_date_str = request.form.get('delivery_date')
        delivery_date_obj = datetime.strptime(delivery_date_str, '%Y-%m-%d') if delivery_date_str else None

        if quote_id:
            # --- EDICIÓN (No consume cupo) ---
            quote = Quote.query.get(quote_id)
            quote.client_id = client.id
            quote.total_amount = total_final
            quote.due_date = datetime.strptime(request.form.get('valid_until'), '%Y-%m-%d')
            quote.delivery_condition = request.form.get('delivery_condition')
            quote.observations = request.form.get('observations')
            quote.payment_type = request.form.get('payment_type')
            quote.delivery_date = delivery_date_obj
            QuoteItem.query.filter_by(quote_id=quote.id).delete()
            flash(f"Actualizada #{quote.quote_number}", "info")
        else:
            # --- CREACIÓN NUEVA (AQUÍ VERIFICAMOS EL CUPO) ---
            plan = current_user.subscription_status or 'mensual'
            
            if plan == 'mensual':
                today = datetime.utcnow()
                first_day = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                count = Quote.query.filter(Quote.user_id == current_user.id, Quote.issue_date >= first_day).count()
                
                if count >= 50:
                    flash("¡Límite Alcanzado! Solo puedes crear 50 cotizaciones al mes en el plan Mensual.", "error")
                    return redirect(url_for('quotes.my_quotes'))

            folio = current_user.next_quote_number
            current_user.next_quote_number += 1
            quote = Quote(
                user_id=current_user.id,
                client_id=client.id,
                tender_id=request.form.get('tender_id'),
                quote_number=str(folio).zfill(4),
                issue_date=datetime.utcnow(),
                due_date=datetime.strptime(request.form.get('valid_until'), '%Y-%m-%d'),
                total_amount=total_final,
                status='Sent',
                delivery_condition=request.form.get('delivery_condition'),
                observations=request.form.get('observations'),
                payment_type=request.form.get('payment_type'),
                delivery_date=delivery_date_obj
            )
            db.session.add(quote)
            flash(f"Creada #{quote.quote_number}", "success")

        db.session.flush()
        for item in new_items:
            item.quote_id = quote.id
            db.session.add(item)
        db.session.commit()
        
        if request.form.get('action') == 'pdf': return redirect(url_for('quotes.generate_pdf', quote_id=quote.id))
        else: return redirect(url_for('quotes.my_quotes'))

    except Exception as e:
        db.session.rollback()
        flash(f"Error: {str(e)}", "error")
        return redirect(request.referrer)

@quotes_bp.route('/delete/<int:quote_id>')
@login_required
def delete_quote(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    if quote.user_id == current_user.id:
        db.session.delete(quote)
        db.session.commit()
        flash("Eliminada.", "success")
    return redirect(url_for('quotes.my_quotes'))

@quotes_bp.route('/status/<int:quote_id>/<new_status>')
@login_required
def change_status(quote_id, new_status):
    quote = Quote.query.get_or_404(quote_id)
    if quote.user_id == current_user.id:
        if new_status in ['Won', 'Sent', 'Lost']:
            quote.status = new_status
            db.session.commit()
            if new_status == 'Won': flash("¡Venta registrada!", "success")
            else: flash("Estado actualizado.", "info")
    return redirect(request.referrer)

@quotes_bp.route('/<int:quote_id>/pdf')
@login_required
def generate_pdf(quote_id):
    quote = Quote.query.get_or_404(quote_id)
    if quote.user_id != current_user.id: return redirect(url_for('main.dashboard'))
    subtotal = sum(i.total for i in quote.items)
    iva = subtotal * 0.19
    try:
        html = render_template('pdf_template.html', quote=quote, user=current_user, subtotal=subtotal, iva=iva)
        pdf = HTML(string=html).write_pdf()
        return send_file(io.BytesIO(pdf), mimetype='application/pdf', as_attachment=True, download_name=f"Cotizacion_{quote.quote_number}.pdf")
    except Exception as e: return f"Error PDF: {e}"