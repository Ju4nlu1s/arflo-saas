import os
from flask import Flask, redirect, url_for
from flask_migrate import Migrate
from flask_login import LoginManager
from models import db, User

# Importar todos los Blueprints (Módulos)
from routes_admin import admin_bp
from payments import payment_bp
from routes_auth import auth_bp      # <-- Faltaba conectar esto
from routes_quotes import quotes_bp  # <-- Faltaba conectar esto
from routes_main import main_bp      # <-- Faltaba conectar esto
from routes_settings import settings_bp
from routes_datamind import datamind_bp

def create_app():
    app = Flask(__name__)

    # --- Configuración ---
    # Usa la base de datos local
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///saas_arflo.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    # Clave secreta para seguridad (cookies, sesiones)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'clave_super_secreta_arflo_2026')

    # --- Inicializar Extensiones ---
    db.init_app(app)
    migrate = Migrate(app, db)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login' # Si no está logueado, mandar aquí
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
        
    # --- Registrar Blueprints (Conectar los cables) ---
    app.register_blueprint(admin_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(quotes_bp)
    app.register_blueprint(main_bp) 
    app.register_blueprint(settings_bp)
    app.register_blueprint(datamind_bp)
    # --- Ruta de Inicio (Redirección automática) ---
    @app.route('/')
    def index():
        # Cuando alguien entra a la portada, lo mandamos al login
        return redirect(url_for('auth.login'))

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)