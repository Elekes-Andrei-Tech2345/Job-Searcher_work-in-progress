import sqlite3
import time
import urllib.parse
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

DB_NAME = r"C:\job-automation\data\jobs.db"

def init_db():
    """Ensures our link queue tracking table matches our pipeline needs"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_links_queue (
            link_url TEXT PRIMARY KEY,
            status TEXT DEFAULT 'pending'
        )
    ''')
    conn.commit()
    conn.close()

def save_discovered_links(links_list):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    saved_count = 0
    
    for link in links_list:
        try:
            # Using INSERT OR IGNORE so we never scrape or store duplicate links twice
            cursor.execute("INSERT OR IGNORE INTO job_links_queue (link_url, status) VALUES (?, 'pending')", (link,))
            if cursor.rowcount > 0:
                saved_count += 1
        except Exception:
            continue
            
    conn.commit()
    conn.close()
    return saved_count

def scan_profession_hu_feed(keywords):
    init_db()
    
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    
    driver = webdriver.Chrome(options=chrome_options)
    all_discovered_links = set()
    
    for query in keywords:
        # Encode keywords so spaces or accents match URL encoding standards safely
        encoded_query = urllib.parse.quote(query)
        target_url = f"https://profession.hu/allasok/{encoded_query}"
        
        print(f"\n🔍 Opening search feed for keyword target: '{query}'")
        print(f"🔗 Target: {target_url}")
        
        try:
            driver.get(target_url)
            time.sleep(4) # Allow search index engine results to load into the view
            
            html_content = driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Loop through all anchor elements on the page looking for deep job listing links
            for anchor in soup.find_all('a', href=True):
                href = anchor['href']
                if "/allas/" in href and "profession.hu" in href:
                    # Clean trailing tracking tokens out of the link if they exist
                    clean_url = href.split('?')[0]
                    all_discovered_links.add(clean_url)
                    
            print(f"   [✓] Temporary batch size for keyword '{query}': {len(all_discovered_links)} links in cache.")
            
        except Exception as e:
            print(f"   [❌ FEED ERROR] Failed scanning keyword index layer: {e}")
            continue
            
    driver.quit()
    
    # Save the links permanently to the database table queue
    new_records = save_discovered_links(list(all_discovered_links))
    print(f"\n🏁 [SCAN COMPLETE] Discovered {len(all_discovered_links)} total links.")
    print(f"   📥 Successfully injected {new_records} BRAND NEW un-scraped links into your pipeline queue.")

if __name__ == "__main__":
    target_keywords = [
        "it-programozas-fejlesztes/1,10?company_size=sme", 
        "it-uzemeltetes-telekommunikacio/1,25?company_size=sme"
    ]
    scan_profession_hu_feed(target_keywords)
