import os
import random
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
from models import db, User, Lead
from sales_engine import run_sales_agent, train_style_from_csv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-prod'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# --- CORE ROUTES ---

@app.route('/')
@login_required
def dashboard():
    # The "Feed" view (Drafts only)
    drafts = Lead.query.filter(
        Lead.user_id == current_user.id, 
        Lead.status.in_(['DRAFT_GENERATED', 'DRAFT_READY', 'RE-ITERATED'])
    ).order_by(Lead.id.desc()).all()
    return render_template('dashboard.html', drafts=drafts)

@app.route('/crm')
@login_required
def crm_board():
    # The "Kanban" view
    leads = Lead.query.filter_by(user_id=current_user.id).all()
    
    # Organize by Stage
    board = {
        'New': [l for l in leads if l.crm_stage == 'New' or l.crm_stage is None],
        'Drafted': [l for l in leads if l.crm_stage == 'Drafted'],
        'Sent': [l for l in leads if l.crm_stage == 'Sent'],
        'Won': [l for l in leads if l.crm_stage == 'Won']
    }
    
    # Calculate Total Pipeline Value
    pipeline_value = sum(l.deal_value for l in leads)
    
    return render_template('crm.html', board=board, pipeline_value=pipeline_value)

@app.route('/analytics')
@login_required
def analytics():
    leads = Lead.query.filter_by(user_id=current_user.id).all()
    
    total = len(leads)
    sent = len([l for l in leads if l.crm_stage in ['Sent', 'Won']])
    won = len([l for l in leads if l.crm_stage == 'Won'])
    
    conversion_rate = round((won / sent * 100), 1) if sent > 0 else 0
    
    # Simulated data for the chart
    chart_data = [5, 12, 19, 15, 25, 30] # Mock "Leads per Day"
    
    return render_template('analytics.html', total=total, sent=sent, won=won, conversion=conversion_rate, chart_data=chart_data)

# --- GA4 SIMULATOR ---
@app.route('/simulate_ga4_hit/<int:lead_id>', methods=['POST'])
@login_required
def simulate_ga4_hit(lead_id):
    lead = db.session.get(Lead, lead_id)
    if lead and lead.user_id == current_user.id:
        # Simulate a "Ping" from GA4
        lead.website_visits += 1
        lead.engagement_score += 10 # Hot lead!
        
        # If score is high, auto-move to 'Won' or notify (Simulated)
        flash(f"📡 GA4 SIGNAL: {lead.lead_name} visited your pricing page! Score: {lead.engagement_score}", "success")
        
        if lead.engagement_score >= 20 and lead.crm_stage == 'Sent':
            lead.crm_stage = 'Won' # Auto-close deal logic demo
            lead.deal_value = 5000
            flash(f"🎉 Deal Auto-Closed! {lead.lead_name} converted based on high intent.", "success")
            
        db.session.commit()
        
    return redirect(url_for('crm_board'))

# --- EXISTING ROUTES (Login, Register, Settings, Run, Actions) ---
# (Paste the standard routes here: login, register, logout, settings, upload_training_data, run, regenerate, toggle, approve, delete)
# ENSURE 'run_agent' sets crm_stage='Drafted' when creating leads!

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('register'))
        new_user = User(email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        keys = {
            "PERPLEXITY_API_KEY": request.form.get('perplexity_key'),
            "HUNTER_API_KEY": request.form.get('hunter_key'),
            "GEMINI_WRITER_API_KEY": request.form.get('gemini_key')
        }
        current_user.set_api_keys(keys)
        db.session.commit()
        flash("Settings saved.", "success")
        return redirect(url_for('settings'))
    current_keys = current_user.get_api_keys()
    return render_template('settings.html', api_keys=current_keys, style_guide=current_user.style_guide)

@app.route('/upload_training_data', methods=['POST'])
@login_required
def upload_training_data():
    if 'file' not in request.files:
        return redirect(url_for('settings'))
    file = request.files['file']
    if file:
        csv_content = file.read().decode('utf-8')
        extracted_style = train_style_from_csv(csv_content, current_user)
        if extracted_style:
            current_user.style_guide = extracted_style
            db.session.commit()
            flash('Success! Agent has learned your style.', 'success')
    return redirect(url_for('settings'))

@app.route('/run', methods=['POST'])
@login_required
def run_agent():
    try:
        campaign_name = request.form.get('campaign_name') or "General"
        input_type = request.form.get('input_type')
        input_value = request.form.get('input_value')
        new_leads_count = run_sales_agent(current_user, campaign_name, input_type, input_value)
        if new_leads_count > 0:
            flash(f"⚡ Success! {new_leads_count} leads found.", "success")
        else:
            flash(f"No new leads found.", "info")
    except Exception as e:
        flash(f"Error: {str(e)}", "error")
    return redirect(url_for('dashboard'))

@app.route('/regenerate_draft/<int:draft_id>', methods=['POST'])
@login_required
def regenerate_draft(draft_id):
    lead = db.session.get(Lead, draft_id)
    if not lead or lead.user_id != current_user.id:
        return redirect(url_for('dashboard'))
    instruction = request.form.get('instruction')
    if instruction == 'custom':
        custom_text = request.form.get('custom_instruction')
        instruction = custom_text if custom_text else "Make it better"
    from sales_engine import regenerate_email 
    new_body = regenerate_email(lead.email_body, instruction, current_user)
    lead.email_body = new_body
    db.session.commit()
    flash("Draft updated.", "info")
    return redirect(url_for('dashboard'))

@app.route('/toggle_approval/<int:draft_id>', methods=['POST'])
@login_required
def toggle_approval(draft_id):
    lead = db.session.get(Lead, draft_id)
    if lead and lead.user_id == current_user.id:
        lead.is_approved = not lead.is_approved
        lead.status = "DRAFT_READY" if lead.is_approved else "DRAFT_GENERATED"
        # CRM LOGIC
        if lead.is_approved:
             lead.crm_stage = "Drafted"
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/approve_draft', methods=['POST'])
@login_required
def approve_draft():
    draft_id = request.form.get('draft_id')
    email_body = request.form.get('email_body')
    lead = db.session.get(Lead, draft_id)
    if lead and lead.user_id == current_user.id:
        lead.email_body = email_body
        lead.status = 'Sent'
        lead.crm_stage = 'Sent' # MOVE TO SENT COLUMN
        lead.deal_value = 1000  # Assign potential value
        db.session.commit()
        flash(f"Draft sent.", "success")
    return redirect(url_for('dashboard'))

@app.route('/delete_draft/<int:draft_id>', methods=['POST'])
@login_required
def delete_draft(draft_id):
    lead = db.session.get(Lead, draft_id)
    if lead and lead.user_id == current_user.id:
        db.session.delete(lead)
        db.session.commit()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)