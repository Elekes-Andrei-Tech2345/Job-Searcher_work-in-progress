import sqlite3
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
import re
import time
import sys

DB_PATH = r"C:\job-automation\data\jobs.db"

def find_official_website(company_name):
    if not company_name or company_name == "Unknown Company":
        print("   ⚠️ Company name is empty or unknown. Skipping.")
        return None
        
    # Clean the query text string safely
    query_text = company_name.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "").strip()
    encoded_query = urllib.parse.quote(f"{query_text} hivatalos weboldal")
    url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
    
    print(f"   🔍 [HTTP REQUEST] Connecting to DuckDuckGo HTML Core for: '{query_text}'...")
    print(f"      -> URL Target: {url}")
    
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        )
        
        with urllib.request.urlopen(req, timeout=7) as response:
            html_content = response.read()
            
        print(f"   ⚡ [HTTP SUCCESS] Received {len(html_content)} bytes of markup data.")
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # FIX: Target DDG's actual organic link anchor elements
        search_links = soup.find_all('a', class_='result__url')
        print(f"   📋 [PARSER INFO] Found {len(search_links)} total structural links on the search results page.")
        
        for link in search_links:
            href = link.get('href', '').strip()
            
            # FIX: Use clean URL parsing parameters instead of volatile string splitting
            if 'uddg=' in href:
                try:
                    parsed_query = urllib.parse.urlparse(href).query
                    query_params = urllib.parse.parse_qs(parsed_query)
                    parsed_url = query_params.get('uddg', [None])[0]
                    if parsed_url:
                        parsed_url = urllib.parse.unquote(parsed_url)
                except Exception as split_err:
                    print(f"      [!] Link extraction token handling error: {split_err}")
                    continue
            else:
                parsed_url = href
                
            if parsed_url and parsed_url.startswith('http'):
                # Ignore major social networks, job platforms, and internal loops
                if not any(block in parsed_url.lower() for block in ['duckduckgo.com', 'facebook.com', 'linkedin.com', 'profession.hu', 'instagram.com', 'youtube.com']):
                    print(f"   🎯 [EXTRACTED] Real Domain Isolated: {parsed_url}")
                    return parsed_url
                    
        fallback_url = f"https://{query_text.lower().replace(' ', '')}.hu"
        print(f"   ⚠️ No organic external target matched out of links. Generating fallback: {fallback_url}")
        return fallback_url
        
    except Exception as e:
        print(f"   ❌ [CRITICAL NETWORK ERROR] HTTP request failed for {company_name}: {e}")
        fallback_url = f"https://{query_text.lower().replace(' ', '')}.hu"
        return fallback_url


def process_all_queue_records():
    print("\n" + "="*80)
    print("           DIAGNOSTIC RESOLVER PIPELINE WAKING UP")
    print("="*80)
    
    try:
        print(f"🔄 Connecting to target SQL file destination: {DB_PATH}")
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # CHANGED: We pull ALL entries regardless of status to completely force a re-write test!
        cursor.execute("SELECT job_id, company FROM jobs")
        target_rows = cursor.fetchall()
        
        print(f"📋 [DATABASE METRIC] Found {len(target_rows)} total records inside your data table.")
        
        if not target_rows:
            print("   ⚠️ The 'jobs' table is completely empty on disk! Run selenium_harvester.py first.")
            conn.close()
            return
            
        for job_id, company_name in target_rows:
            print(f"\n[ROW PROCESSOR #{job_id}] TARGET INDIVIDUAL: '{company_name}'")
            real_url = find_official_website(company_name)
            
            if real_url:
                print(f"   💾 Writing target URL payload string back to row key index {job_id}...")
                cursor.execute(
                    "UPDATE jobs SET website = ?, resolver_status = 'resolved' WHERE job_id = ?",
                    (real_url, job_id)
                )
                conn.commit()
                print(f"   ✅ [UPDATE SUCCESS] Database entry synchronized.")
            else:
                print(f"   ❌ No valid URL payload generated for row key index {job_id}")
                
            time.sleep(1.5) # Polite throttle gap
            
        conn.close()
        print("\n🏁 [PIPELINE TERMINATION] All processing chains concluded cleanly!")
        
    except sqlite3.Error as db_err:
        print(f"\n❌ [DATABASE OPERATIONS CRASH] SQLite internal transaction dropped: {db_err}")
    except Exception as general_err:
        print(f"\n❌ [UNEXPECTED ENGINE CRASH] Script hit a macro runtime logic wall: {general_err}")

if __name__ == "__main__":
    process_all_queue_records()
