from app import create_app, db
from models import User
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

def reset_database():
    print("--- REINICIANDO BASE DE DATOS ---")
    
    app = create_app()
    with app.app_context():
        # 1. Crear las tablas limpias (según el models.py corregido)
        db.create_all()
        print("✅ Tablas creadas correctamente.")

        # 2. Crear tu usuario Admin
        email_admin = 'vflores@arflo.cl'
        password_admin = '123456'  # Contraseña temporal
        
        # Verificar si ya existe (por seguridad, aunque acabamos de borrar la db)
        if not User.query.filter_by(email=email_admin).first():
            new_user = User(
                email=email_admin,
                password=generate_password_hash(password_admin, method='pbkdf2:sha256'),
                company_name='ARFLO Admin',
                
                # Configuración del Plan ANUAL (Para que no pida elegir plan)
                subscription_status='anual',
                subscription_end_date=datetime.utcnow() + timedelta(days=3650), # 10 años
                stripe_customer_id='admin_init_id',
                
                next_quote_number=1
            )
            
            db.session.add(new_user)
            db.session.commit()
            print(f"✅ Usuario creado: {email_admin}")
            print(f"✅ Contraseña: {password_admin}")
            print(f"✅ Plan: ANUAL (Activado)")
        else:
            print("El usuario ya existe.")

if __name__ == "__main__":
    reset_database()