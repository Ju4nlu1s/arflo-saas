import sqlite3
import os

def fix_plan_definitivo():
    print("--- REPARACIÓN DEFINITIVA DE PLAN ---")
    
    # 1. Detectar base de datos
    db_path = 'saas_arflo.db'
    if not os.path.exists(db_path):
        db_path = os.path.join('instance', 'saas_arflo.db')
        
    if not os.path.exists(db_path):
        print("❌ ERROR: No encuentro ninguna base de datos.")
        return

    print(f"📂 Usando base de datos: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    email = 'vflores@arflo.cl'

    # 2. Diagnóstico: ¿Qué hay ahora?
    cursor.execute("SELECT subscription_status FROM users WHERE email = ?", (email,))
    resultado = cursor.fetchone()
    
    if not resultado:
        print(f"❌ El usuario {email} no existe.")
        return

    valor_actual = resultado[0]
    print(f"🧐 Valor ACTUAL en base de datos: '{valor_actual}'")

    # 3. Solución: Forzar a 'anual'
    print("\nAplicando corrección...")
    # Fecha futura lejana para que no expire
    fecha_futura = "2030-01-01 00:00:00"
    
    cursor.execute("""
        UPDATE users 
        SET subscription_status = 'anual', 
            subscription_end_date = ? 
        WHERE email = ?
    """, (fecha_futura, email))
    
    conn.commit()
    conn.close()
    
    print(f"✅ ¡LISTO! El usuario {email} ahora es 'anual' (sin comillas extra).")
    print("👉 Reinicia el servidor (flask run) y verifica el Dashboard.")

if __name__ == "__main__":
    fix_plan_definitivo()