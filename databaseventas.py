import sqlite3
import os

DB_NAME = 'saas_arflo.db'

def run_migration():
    print(f"--- MIGRANDO BASE DE DATOS: {DB_NAME} ---")
    
    if os.path.exists(DB_NAME): db_path = DB_NAME
    elif os.path.exists(os.path.join('instance', DB_NAME)): db_path = os.path.join('instance', DB_NAME)
    else: db_path = DB_NAME

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. ACTUALIZAR TABLA QUOTES (Cotizaciones)
    print("--> Actualizando tabla 'quotes'...")
    cursor.execute("PRAGMA table_info(quotes)")
    q_cols = [c[1] for c in cursor.fetchall()]
    
    if 'payment_type' not in q_cols:
        print("    + Agregando: payment_type")
        cursor.execute("ALTER TABLE quotes ADD COLUMN payment_type TEXT")

    # 2. ACTUALIZAR TABLA QUOTE_ITEMS (Ítems)
    print("--> Actualizando tabla 'quote_items'...")
    cursor.execute("PRAGMA table_info(quote_items)")
    i_cols = [c[1] for c in cursor.fetchall()]

    if 'cost_price' not in i_cols:
        print("    + Agregando: cost_price (Costo Adquisición)")
        cursor.execute("ALTER TABLE quote_items ADD COLUMN cost_price REAL DEFAULT 0.0")

    conn.commit()
    conn.close()
    print("--- MIGRACIÓN COMPLETADA ---")

if __name__ == "__main__":
    run_migration()