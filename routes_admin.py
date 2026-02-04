import csv
import io
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Tender

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# --- FUNCIONES DE LIMPIEZA ---

def parse_currency(value):
    """Convierte '1.500.000' a 1500000.0"""
    if not value: return 0.0
    try:
        # Eliminar puntos de miles y cambiar coma decimal por punto (si hubiera)
        clean_val = value.replace('.', '').replace(',', '.')
        return float(clean_val)
    except:
        return 0.0

def parse_date(date_str):
    """Intenta convertir fechas de Mercado Público"""
    if not date_str: return None
    
    formats = [
        '%d-%m-%Y %H:%M:%S', # 13-01-2026 15:00:00
        '%d/%m/%Y %H:%M:%S', # 13/01/2026 15:00:00
        '%d-%m-%Y',          # 13-01-2026
        '%Y-%m-%d'           # 2026-01-13
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None # Si falla todo, retorna None

# --- RUTAS ---

@admin_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_form():
    # Seguridad: Solo admin
    if current_user.email not in ['admin@arflo.cl', 'vflores@arflo.cl']:
        flash("Acceso denegado.", "error")
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No se seleccionó ningún archivo', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('Nombre de archivo vacío', 'error')
            return redirect(request.url)

        if file:
            try:
                # 1. DETECTAR Y LEER EL ARCHIVO
                # Mercado Público usa 'latin-1' (ISO-8859-1), no UTF-8
                stream = io.StringIO(file.stream.read().decode("latin-1"), newline=None)
                
                # Leemos el CSV con punto y coma (;) como separador
                csv_reader = csv.DictReader(stream, delimiter=';')
                
                # Normalizamos nombres de columnas (quitamos espacios y mayúsculas para evitar errores)
                # Esto es un truco: mapeamos 'Código Externo' a 'code_mp', etc.
                
                processed_count = 0
                updated_count = 0
                
                for row in csv_reader:
                    # Obtenemos datos con seguridad (get) por si falta alguna columna
                    code = row.get('Código Externo', '').strip()
                    if not code: continue # Saltamos filas vacías

                    # Buscamos si ya existe para no duplicar
                    tender = Tender.query.filter_by(code_mp=code).first()
                    exists = True if tender else False
                    
                    if not tender:
                        tender = Tender(code_mp=code)
                        exists = False

                    # MAPEO DE COLUMNAS (CSV -> Base de Datos)
                    tender.name = row.get('Nombre', 'Sin Título')[:500]
                    tender.description = row.get('Descripción', '')
                    
                    # Fechas
                    closing_str = row.get('Fecha Cierre', '')
                    tender.closing_date = parse_date(closing_str)
                    
                    # Ubicación
                    tender.region = row.get('Región', 'Nacional')
                    
                    # Dinero
                    tender.currency = row.get('Moneda', 'CLP')
                    budget_str = row.get('Monto Estimado', '0')
                    tender.budget = parse_currency(budget_str)
                    
                    # Cliente / Organismo
                    tender.client_name = row.get('Nombre Organismo', '')
                    tender.client_rut = row.get('Rut Organismo', '')
                    tender.delivery_address = row.get('Dirección Entrega', '')
                    
                    # Link (Generado manualmente porque el CSV no siempre lo trae limpio)
                    # Usamos el formato estándar de ficha de licitación
                    tender.link_mp = f"http://www.mercadopublico.cl/ficha-licitacion.html?id={code}"
                    
                    # Truco para DataMind: Usar la descripción como resumen inicial
                    if not tender.items_summary:
                        tender.items_summary = row.get('Descripción', '')

                    if not exists:
                        db.session.add(tender)
                    
                    processed_count += 1
                
                db.session.commit()
                flash(f'¡Éxito! Se procesaron {processed_count} licitaciones correctamente.', 'success')
                return redirect(url_for('main.dashboard'))

            except Exception as e:
                db.session.rollback()
                # Mostramos el error en pantalla para saber qué pasó
                flash(f'Error al procesar el archivo: {str(e)}', 'error')
                print(f"ERROR CSV: {e}") # Ver en consola también
                return redirect(request.url)

    return render_template('upload_csv.html')