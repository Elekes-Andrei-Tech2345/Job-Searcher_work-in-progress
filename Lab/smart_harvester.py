import os
import re
import sqlite3
import requests
from bs4 import BeautifulSoup

DB_NAME = r"C:\job-automation\data\jobs.db"

def save_extracted_record(title, company, source_url):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO jobs (title, company, url, resolver_status) VALUES (?, ?, ?, 'pending')",
            (title, company, source_url)
        )
        conn.commit()
        conn.close()
        print(f"   💾 Database updated successfully: '{company}' written to active queue.")
    except Exception as e:
        print(f"   [!] Database write failure: {e}")

def scrape_url_smart(target_url):
    print(f"\n🌐 Requesting page content layer via secure handshake: {target_url}")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "hu-HU,hu;q=0.9,en-US;q=0.8,en;q=0.7"
    }
    
    try:
        # Request the page data straight into memory
        response = requests.get(target_url, headers=headers, timeout=12, allow_redirects=True)
        
        if response.status_code != 200:
            print(f"   [❌ SERVER RESPONSE] Unexpected status code: {response.status_code}")
            return
            
        html_content = response.text
        print("   ⚡ Page source text captured cleanly into RAM buffer.")
        
        # ========================================================
        # UNIVERSAL PARSER SUITE
        # ========================================================
        soup = BeautifulSoup(html_content, 'html.parser')
        extracted_company = "Unknown Company"
        extracted_title = "Technical Specialist Application"
        
        # 1. INDEED MATCH: Scan for the internal window._initialData structural payload
        meta_match = re.search(r'"companyName"\s*:\s*"([^"]+)"', html_content)
        if meta_match:
            extracted_company = meta_match.group(1).strip()
            print(f"   [✓ SUCCESS] Decrypted matching Indeed metadata schema: '{extracted_company}'")
        
        # 2. PROFESSION.HU MATCH: Extract from your verified compact header anchor tag configuration
        else:
            compact_header = soup.find(class_="dsx-job-card-compact-header")
            if compact_header:
                anchor = compact_header.find('a')
                if anchor:
                    # Capture the visible text anchor value (e.g. "FoxPost Kft.")
                    extracted_company = anchor.text.strip()
                    print(f"   [✓ SUCCESS] Decrypted company string from Profession.hu anchor layout: '{extracted_company}'")
        
        # Clean corporate legal strings uniformly across frames
        extracted_company = extracted_company.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "")
        extracted_company = extracted_company.replace("Zrt", "").replace("Kft", "").replace("Bt", "").strip().title()
        
        if extracted_company and extracted_company != "Unknown Company":
            save_extracted_record(extracted_title, extracted_company, target_url)
        else:
            print("   ❌ Analysis engine failed to isolate a valid corporate identifier pattern on this page.")
            
    except Exception as e:
        print(f"   [❌ CONNECTION ERROR] Handshake processing failed: {e}")

if __name__ == "__main__":
    # Test your universal script directly against your running local laboratory setup!
    scrape_url_smart("http://localhost:8000")
