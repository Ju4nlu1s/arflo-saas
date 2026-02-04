from app import create_app, db
from models import User
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

app = create_app()

def listar_usuarios():
    with app.app_context():
        users = User.query.all()
        print("\n--- LISTA DE USUARIOS ---")
        if not users:
            print("No hay usuarios registrados.")
        for u in users:
            estado = u.subscription_status
            print(f"ID: {u.id} | Email: {u.email} | Empresa: {u.company_name} | Estado: {estado}")
        print("-------------------------\n")

def activar_usuario(email):
    with app.app_context():
        user = User.query.filter_by(email=email).first()
        if user:
            # 1. Activamos suscripción manualmente
            user.subscription_status = 'active'
            user.subscription_end_date = datetime.utcnow() + timedelta(days=365) # 1 año gratis
            
            # 2. (Opcional) Truco para ser Admin
            # Si tu código usa admin@arflo.cl para validar, no necesitas esto.
            # Si usa una columna is_admin, descomenta la linea de abajo:
            # user.is_admin = True 
            
            db.session.commit()
            print(f"✅ ¡ÉXITO! El usuario {email} ahora tiene SUSCRIPCIÓN ACTIVA hasta el 2027.")
        else:
            print(f"❌ Error: No se encontró el usuario {email}")

def cambiar_password(email, nueva_pass):
    with app.app_context():
        user = User.query.filter_by(email=email).first()
        if user:
            user.password_hash = generate_password_hash(nueva_pass, method='scrypt')
            db.session.commit()
            print(f"✅ Contraseña actualizada para {email}.")
        else:
            print("❌ Usuario no encontrado.")

# --- MENÚ INTERACTIVO ---
if __name__ == "__main__":
    while True:
        print("1. Listar Usuarios")
        print("2. Activar Suscripción (Saltar Pago)")
        print("3. Resetear Contraseña")
        print("4. Salir")
        opcion = input("Elige una opción: ")

        if opcion == '1':
            listar_usuarios()
        elif opcion == '2':
            email = input("Ingresa el email del usuario a activar: ")
            activar_usuario(email)
        elif opcion == '3':
            email = input("Email del usuario: ")
            pwd = input("Nueva contraseña: ")
            cambiar_password(email, pwd)
        elif opcion == '4':
            break