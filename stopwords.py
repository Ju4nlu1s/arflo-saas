# Archivo: stopwords.py

SPANISH_STOPWORDS = {
    # --- PALABRAS COMUNES (Español) ---
    'de', 'la', 'el', 'en', 'y', 'a', 'los', 'del', 'las', 'por', 'un', 'para', 'con', 'no', 'una', 'su',
    'al', 'lo', 'como', 'más', 'pero', 'sus', 'le', 'ya', 'o', 'fue', 'este', 'ha', 'sí', 'porque',
    'esta', 'son', 'entre', 'está', 'cuando', 'muy', 'sin', 'sobre', 'ser', 'tiene', 'también',
    'me', 'hasta', 'hay', 'donde', 'quien', 'desde', 'todo', 'nos', 'durante', 'todos', 'uno',
    'les', 'ni', 'contra', 'otros', 'ese', 'eso', 'ante', 'ellos', 'e', 'esto', 'mí', 'antes',
    'algunos', 'qué', 'unos', 'yo', 'otro', 'otras', 'otra', 'él', 'tanto', 'esa', 'estos', 'mucho',
    'quienes', 'nada', 'muchos', 'cual', 'poco', 'ella', 'estar', 'estas', 'algunas', 'algo',
    
    # --- UNIDADES DE MEDIDA Y CANTIDAD (¡Lo que más ensucia!) ---
    'unidad', 'unidades', 'unid', 'und', 'uni', 'caja', 'cajas', 'set', 'pack', 'kit', 'lote',
    'bolsa', 'bolsas', 'saco', 'sacos', 'rollo', 'rollos', 'paquete', 'paquetes', 'par', 'pares',
    'metro', 'metros', 'mts', 'mt', 'cm', 'mm', 'litro', 'litros', 'lt', 'lts', 'cc', 'ml',
    'kilo', 'kilos', 'kg', 'gr', 'gramos', 'tonelada', 'toneladas', 'm2', 'm3', 'global',
    'cantidad', 'total', 'detalle', 'item', 'items', 'valor', 'neto', 'bruto', 'monto', 'precio',
    'medida', 'tamaño', 'peso', 'volumen', 'dimensiones', 'formato', 'tipo', 'clase', 'modelo',
    
    # --- TÉRMINOS ADMINISTRATIVOS (Burocracia) ---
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
    
    # --- LUGARES Y ORGANISMOS (Geografía) ---
    'region', 'provincia', 'comuna', 'ciudad', 'municipalidad', 'municipio', 'gobierno',
    'ministerio', 'servicio', 'departamento', 'direccion', 'hospital', 'cesfam', 'posta',
    'consultorio', 'escuela', 'colegio', 'liceo', 'jardin', 'infantil', 'universidad',
    'instituto', 'centro', 'unidad', 'area', 'zona', 'norte', 'sur', 'este', 'oeste',
    'central', 'metropolitana', 'santiago', 'valparaiso', 'concepcion', 'antofagasta',
    'temuco', 'puerto', 'montt', 'calle', 'avenida', 'pasaje', 'poblacion', 'villa',
    'sector', 'lugar', 'sitio', 'terreno', 'edificio', 'oficina', 'local', 'bodega',
    'sala', 'aula', 'patio', 'cocina', 'baño', 'comedor', 'recinto', 'dependencias',
    
    # --- TIEMPO Y FECHAS ---
    'año', 'mes', 'dia', 'hora', 'fecha', 'periodo', 'etapa', 'fase', 'ciclo',
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
    'septiembre', 'octubre', 'noviembre', 'diciembre', 'lunes', 'martes', 'miercoles',
    'jueves', 'viernes', 'sabado', 'domingo', '2023', '2024', '2025', '2026',
    'diario', 'mensual', 'anual', 'semestral', 'trimestral', 'semanal',
    'urgencia', 'emergencia', 'inmediata', 'permanente', 'transitorio',
    
    # --- ADJETIVOS GENÉRICOS (Que no dicen nada del producto) ---
    'nuevo', 'usado', 'bueno', 'malo', 'grande', 'pequeño', 'mediano', 'alto', 'bajo',
    'largo', 'corto', 'ancho', 'angosto', 'mayor', 'menor', 'superior', 'inferior',
    'interno', 'externo', 'nacional', 'internacional', 'regional', 'local', 'general',
    'especial', 'especifico', 'vario', 'varios', 'diverso', 'diversos', 'otro', 'otros',
    'respectivo', 'correspondiente', 'siguiente', 'segun', 'indicado', 'mencionado'

    #MAYUSCULA
    'CANT', 'FICHA', 'ADJUNTO', 'TECNICA', 'DEBE', 'ESPECIFICACIONES', 'COTIZACIÓN', 'MESES', 'MÉDICOS',
    'MATERIALES', 'IMAGEN', 'BLANCO', 'MUNICIPAL', 'ARCHIVO', 'MEDICAMENTOS', 'SOLICITA', 'COMPRIMIDOS',
    'AZUL', 'ROJO', 'VENCIMIENTO', 'REFERENCIA', 'PRODUCTOS', 'REQUIERE', 'SIMILAR',
    'ADJUNTA', 'COLOR', 'SEGUN', 'EQUIVALENTE', 'ACCESORIOS', 'ADJUNTAR', 'ADQUISICION'
}