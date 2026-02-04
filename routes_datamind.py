from flask import Blueprint, render_template, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import Tender
from collections import Counter
import re
from datetime import datetime
from stopwords import SPANISH_STOPWORDS

datamind_bp = Blueprint('datamind', __name__, url_prefix='/datamind')

# --- LISTA MAESTRA DE PALABRAS A IGNORAR ---
SPANISH_STOPWORDS = {
    # 1. Artículos y conectores básicos
    'de', 'la', 'el', 'en', 'y', 'a', 'los', 'del', 'las', 'por', 'un', 'para', 'con', 'no', 'una', 'su',
    'al', 'lo', 'como', 'más', 'pero', 'sus', 'le', 'ya', 'o', 'fue', 'este', 'ha', 'sí', 'porque',
    'esta', 'son', 'entre', 'está', 'cuando', 'muy', 'sin', 'sobre', 'ser', 'tiene', 'también',
    'me', 'hasta', 'hay', 'donde', 'quien', 'desde', 'todo', 'nos', 'durante', 'todos', 'uno',
    'les', 'ni', 'contra', 'otros', 'ese', 'eso', 'ante', 'ellos', 'e', 'esto', 'mí', 'antes',
    'algunos', 'qué', 'unos', 'yo', 'otro', 'otras', 'otra', 'él', 'tanto', 'esa', 'estos', 'mucho',
    'quienes', 'nada', 'muchos', 'cual', 'poco', 'ella', 'estar', 'estas', 'algunas', 'algo',
    'nosotros', 'mi', 'mis', 'tú', 'te', 'ti', 'tu', 'tus', 'ellas', 'nosotras', 'vosotros',
    'vosotras', 'os', 'mío', 'mía', 'míos', 'mías', 'tuyo', 'tuya', 'tuyos', 'tuyas', 'suyo',
    'suya', 'suyos', 'suyas', 'nuestro', 'nuestra', 'nuestros', 'nuestras', 'vuestro', 'vuestra',
    'vuestros', 'vuestras', 'esos', 'esas', 'estoy', 'estás', 'está', 'estamos', 'estáis', 'están',

    # 2. Unidades de Medida y Cantidad
    'unidad', 'unidades', 'unid', 'und', 'uni', 'caja', 'cajas', 'set', 'pack', 'kit', 'lote',
    'bolsa', 'bolsas', 'saco', 'sacos', 'rollo', 'rollos', 'paquete', 'paquetes', 'par', 'pares',
    'metro', 'metros', 'mts', 'mt', 'cm', 'mm', 'litro', 'litros', 'lt', 'lts', 'cc', 'ml',
    'kilo', 'kilos', 'kg', 'gr', 'gramos', 'tonelada', 'toneladas', 'm2', 'm3', 'global',
    'cantidad', 'total', 'detalle', 'item', 'items', 'valor', 'neto', 'bruto', 'monto', 'precio',
    'medida', 'tamaño', 'peso', 'volumen', 'dimensiones', 'formato', 'tipo', 'clase', 'modelo',
    'envase', 'botella', 'bidon', 'tarro', 'frasco', 'ampolla', 'tableta', 'comprimido',
    'cant', 'meses', 

    # 3. Términos Administrativos y de Gestión
    'adquisicion', 'contratacion', 'compra', 'suministro', 'servicio', 'servicios', 'licitacion',
    'publica', 'privada', 'convenio', 'marco', 'trato', 'directo', 'bases', 'tecnicas', 'administrativas',
    'anexo', 'formulario', 'declaracion', 'certificado', 'informe', 'acta', 'resolucion', 'decreto',
    'solicitud', 'requerimiento', 'pedido', 'orden', 'cotizacion', 'oferta', 'propuesta', 'factura',
    'guia', 'despacho', 'recepcion', 'entrega', 'plazo', 'garantia', 'vigencia', 'contrato',
    'adjudicacion', 'evaluacion', 'comision', 'proveedor', 'oferente', 'cliente', 'usuario',
    'programa', 'proyecto', 'actividad', 'proceso', 'gestion', 'desarrollo', 'ejecucion',
    'implementacion', 'realizacion', 'prestacion', 'mantencion', 'mantenimiento', 'reparacion',
    'reposicion', 'habilitacion', 'construccion', 'mejoramiento', 'instalacion', 'arriendo',
    'transporte', 'traslado', 'flete', 'carga', 'descarga', 'bodegaje', 'almacenamiento',
    'distribucion', 'logistica', 'operativo', 'administrativo', 'tecnico', 'profesional',
    'consultoria', 'asesoria', 'capacitacion', 'estudio', 'analisis', 'diseño', 'plan',
    'uso', 'consumo', 'destino', 'fin', 'objeto', 'objetivo', 'meta', 'alcance',
    'ficha', 'adjunto', 'tecnica', 'debe', 'especificaciones', 'cotización', 'solicita', 
    'vencimiento', 'referencia', 'requiere', 'adjunta', 'adjuntar', 'prog', 'adquisición',
    'características', 'superiores', 'según', 'adjuntas', 'cada', 'producto', 'contratación', 'hosdip', 
    'presentar', 'acepta', 'aceptar', 'preventivo', 'stock', 'tampoco', 'personal',

    # 4. Lugares y Organismos
    'region', 'provincia', 'comuna', 'ciudad', 'municipalidad', 'municipio', 'gobierno',
    'ministerio', 'servicio', 'departamento', 'direccion', 'hospital', 'cesfam', 'posta',
    'consultorio', 'escuela', 'colegio', 'liceo', 'jardin', 'infantil', 'universidad',
    'instituto', 'centro', 'unidad', 'area', 'zona', 'norte', 'sur', 'este', 'oeste',
    'central', 'metropolitana', 'santiago', 'valparaiso', 'concepcion', 'antofagasta',
    'temuco', 'puerto', 'montt', 'calle', 'avenida', 'pasaje', 'poblacion', 'villa',
    'sector', 'lugar', 'sitio', 'terreno', 'edificio', 'oficina', 'local', 'bodega',
    'sala', 'aula', 'patio', 'cocina', 'baño', 'comedor', 'recinto', 'dependencias',
    'exterior', 'interior', 'faena', 'obra', 'domicilio', 'laboratorio', 'municipal', 

    # 5. Tiempo
    'año', 'mes', 'dia', 'hora', 'fecha', 'periodo', 'etapa', 'fase', 'ciclo',
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
    'septiembre', 'octubre', 'noviembre', 'diciembre', 'lunes', 'martes', 'miercoles',
    'jueves', 'viernes', 'sabado', 'domingo', '2023', '2024', '2025', '2026',
    'diario', 'mensual', 'anual', 'semestral', 'trimestral', 'semanal',
    'urgencia', 'emergencia', 'inmediata', 'permanente', 'transitorio', 

    # 6. Adjetivos Genéricos
    'nuevo', 'usado', 'bueno', 'malo', 'grande', 'pequeño', 'mediano', 'alto', 'bajo',
    'largo', 'corto', 'ancho', 'angosto', 'mayor', 'menor', 'superior', 'inferior',
    'interno', 'externo', 'nacional', 'internacional', 'regional', 'local', 'general',
    'especial', 'especifico', 'vario', 'varios', 'diverso', 'diversos', 'otro', 'otros',
    'respectivo', 'correspondiente', 'siguiente', 'segun', 'indicado', 'mencionado',
    'necesario', 'requerido', 'solicitado', 'adjunto', 'anexo', 'presente', 'mismo',
    'blanco', 'azul', 'rojo', 'negro', 'color', 'similar', 'equivalente', 'accesorios',
    'medicos', 'médicos', 'medicamentos', 'comprimidos', 'materiales', 'productos', 'archivo', 'imagen'
}

