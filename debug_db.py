from app import app, db, Lead

with app.app_context():
    # Get the last 3 leads created
    leads = Lead.query.order_by(Lead.id.desc()).limit(3).all()
    
    print("\n🔍 DATABASE INSPECTION REPORT:")
    print("-" * 30)
    
    if not leads:
        print("❌ No leads found in database.")
    
    for lead in leads:
        print(f"🆔 ID: {lead.id}")
        print(f"🏢 Company: {lead.company}")
        print(f"📧 Email: {lead.email}")
        # Check if body is empty or None
        body_preview = lead.email_body if lead.email_body else "[EMPTY]"
        print(f"📝 Body: {body_preview}") 
        print("-" * 30)
        