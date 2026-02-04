import sqlite3
import os

DB_NAME = 'saas_arflo.db'

def run_migration():
    print(f"--- MIGRANDO BASE DE DATOS: {DB_NAME} ---")
    
    # Detectar ubicación DB
    if os.path.exists(DB_NAME): db_path = DB_NAME
    elif os.path.exists(os.path.join('instance', DB_NAME)): db_path = os.path.join('instance', DB_NAME)
    else: db_path = DB_NAME

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. ACTUALIZAR TABLA USERS (Para configuración de empresa)
    print("--> Actualizando tabla 'users'...")
    cursor.execute("PRAGMA table_info(users)")
    cols = [c[1] for c in cursor.fetchall()]
    
    new_user_cols = {
        'company_rut': 'TEXT',
        'company_address': 'TEXT',
        'company_giro': 'TEXT',       # Giro o Actividad
        'company_phone': 'TEXT',
        'company_logo_url': 'TEXT',   # Ruta del logo
        'next_quote_number': 'INTEGER DEFAULT 1' # Folio correlativo
    }

    for col, type_ in new_user_cols.items():
        if col not in cols:
            print(f"    + Agregando: {col}")
            try: cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {type_}")
            except: pass

    conn.commit()
    conn.close()
    print("--- MIGRACIÓN COMPLETADA ---")

if __name__ == "__main__":
    run_migration()