# --- SEGURIDAD: Convertir todo a minúsculas por si acaso ---
STOPWORDS_LOWER = {w.lower() for w in SPANISH_STOPWORDS}

def check_plan_access():
    """Verifica si el usuario tiene Plan Anual"""
    plan = current_user.subscription_status or 'mensual'
    if plan != 'anual':
        return False
    return True

# --- FUNCIONES AUXILIARES ---
def get_clean_words(text):
    words = re.findall(r'\w+', text.lower())
    return [w for w in words if w not in STOPWORDS_LOWER and len(w) > 3 and not w.isdigit()]

def get_all_text():
    now = datetime.utcnow()
    tenders = Tender.query.filter(Tender.closing_date >= now).all()
    all_text = ""
    for t in tenders:
        summary_text = ""
        if t.items_summary:
            if isinstance(t.items_summary, dict): summary_text = t.items_summary.get('extracted_summary', '')
            elif isinstance(t.items_summary, str): summary_text = t.items_summary
        name = t.name if t.name else ""
        desc = t.description if t.description else ""
        all_text += f" {name} {name} {desc} {summary_text}"
    return all_text, len(tenders)

# --- RUTAS ---

@datamind_bp.route('/', methods=['GET'])
@login_required
def index():
    # 1. BLOQUEO DE PLAN
    if not check_plan_access():
        flash("🔒 DataMind es una herramienta exclusiva del Plan Anual.", "warning")
        return redirect(url_for('main.dashboard'))

    text, count = get_all_text()
    clean_words = get_clean_words(text)
    counter = Counter(clean_words)
    top_words = counter.most_common(50)
    chart_data = {
        'labels': [w[0].upper() for w in top_words],
        'data': [w[1] for w in top_words]
    }
    return render_template('datamind.html', chart_data=chart_data, total_analyzed=count)

@datamind_bp.route('/analyze/<word>', methods=['GET'])
@login_required
def analyze_detail(word):
    # 1. BLOQUEO DE PLAN (También en la API interna)
    if not check_plan_access():
        return jsonify({'error': 'Upgrade required'}), 403

    target = word.lower()
    text, _ = get_all_text() 
    text = text.lower()
    words = re.findall(r'\w+', text)
    context_phrases = []
    
    for i, w in enumerate(words):
        if w == target:
            if i + 1 < len(words):
                next_word = words[i+1]
                if next_word not in STOPWORDS_LOWER and len(next_word) > 2 and not next_word.isdigit():
                    context_phrases.append(f"{target.upper()} {next_word.upper()}")
            if i - 1 >= 0:
                prev_word = words[i-1]
                if prev_word not in STOPWORDS_LOWER and len(prev_word) > 2 and not prev_word.isdigit():
                    context_phrases.append(f"{prev_word.upper()} {target.upper()}")

    counter = Counter(context_phrases)
    top_phrases = counter.most_common(15)
    return jsonify({
        'labels': [p[0] for p in top_phrases],
        'data': [p[1] for p in top_phrases],
        'word': target.upper()
    })