from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Client
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter_by(email=email).first()
        
        # --- CORRECCIÓN AQUÍ: Usamos user.password en lugar de user.password_hash ---
        if user and check_password_hash(user.password, password):
            login_user(user, remember=remember)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Correo o contraseña incorrectos. Inténtalo de nuevo.', 'error')
            
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user:
            flash('El correo ya está registrado. Por favor inicia sesión.', 'warning')
            return redirect(url_for('auth.login'))
        
        # Crear nuevo usuario con hash de contraseña
        # --- CORRECCIÓN AQUÍ: Guardamos en 'password', no en 'password_hash' ---
        new_user = User(
            email=email,
            company_name=name,
            password=generate_password_hash(password, method='pbkdf2:sha256'),
            subscription_status='free', # Empieza gratis
            next_quote_number=1
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registro exitoso. ¡Ahora puedes iniciar sesión!', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('auth.login'))