import os
import sqlite3
from dotenv import load_dotenv

load_dotenv()

def get_verified_contacts():
    """Fetches verified contacts who haven't had an email drafted or sent yet."""
    conn = sqlite3.connect(r'C:\job-automation\data\jobs.db')
    cursor = conn.cursor()
    
    # Select contacts where no email has been sent or logged yet
    cursor.execute("""
        SELECT c.contact_id, c.job_id, c.company, c.name, c.email, j.title, j.location 
        FROM contacts c
        JOIN jobs j ON c.job_id = j.job_id
        WHERE c.email_sent = 0 
        AND c.contact_id NOT IN (SELECT DISTINCT contact_id FROM email_log)
    """)
    contacts = cursor.fetchall()
    conn.close()
    return contacts

def load_templates():
    """Hardcoded dictionary matching your email_templates.txt for precise variable injection."""
    templates = {
        "TEMPLATE_1_EN": {
            "subject": "IT Support / Helpdesk – Andrei (Python, Systems Automation)",
            "body": "Hi {name},\n\nI'm a systems automation specialist in Oradea with Python, Windows/Linux diagnostics, and hands-on IT support experience. Currently working in precision manufacturing; looking for a helpdesk or back office role with an English-speaking team.\n\nQuick question: is {company} hiring for support roles right now?\n\nBest,\nAndrei\n+40 770 257 730"
        },
        "TEMPLATE_2_EN": {
            "subject": "Back Office Support – Andrei (IT Automation, Troubleshooting)",
            "body": "Hi {name},\n\nI'm an IT support specialist based in Romania with hands-on experience in systems troubleshooting, automation scripting (Python), and infrastructure diagnostics. Looking to join a team working in English.\n\nIs {company} looking for support staff right now?\n\nBest,\nAndrei\n+40 770 257 730"
        },
        "TEMPLATE_1_HU": {
            "subject": "IT Támogatás / Helpdesk – Andrei (Python, Rendszerautomatizálás)",
            "body": "Szia {name},\n\nAndrei vagyok, rendszerautomatizálás specialista Oradea-ból. Python, Windows/Linux diagnosztika, és IT támogatás tapasztalattal rendelkezem. Jelenleg gyártási szektorban dolgozom, de keresek angol nyelvű helpdesk vagy back office pozíciót.\n\nFelvesz-e a {company} támogatási csapata?\n\nÜdvözlettel,\nAndrei\n+40 770 257 730"
        }
    }
    return templates

def generate_drafts():
    print("[*] Generating email drafts for human review...")
    contacts = get_verified_contacts()
    templates = load_templates()
    
    if not contacts:
        print("[✓] No new contacts available for drafting.")
        return
        
    conn = sqlite3.connect(r'C:\job-automation\data\jobs.db')
    cursor = conn.cursor()
    
    draft_count = 0
    for contact_id, job_id, company, name, email, job_title, location in contacts:
        # Step 1: Intelligently select template language based on job title or location
        # If the job description features Hungarian characters or explicit locations, route it to HU
        title_lower = job_title.lower()
        
        if "támogatás" in title_lower or "fejlesztő" in title_lower:
            template_key = "TEMPLATE_1_HU"
        elif "back office" in title_lower:
            template_key = "TEMPLATE_2_EN"
        else:
            template_key = "TEMPLATE_1_EN" # Default safety baseline
            
        selected_template = templates[template_key]
        
        # Step 2: Safe fallback for missing names
        display_name = name if name and name != "Hiring Manager" else "there"
        if template_key == "TEMPLATE_1_HU" and display_name == "there":
            display_name = "!" # Hungarian greeting adjustment ("Szia!")
            
        # Step 3: Inject placeholders safely using python format keys
        formatted_subject = selected_template["subject"]
        formatted_body = selected_template["body"].format(name=display_name, company=company)
        
        # Step 4: Write directly to your email log table with a 'draft' state configuration
        cursor.execute("""
            INSERT INTO email_log (contact_id, subject, body, status, template_used)
            VALUES (?, ?, ?, 'draft', ?)
        """, (contact_id, formatted_subject, formatted_body, template_key))
        
        draft_count += 1
        print(f"   ↳ Draft created for {email} using {template_key}")
        
    conn.commit()
    conn.close()
    print(f"[✓] Successfully populated {draft_count} new drafts into the system pipeline.")

if __name__ == "__main__":
    generate_drafts();
