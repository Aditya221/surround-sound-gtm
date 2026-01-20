import os
import json
import time
import requests
import google.generativeai as genai
from dotenv import load_dotenv
from models import db, Lead 

# --- Identity Configuration ---
SENDER_NAME = "Aditya Varma"
SENDER_TITLE = "Founder"
SENDER_COMPANY = "Surround Sound GTM"
SENDER_WEBSITE = "surroundsound.ai"

load_dotenv()
SIMULATION_MODE = True 

def load_api_key(key_name, user=None):
    if user:
        user_keys = user.get_api_keys()
        if user_keys.get(key_name):
            return user_keys.get(key_name)
    return os.getenv(key_name)

def get_gemini_model(api_key):
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-pro')

# --- 1. The Trainer (NEW) ---
def train_style_from_csv(csv_text, user):
    """
    Reads user's successful emails and extracts a 'Style Guide'.
    """
    if SIMULATION_MODE:
        return "Style Guide: Use short sentences. Be casual. Always mention 'ROI' in the first line."
        
    api_key = load_api_key("GEMINI_WRITER_API_KEY", user)
    if not api_key: return None
    
    try:
        model = get_gemini_model(api_key)
        prompt = f"""
        I am providing a CSV of high-converting sales emails. 
        Analyze them and extract a "Style Guide" that captures the tone, structure, and formatting.
        
        CSV DATA:
        {csv_text[:5000]} 
        
        Output ONLY the Style Guide instructions (e.g. "Use direct subject lines...", "Avoid buzzwords...").
        """
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Error training style: {e}"

# --- 2. The Scouts ---
def find_leads_perplexity(user=None):
    if SIMULATION_MODE:
        time.sleep(1)
        return [
            {"company": "TechFlow AI", "news": "Raised $12M Series A", "lead_name": "Sarah Connors", "role": "VP Sales"},
            {"company": "TechFlow AI", "news": "Raised $12M Series A", "lead_name": "John Reese", "role": "CTO"},
            {"company": "DataSync Corp", "news": "New Enterprise API", "lead_name": "Mike Ross", "role": "VP Ops"}
        ]
    
    api_key = load_api_key("PERPLEXITY_API_KEY", user)
    if not api_key: return []
    
    url = "https://api.perplexity.ai/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "llama-3.1-sonar-small-128k-online",
        "messages": [
            {"role": "system", "content": "Return JSON of 3 B2B SaaS companies funded in last 7 days. For each, list 2 key contacts."},
            {"role": "user", "content": "Find leads."}
        ]
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        return json.loads(response.json()['choices'][0]['message']['content'])
    except: return []

def analyze_linkedin_post(post_url, user=None):
    print(f"🕵️‍♂️ Analyzing LinkedIn: {post_url}")
    if SIMULATION_MODE:
        time.sleep(1.5)
        return [
            {"company": "Competitor Fan Inc", "news": f"Commented on {post_url}", "lead_name": "Alice Chen", "role": "Sales Director"},
            {"company": "Viral Post Inc", "news": f"Liked {post_url}", "lead_name": "Bob Smith", "role": "Founder"}
        ]
    return []

# --- 3. The Writer (Updated with Style Guide) ---
def generate_sales_email(lead_data, user=None):
    context = lead_data.get('news')
    
    # CHECK FOR CUSTOM STYLE
    style_instruction = ""
    if user and user.style_guide:
        style_instruction = f"IMPORTANT - Follow this Style Guide strictly: \n{user.style_guide}"
    
    if SIMULATION_MODE:
        base = f"Hi {lead_data.get('lead_name')},\n\nSaw your news: {context}.\n\n"
        if user.style_guide:
            base += f"[APPLYING USER STYLE: {user.style_guide[:30]}...]\n\n"
        base += f"Best,\n{SENDER_NAME}"
        return base

    api_key = load_api_key("GEMINI_WRITER_API_KEY", user)
    if not api_key: return "Error: Missing Key"

    try:
        model = get_gemini_model(api_key)
        prompt = f"""
        Write a cold email to {lead_data.get('lead_name')} ({lead_data.get('role')}).
        Context: {context}
        Sender: {SENDER_NAME} from {SENDER_COMPANY}.
        
        {style_instruction}
        """
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Error: {e}"

# --- 4. The Orchestrator ---
def run_sales_agent(user, campaign_name="General", input_source="search", input_value=None):
    raw_leads = []
    if input_source == 'linkedin':
        raw_leads = analyze_linkedin_post(input_value, user)
    else:
        raw_leads = find_leads_perplexity(user)
    
    new_count = 0
    for lead_data in raw_leads:
        existing = Lead.query.filter_by(company=lead_data['company'], lead_name=lead_data['lead_name'], user_id=user.id).first()
        if existing: continue

        # Simulate enrichment
        email = f"{lead_data['lead_name'].split()[0].lower()}@{lead_data['company'].replace(' ','').lower()}.com"
        
        email_body = generate_sales_email(lead_data, user)
        
        new_lead = Lead(
            user_id=user.id,
            company=lead_data['company'],
            lead_name=lead_data['lead_name'],
            email=email,
            trigger_context=lead_data['news'],
            email_body=email_body,
            status='DRAFT_GENERATED',
            campaign=campaign_name,
            source='LinkedIn' if input_source == 'linkedin' else 'Web Search',
            crm_stage='Drafted'
        )
        db.session.add(new_lead)
        new_count += 1
        
    db.session.commit()
    return new_count

# --- 5. Rewriter ---
def regenerate_email(current_body, instruction, user=None):
    # (Same as before)
    if SIMULATION_MODE: return f"Rewritten: {current_body[:20]}..."
    
    api_key = load_api_key("GEMINI_WRITER_API_KEY", user)
    model = get_gemini_model(api_key)
    prompt = f"Rewrite email: {current_body}. Instruction: {instruction}"
    response = model.generate_content(prompt)
    return response.text.strip()