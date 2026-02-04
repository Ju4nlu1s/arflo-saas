from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# ==========================================
# 1. MODELO DE USUARIO (Con lógica de Planes)
# ==========================================
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    # --- COLUMNAS OBLIGATORIAS (Esto es lo que faltaba) ---
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    
    # --- DATOS DE EMPRESA ---
    company_name = db.Column(db.String(150))
    company_rut = db.Column(db.String(20))
    company_address = db.Column(db.String(255))
    company_giro = db.Column(db.String(150))
    company_phone = db.Column(db.String(50))
    company_logo_url = db.Column(db.String(255))
    
    # --- CONFIGURACIÓN Y PLANES ---
    next_quote_number = db.Column(db.Integer, default=1)
    subscription_status = db.Column(db.String(50), default='free') # mensual, semestral, anual, free
    subscription_end_date = db.Column(db.DateTime)
    stripe_customer_id = db.Column(db.String(100))

    # --- RELACIONES ---
    quotes = db.relationship('Quote', backref='user', lazy=True)
    clients = db.relationship('Client', backref='user', lazy=True)

    # --- PROPIEDADES INTELIGENTES (NUEVO CÓDIGO) ---
    @property
    def has_active_plan(self):
        """Devuelve True si el usuario tiene un plan válido y vigente."""
        VALID_PLANS = ['mensual', 'semestral', 'anual']
        
        # 1. Validar nombre del plan
        if self.subscription_status not in VALID_PLANS:
            return False
            
        # 2. Validar que tenga fecha
        if not self.subscription_end_date:
            return False
            
        # 3. Validar vigencia
        if self.subscription_end_date < datetime.utcnow():
            return False
            
        return True

    @property
    def plan_name_display(self):
        """Nombre bonito para el Frontend"""
        if self.subscription_status == 'anual': return "Plan Anual"
        if self.subscription_status == 'semestral': return "Plan Semestral"
        if self.subscription_status == 'mensual': return "Plan Mensual"
        return "Sin Plan"

# ==========================================
# 2. MODELO DE CLIENTES
# ==========================================
class Client(db.Model):
    __tablename__ = 'clients'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    identifier = db.Column(db.String(50)) # RUT
    address = db.Column(db.String(255))
    city = db.Column(db.String(100))
    email = db.Column(db.String(150))
    phone = db.Column(db.String(50))

# ==========================================
# 3. MODELO DE LICITACIONES (TENDERS)
# ==========================================
class Tender(db.Model):
    __tablename__ = 'tenders'
    id = db.Column(db.Integer, primary_key=True)
    code_mp = db.Column(db.String(50), unique=True) # Código Mercado Público
    name = db.Column(db.String(500))
    description = db.Column(db.Text)
    region = db.Column(db.String(100))
    closing_date = db.Column(db.DateTime)
    budget = db.Column(db.Float, default=0.0)
    currency = db.Column(db.String(10)) # CLP, USD, UTM
    link_mp = db.Column(db.String(500))
    
    # Datos del comprador extraídos
    client_name = db.Column(db.String(255))
    client_rut = db.Column(db.String(50))
    delivery_address = db.Column(db.String(500))
    
    # Resumen extraído por IA o Scraper
    items_summary = db.Column(db.JSON) 

# ==========================================
# 4. MODELO DE COTIZACIONES (QUOTES)
# ==========================================
class Quote(db.Model):
    __tablename__ = 'quotes'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    tender_id = db.Column(db.Integer, db.ForeignKey('tenders.id'), nullable=True)
    
    quote_number = db.Column(db.String(50))
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='Draft') # Draft, Sent, Won, Lost
    is_paid = db.Column(db.Boolean, default=False)
    
    observations = db.Column(db.Text)
    delivery_condition = db.Column(db.String(200))
    delivery_date = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    oc_date = db.Column(db.DateTime)
    
    payment_type = db.Column(db.String(100)) # Contado, 30 días, etc.

    client = db.relationship('Client', backref='quotes_received', lazy=True)
    tender = db.relationship('Tender', backref='quotes', lazy=True)
    items = db.relationship('QuoteItem', backref='quote', lazy=True, cascade="all, delete-orphan")

    @property
    def total_cost(self):
        """Calcula el costo total de adquisición"""
        return sum((item.cost_price or 0) * item.quantity for item in self.items)

# ==========================================
# 5. ÍTEMS DE LA COTIZACIÓN
# ==========================================
class QuoteItem(db.Model):
    __tablename__ = 'quote_items'
    id = db.Column(db.Integer, primary_key=True)
    quote_id = db.Column(db.Integer, db.ForeignKey('quotes.id'), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    
    unit_price = db.Column(db.Float, default=0.0) # Precio Venta
    cost_price = db.Column(db.Float, default=0.0) # Precio Costo (Margen)
    
    total = db.Column(db.Float, default=0.0)