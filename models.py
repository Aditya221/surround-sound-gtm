from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    api_keys = db.Column(db.Text, nullable=True)
    style_guide = db.Column(db.Text, nullable=True) 

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def set_api_keys(self, keys_dict):
        self.api_keys = json.dumps(keys_dict)
        
    def get_api_keys(self):
        if not self.api_keys:
            return {}
        return json.loads(self.api_keys)

class Lead(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Identity
    company = db.Column(db.String(100))
    lead_name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    trigger_context = db.Column(db.String(200))
    
    # Campaign & Source
    campaign = db.Column(db.String(100), default='General')
    source = db.Column(db.String(50), default='Web Search') 
    
    # CRM Core
    crm_stage = db.Column(db.String(50), default='New') # New, Drafted, Sent, Negotiation, Won
    deal_value = db.Column(db.Integer, default=0)       # e.g., $5,000
    
    # GA4 / Signals
    website_visits = db.Column(db.Integer, default=0)   # GA4 Integration
    engagement_score = db.Column(db.Integer, default=0) # Calculated 'Heat' of the lead
    
    # Content & Queue
    email_body = db.Column(db.Text)
    status = db.Column(db.String(50), default='DRAFT_GENERATED') 
    is_approved = db.Column(db.Boolean, default=False)           
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)