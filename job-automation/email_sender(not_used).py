import os
import sqlite3
import time
import ssl
import certifi 
from dotenv import load_dotenv
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

os.environ['SSL_CERT_FILE'] = certifi.where()

load_dotenv()

DB_PATH = r'C:\job-automation\data\jobs.db'
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL")

def send_approved_emails():
    """Scans for approved dashboard templates and transmits them via SendGrid."""
    if not SENDGRID_API_KEY or not FROM_EMAIL:
        print("[!] SendGrid configuration missing in your .env file.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Pull approved text records ready for transport
    cursor.execute("""
        SELECT e.email_id, e.contact_id, c.email, e.subject, e.body 
        FROM email_log e
        JOIN contacts c ON e.contact_id = c.contact_id
        WHERE e.status = 'approved'
    """)
    approved_emails = cursor.fetchall()

    if not approved_emails:
        print("[✓] No approved email templates waiting in transmission queue.")
        conn.close()
        return

    print(f"[*] Found {len(approved_emails)} approved emails ready for delivery...")
    sg = SendGridAPIClient(SENDGRID_API_KEY)

    for email_id, contact_id, to_email, subject, body in approved_emails:
        print(f"   ↳ Sending email to: {to_email}...")
        
        # Format the text with proper HTML break lines for clean rendering
        html_content = body.replace("\n", "<br>")

        message = Mail(
            from_email=FROM_EMAIL,
            to_emails=to_email,
            subject=subject,
            html_content=html_content
        )

        try:
            response = sg.send(message)
            if response.status_code == 202:
                print(f"   [✓] Message sent successfully to {to_email}!")
                
                # Update status records so we never double-send
                cursor.execute("UPDATE email_log SET status = 'sent' WHERE email_id = ?", (email_id,))
                cursor.execute("UPDATE contacts SET email_sent = 1, email_sent_date = CURRENT_TIMESTAMP WHERE contact_id = ?", (contact_id,))
                conn.commit()
            else:
                print(f"   [!] SendGrid returned an unexpected status: {response.status_code}")
        except Exception as e:
            print(f"   [!] Failed to transmit message to {to_email}: {e}")

        # Rate-limiting cushion safety protocol
        time.sleep(1.5)

    conn.close()
    print("[*] Delivery run completed.")

if __name__ == "__main__":
    send_approved_emails()
