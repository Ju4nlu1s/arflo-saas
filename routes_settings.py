import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        # 1. Actualizar Datos de Texto
        current_user.company_name = request.form.get('company_name')
        current_user.company_rut = request.form.get('company_rut')
        current_user.company_giro = request.form.get('company_giro')
        current_user.company_address = request.form.get('company_address')
        current_user.company_phone = request.form.get('company_phone')
        
        # Actualizar Folio (Solo si el usuario lo cambia manual)
        new_folio = request.form.get('next_quote_number')
        if new_folio and new_folio.isdigit():
            current_user.next_quote_number = int(new_folio)

        # 2. Manejar Subida de Logo
        if 'logo' in request.files:
            file = request.files['logo']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"logo_user_{current_user.id}.png") # Forzamos nombre único
                
                # Crear carpeta static/uploads si no existe
                upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
                os.makedirs(upload_folder, exist_ok=True)
                
                file.save(os.path.join(upload_folder, filename))
                current_user.company_logo_url = f"uploads/{filename}"

        try:
            db.session.commit()
            flash('Configuración actualizada correctamente.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al guardar: {e}', 'error')
            
        return redirect(url_for('settings.index'))

    return render_template('settings.html', user=current_user)