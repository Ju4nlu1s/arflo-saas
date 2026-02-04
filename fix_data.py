from app import create_app, db
from models import Quote, Client

app = create_app()

def fix_orphans():
    with app.app_context():
        print("--- BUSCANDO COTIZACIONES SIN CLIENTE ---")
        quotes = Quote.query.all()
        count = 0
        for q in quotes:
            # Verificar si el cliente existe
            client = Client.query.get(q.client_id)
            if not client:
                print(f"Eliminando cotización corrupta #{q.quote_number} (ID Cliente {q.client_id} no existe)")
                db.session.delete(q)
                count += 1
        
        db.session.commit()
        print(f"--- LISTO. Se eliminaron {count} cotizaciones corruptas. ---")

if __name__ == "__main__":
    fix_orphans()