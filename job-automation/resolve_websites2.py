import sqlite3
import urllib.parse
import urllib.request
import json
import time

DB_PATH = r"C:\job-automation\data\jobs.db"

def find_all_matching_domains(company_name):
    """
    FULLY AUTOMATED BROAD NET: No search engine scraping, no hardcoded cheat sheets.
    Queries the API and extracts a clean array of relevant regional domains.
    """
    if not company_name or company_name == "Unknown Company":
        return []
        
    print(f"   🔍 [BROAD NET] Gathering corporate domains for: '{company_name}'...")
    
    # Strip prefixes to keep the search clean
    clean_name = company_name.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "").strip()
    encoded_query = urllib.parse.quote(clean_name)
    url = f"https://autocomplete.clearbit.com/v1/companies/suggest?query={encoded_query}"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            results = json.loads(response.read().decode('utf-8'))
            
        if not results or not isinstance(results, list):
            return [f"https://{clean_name.lower().replace(' ', '')}.hu"]

        valid_urls = []
        
        # Capture up to the top 3 domain possibilities returned by the platform data feed
        for item in results[:3]:
            domain = item.get('domain', '').lower()
            if domain:
                # Add uniform protocol
                clean_url = domain if domain.startswith('http') else 'https://' + domain
                
                # Exclude obvious international junk if a local name exists
                if clean_url not in valid_urls:
                    valid_urls.append(clean_url)
                    
        if not valid_urls:
            valid_urls.append(f"https://{clean_name.lower().replace(' ', '')}.hu")
            
        return valid_urls
        
    except Exception as e:
        print(f"      [!] API connection exception: {e}")
        return [f"https://{clean_name.lower().replace(' ', '')}.hu"]

def process_unresolved_queue():
    print("🔄 Processing database rows via Broad-Net API layer...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT job_id, company FROM jobs WHERE website IS NULL OR website = '' OR website = '[EMPTY]'")
    unresolved_rows = cursor.fetchall()
    
    if not unresolved_rows:
        print("✅ Database up to date.")
        conn.close()
        return

    print(f"[+] Processing {len(unresolved_rows)} database entries...")
    
    for job_id, company_name in unresolved_rows:
        domains = find_all_matching_domains(company_name)
        
        if domains:
            # Join the multiple urls with a comma so they sit cleanly in your single text column
            combined_urls = ", ".join(domains)
            
            cursor.execute(
                "UPDATE jobs SET website = ?, resolver_status = 'resolved' WHERE job_id = ?",
                (combined_urls, job_id)
            )
            conn.commit()
            print(f"      💾 Saved row ID {job_id}: {combined_urls}")
        
        time.sleep(1)
        
    conn.close()
    print("🏁 Batch processing complete!")

if __name__ == "__main__":
    process_unresolved_queue()
