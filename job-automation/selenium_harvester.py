import os
import re
import sqlite3
import time
from bs4 import BeautifulSoup
import urllib.parse
import urllib.request
import json

# Import your native system browser automation hooks
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

DB_NAME = r"C:\job-automation\data\jobs.db"

import json
import urllib.request
import urllib.parse
import re

def find_official_website(company_name):
    """
    UPGRADED: Implements your multi-layered Hungarian verification logic.
    Scores Clearbit options based on TLD, name matching, and live HTML language markers.
    """
    if not company_name or company_name == "Unknown Company":
        return None
        
    print(f"   🔍 [SMART FILTER] Running language & suffix validation for: '{company_name}'...")
    
    # Keep track of original suffixes for text matching
    has_zrt = "zrt" in company_name.lower()
    has_kft = "kft" in company_name.lower()
    
    clean_name = company_name.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "").strip()
    encoded_query = urllib.parse.quote(clean_name)
    url = f"https://autocomplete.clearbit.com/v1/companies/suggest?query={encoded_query}"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            results = json.loads(response.read().decode('utf-8'))
            
        if not results or not isinstance(results, list):
            return f"https://{clean_name.lower().replace(' ', '')}.hu" # Logical fallback format

        scored_candidates = []

        # Loop through all available options from the API feed
        for item in results:
            domain = item.get('domain', '').lower()
            api_name = item.get('name', '').lower()
            if not domain:
                continue
                
            score = 0
            clean_url = domain if domain.startswith('http') else 'https://' + domain
            
            # RULE 1: Heavy priority boost for direct Hungarian TLDs
            if domain.endswith('.hu'):
                score += 50
                
            # RULE 2: String matching comparison against the job portal name
            if clean_name.lower() in api_name or api_name in clean_name.lower():
                score += 20

            # RULE 3: Live HTML Deep-Scrape Validation (Checking for Hungarian text & characters)
            try:
                test_req = urllib.request.Request(clean_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(test_req, timeout=3) as resp:
                    if resp.status == 200:
                        raw_html = resp.read().decode('utf-8', errors='ignore').lower()
                        
                        # Look for native Hungarian vowel accents or specific common words
                        hu_char_match = len(re.findall(r'[áéíóöőúüű]', raw_html))
                        hu_keywords = any(kw in raw_html for kw in [' kft', ' zrt', ' rólunk', ' kapcsolat', ' cég ', 'állás'])
                        
                        if hu_char_match > 10: score += 30
                        if hu_keywords: score += 40
                        
            except Exception:
                # If a site completely fails to connect, dock its score significantly
                score -= 30

            scored_candidates.append((score, clean_url))

        # Sort the options so the highest matching score is right at index 0
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        
        if scored_candidates:
            top_score, top_url = scored_candidates[0]
            # If our highest scored candidate looks like a completely dead link, fallback safely
            if top_score < 0:
                fallback = f"https://{clean_name.lower().replace(' ', '')}.hu"
                print(f"   ℹ️ Low match confidence. Using safe fallback format: {fallback}")
                return fallback
                
            print(f"   🎯 [SMART FILTER SUCCESS] Selected domain: {top_url} (Match Score: {top_score})")
            return top_url

        return None
        
    except Exception as e:
        print(f"   [!] Validation loop error: {e}")
        return f"https://{clean_name.lower().replace(' ', '')}.hu"




def save_live_record(title, company, source_url, company_website):
    conn = None
    try:
        print(f"   💾 [DB DEBUG] Attempting database write for company: '{company}'")
        print(f"      -> URL: {source_url}")
        print(f"      -> Website: {company_website}")
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # DIAGNOSTIC CHECK: Print target schema to the console to verify column compatibility
        cursor.execute("PRAGMA table_info(jobs);")
        columns = [col[1] for col in cursor.fetchall()]
        print(f"   📋 [DB SCHEMA DETECTED] Table 'jobs' fields: {columns}")
        
        # Check if the fields match what we are inserting
        required_fields = ['title', 'company', 'url', 'website', 'resolver_status']
        for field in required_fields:
            if field not in columns:
                print(f"   ❌ [SCHEMA CRITICAL ERROR] Field '{field}' does not exist in your 'jobs' table!")
        
        # Execute payload insert string
        cursor.execute(
            "INSERT OR IGNORE INTO jobs (title, company, url, website, resolver_status) VALUES (?, ?, ?, ?, 'pending')",
            (title, company, source_url, company_website)
        )
        
        # Capture how many rows were actually written
        if cursor.rowcount == 0:
            print("   ⚠️ [DB WARNING] 0 rows inserted. Record might already exist (IGNORE triggered).")
        else:
            print(f"   ✅ [DB SUCCESS] Wrapped row committed successfully. Rows modified: {cursor.rowcount}")
            
        conn.commit()
    except sqlite3.OperationalError as e:
        print(f"   [❌ SQLITE OPERATIONAL ERROR] Check table/column names: {e}")
    except Exception as e:
        print(f"   [❌ DATABASE CRITICAL ERROR] Pipeline write failed: {e}")
    finally:
        if conn:
            conn.close()


def scrape_live_url_via_selenium(target_url):
    print(f"\n🚀 Initializing Live System Browser Core for: {target_url}")
    
    chrome_options = Options()
    chrome_options.add_argument("--headless=new") 
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-logging"])
    
    driver = webdriver.Chrome(options=chrome_options)
    
    extracted_company = "Unknown Company"
    extracted_title = "Technical Specialist Application"
    
    try:
        driver.get(target_url)
        print("   ⏳ Holding structural buffer thread for content compilation...")
        time.sleep(5) 
        
        html_content = driver.page_source
        print("   ⚡ Structural layer extracted directly from browser engine memory.")
        
        # ❌ REMOVED: driver.quit() from line 137. We keep it alive for the search!

        soup = BeautifulSoup(html_content, 'html.parser')
        page_text_lower = soup.get_text().lower()
        
        # 1. LIVE OUTREACH FILTER
        unwanted_vectors = [
            'értékesítő', 'ertekesito', 'sales specialist', 'telesales', 'account manager',
            'german', 'deutsch', 'német', 'nemet', 'french', 'francais', 'français', 'francia', 
            'spanish', 'espanol', 'spanyol', 'italian', 'italiano', 'olasz',
            'dutch', 'nederlands', 'holland', 'polish', 'polski', 'lengyel', 'portuguese', 'portugues', 'português', 'portugaliai',
            'finnish', 'suomi', 'finn', 'swedish', 'svenska', 'svéd', 'danish', 'dansk',
            'norwegian', 'norsk', 'norvég', 'czech', 'cestina', 'čeština', 'cseh'
        ]

        if any(noise in page_text_lower for noise in unwanted_vectors):
            if not ("helpdesk" in page_text_lower or "support" in page_text_lower):
                print("   ⚠️ [FILTER SENTINEL] Listing matched unwanted profile criteria. Skipping.")
                driver.quit() # Clean shutdown if skipped
                return 

        # 2. METADATA PARSER
        meta_desc = soup.find('meta', attrs={'property': 'og:description'})
        if meta_desc and meta_desc.get('content'):
            desc_text = meta_desc['content'].strip()
            company_match = re.search(r'(?:A\(z\)|A)\s+(.*?)\s+friss\s+állásajánlata', desc_text, re.IGNORECASE)
            if company_match:
                extracted_company = company_match.group(1).strip()
                
        if extracted_company == "Unknown Company" or not extracted_company:
            meta_title = soup.find('meta', attrs={'property': 'og:title'})
            if meta_title and meta_title.get('content'):
                title_text = meta_title['content'].strip()
                title_match = re.search(r'munka:\s*([^,;|:\-]+)', title_text, re.IGNORECASE)
                if title_match:
                    extracted_company = title_match.group(1).strip()

        if "profession" in extracted_company.lower():
            extracted_company = "Unknown Company"

        extracted_company = extracted_company.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "")
        extracted_company = extracted_company.replace("Zrt", "").replace("Kft", "").replace("Bt", "").strip()
        extracted_company = re.sub(r'\s*\([^)]*\)', '', extracted_company).strip().title()
        
        # ========================================================
        # 3. INTERCEPT STEP: Save the extracted company names directly
        # ========================================================
        if extracted_company and extracted_company != "Unknown Company" and len(extracted_company) > 2:
            # We skip the fragile live browser search step entirely here
            company_website = None 
            
            # Save the record with the company name so your queue keeps moving forward!
            save_live_record(extracted_title, extracted_company, target_url, company_website)
            print(f"   📋 [HARVESTER SUCCESS] Logged '{extracted_company}' to database.")
        else:
            print(f"   ⚠️ [PARSER FAILURE] Company identifier parsed as invalid baseline text.")

        # Close the browser session safely
        driver.quit()

    except Exception as e:
        print(f"   [❌ SELENIUM CRASH] Job page scraping failed: {e}")
        try:
            driver.quit()
        except:
            pass
        return




def process_automated_queue():
    print("[*] Accessing job link queue database...")
    db_path = r"C:\job-automation\data\jobs.db"
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT link_url FROM job_links_queue WHERE status = 'pending'")
    pending_queue = cursor.fetchall()
    conn.close()
    
    if not pending_queue:
        print("[✓] Queue clean. No pending search feeds waiting to be parsed.")
        return
        
    print(f"[+] Found {len(pending_queue)} un-scraped job links. Launching Selenium core pipeline...")
    
    for (target_url,) in pending_queue:
        scrape_live_url_via_selenium(target_url)
        
        # Update queue tracking flag metrics status tracking data pipeline elements 
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE job_links_queue SET status = 'processed' WHERE link_url = ?", (target_url,))
        conn.commit()
        conn.close()
        
        time.sleep(2)

if __name__ == "__main__":
    process_automated_queue()
