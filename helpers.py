import re
from datetime import datetime

def parse_budget(value_str):
    if not value_str: return 0.0
    try:
        # Limpia: "$ 65.000" -> "65000.0"
        clean = str(value_str).replace('$', '').replace(' ', '').strip()
        clean = clean.replace('.', '').replace(',', '.')
        return float(clean)
    except ValueError:
        return 0.0

def parse_date(date_str):
    if not date_str: return None
    date_str = date_str.strip()
    
    # Formatos a probar
    formats = [
        '%d-%m-%Y a las %H:%M:%S', # Formato de tu CSV: "02-01-2026 a las 10:00:00"
        '%d-%m-%Y %H:%M:%S',
        '%d/%m/%Y %H:%M:%S',
        '%d-%m-%Y',
        '%d/%m/%Y'
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
            
    # Si falla, intenta devolver None para que sepamos que falló, 
    # en lugar de inventar una fecha hoy.
    return None 

def clean_description(chunk):
    if not chunk: return "Ver detalle web"
    # Tu lógica original simple
    desc = chunk.replace('\n', ' ')[:200]
    return desc