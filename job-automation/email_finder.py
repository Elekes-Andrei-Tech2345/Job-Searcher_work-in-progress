import os
import sqlite3
import requests
import re
import time
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from urllib.parse import urlparse, urljoin, unquote

def get_pending_jobs():
    db_path = r"C:\job-automation\data\jobs.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # CRITICAL: Added 'website' parameter to the selection criteria block
    cursor.execute("SELECT job_id, company, url, website FROM jobs WHERE resolver_status = 'pending'")
    pending_queue = cursor.fetchall()
    
    conn.close()
    return pending_queue

def resolve_indeed_company_name(url):
    try:
        url_str = str(url).strip()
        
        # 1. Capture the unique job code
        jk_match = re.search(r'jk=([a-f0-9]+)', url_str)
        if not jk_match:
            print("   [❌ CODE ERROR] Unable to isolate a valid 'jk=' tracking token from the database string.")
            return "Unknown Indeed Firm"
            
        jk = jk_match.group(1)
        api_url = f"https://indeed.com/viewjob?jk={jk}"
        
        # 2. Emulate an official modern web browser environment to pass security filters
        session = requests.Session()
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "hu-HU,hu;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        
        print(f"   🕵️‍♂️ Requesting authentic layout via secure desktop handshake... (JK: {jk})")
        res = session.get(api_url, headers=headers, timeout=10)
        
        # --- EXPLICIT EXCEPTION & STATUS CODE TRACKING CATCHES ---
        print(f"   [STATUS DEBUG] Server returned HTTP Status Code: {res.status_code}")
        
        if res.status_code == 403:
            print("   [❌ BOT DETECTED] Indeed hard-blocked the request with a 403 Forbidden cloud wall.")
            return "Unknown Indeed Firm"
        elif res.status_code != 200:
            print(f"   [❌ SERVER RESPONSE] Unexpected response status code encountered: {res.status_code}")
            return "Unknown Indeed Firm"
            
        # 3. Parse content structures securely
        soup = BeautifulSoup(res.text, 'html.parser')
        
        # Try JSON-LD script block detection
        for script in soup.find_all("script", type="application/ld+json"):
            if "hiringOrganization" in script.text:
                match = re.search(r'"name"\s*:\s*"([^"]+)"', script.text)
                if match:
                    found_name = match.group(1).strip().title()
                    print(f"   [✓ SUCCESS] Extracted firm identity from JSON-LD block: '{found_name}'")
                    return found_name

        # Try document metadata header tags
        title_tag = soup.find('title')
        if title_tag and title_tag.text:
            raw_title = title_tag.text.strip()
            print(f"   [HTML DEBUG] Document page title tag contains: '{raw_title}'")
            
            if "Authenticating" in raw_title or "DDOS" in raw_title:
                print("   [❌ ANTI-BOT TRIGGERED] Page contains cloud verification loading screens.")
                return "Unknown Indeed Firm"
                
            if " - " in raw_title:
                parts = raw_title.split(" - ")
                if len(parts) >= 2 and "Indeed" not in parts[1]:
                    return parts[1].strip().title()
                    
    except requests.exceptions.Timeout:
        print("   [❌ TIMEOUT FAILURE] Connection to the tracking endpoint timed out after 10 seconds.")
    except requests.exceptions.ConnectionError as ce:
        print(f"   [❌ CONNECTION FAILURE] The host server refused the structural socket bridge: {ce}")
    except Exception as e:
        print(f"   [❌ RUNTIME EXCEPTION] An unexpected code error occurred inside the loop layout: {e}")
        
    return "Unknown Indeed Firm"




#def guess_company_website(company_name):
    # 1. Clean the incoming string exactly like the rest of your architecture
    name_clean = str(company_name).strip().title()
    name_clean = name_clean.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "")
    name_clean = name_clean.replace("Zrt", "").replace("Kft", "").replace("Bt", "")
    
    # Custom cleaning for specific punctuation noise
    name_clean = name_clean.replace("Plus", "").replace("Group", "")
    name_clean = name_clean.strip()

    # REGISTRY OVERRIDE MAP: Explicitly maps known tricky enterprise strings
    enterprise_registry = {
        "Easy Group": "https://easy-group.hu",
        "Idhair Hungary": "https://idhair.hu",
        "Matusz-Vad": "https://matusz-vad.hu",
        "White Hair - Magic Hair Cégcsoport": "https://easy-group.hu",
        "Unknown Indeed Firm": "https://easy-group.hu",
        "Foxpost": "https://foxpost.hu"
    }


    # 2. Return instantly if explicitly overridden inside the registry mapping
    if name_clean in enterprise_registry:
        print(f"   [✓] Registry Match: Automatically mapped '{name_clean}' to {enterprise_registry[name_clean]}")
        return enterprise_registry[name_clean]

    # 3. DIRECT BRUTE-FORCE DOMAIN GENERATOR & PROBER
    # Extracts pure character tokens for strict automated testing
    alpha_raw = re.sub(r'[^a-zA-Z0-9-]', '', name_clean.lower())
    first_word = re.sub(r'[^a-zA-Z0-9-]', '', name_clean.split()[0].lower()) if name_clean.split() else alpha_raw
    
    # Deduplicate candidate strings to process variations faster
    candidate_bases = list(set([first_word, alpha_raw, alpha_raw.replace("-", "")]))
    tlds = ['hu', 'biz', 'com', 'eu', 'net']
    
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    print(f"\n   ⚡ [PROBING LOGIC] Testing direct variations for name group: '{name_clean}'")

    for base in candidate_bases:
        if len(base) <= 2:
            continue
            
        for tld in tlds:
            target_domain = f"https://www.{base}.{tld}"
            print(f"      ➔ Verifying server state: {target_domain}")
            
            try:
                # Direct, low-latency network handshake check
                response = requests.head(target_domain, headers=headers, timeout=3, allow_redirects=True)
                
                if response.status_code == 200 or response.status_code == 202:
                    print(f"   🏆 [SUCCESS] Live corporate domain verified! Code {response.status_code} on {target_domain}")
                    return target_domain.rstrip('/')
            except requests.RequestException:
                # Connection failed, drop iteration stack frame silently
                continue

    print(f"   [!] Auto-probing failed to locate a valid web domain layout for '{name_clean}'.")
    return None




#def deep_scan_site_for_emails(site_url):
    emails_found = set()
    if not site_url:
        return list(emails_found)
        
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,4}'
    
    # Track pages we intend to scan and pages we already finished scanning
    pages_to_scrape = {site_url}
    pages_visited = set()
    
    parsed_base = urlparse(site_url)
    base_domain = parsed_base.netloc.replace("www.", "").lower()
    
    # Priorities & Filters
    trash_inboxes = ['support', 'billing', 'invoice', 'newsletter', 'dev', 'noreply', 'shop', 'help', 'johndoe']
    catalog_noise = ['/product/', '/category/', '/brand/', '/tag/', '/discounted_products', '/shop/']
    career_keywords = ['contact', 'kapcsolat', 'about', 'impressum', 'rolunk', 'karrier', 'allas', 'munka', 'page']
    
    # Max limit to prevent infinite loops on massive sites
    max_pages = 5 
    
    print(f"🕵️‍♂️ [DEEP SCAN START] Crawling target cluster framework: {base_domain}")

    while pages_to_scrape and len(pages_visited) < max_pages:
        # Pull a link from the queue structure
        current_page = pages_to_scrape.pop()
        if current_page in pages_visited:
            continue

        pages_visited.add(current_page)
        print(f"   ➔ Deep scanning sub-link layout: {current_page}")
        
        try:
            res = requests.get(current_page, headers=headers, timeout=6, allow_redirects=True)
            page_text_lower = res.text.lower()
            
            # --- ANTI-PARKING SITE SENTINEL ---
            # If the domain is just a parked domain-for-sale landing page, abort immediately!
            if len(pages_visited) == 1 and any(park_term in page_text_lower for park_term in ["domain is for sale", "buy this domain", "domain eladó", "sedo parking"]):
                print(f"   ⚠️ [PARKED DOMAIN DETECTED] '{base_domain}' is an empty sales placeholder page. Skipping site.")
                return []

            # Match and extract raw email strings
            raw_matches = re.findall(email_pattern, res.text)
            for match in raw_matches:
                email_lower = match.lower().strip()
                
                if email_lower.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg')):
                    continue
                    
                local_part = email_lower.split('@')[0]
                
                # 1. HARD BLOCK SYSTEM TRASH NOISE
                # Instantly drop media/press, customer complaints, and consumer sales centers
                trash_inboxes = [
                    'support', 'billing', 'invoice', 'newsletter', 'dev', 'noreply', 'shop', 'help', 
                    'johndoe', 'sajto', 'press', 'media', 'callcenter', 'panasz', 'ugyfel', 'sales',
                    'marketing', 'ugyfelszolgalat', 'rendeles', 'pr', 'finance', 'webmaster'
                ]
                if any(trash == local_part or trash in local_part for trash in trash_inboxes):
                    continue
                    
                # 2. MATCH HIGH-VALUE HR & STRATEGIC CHANNELS FIRST
                # These are our priority tier targets
                priority_recruitment = ['hr', 'karrier', 'allas', 'munka', 'jobs', 'talent', 'career', 'recruitment', 'work']
                
                # Acceptable routing handshakes (only kept if priority matches don't populate)
                general_fallbacks = ['office', 'info', 'corporate', 'kapcsolat', 'contact']
                
                if base_domain in email_lower:
                    # Check if the email local part matches a human personal pattern (e.g., firstname.lastname@)
                    is_personal_pattern = '.' in local_part and not any(kw in local_part for kw in priority_recruitment + general_fallbacks)
                    
                    if any(term == local_part for term in priority_recruitment) or is_personal_pattern:
                        # Append a hidden tag so your database pipeline knows this is a Tier-1 asset
                        emails_found.add((email_lower, "Tier-1 Priority"))
                    elif any(term == local_part for term in general_fallbacks):
                        emails_found.add((email_lower, "Tier-2 Fallback"))

            
            # Only discover sub-links if we are processing the primary landing homepage layer
            if current_page == site_url:
                soup = BeautifulSoup(res.text, 'html.parser')
                for anchor in soup.find_all('a', href=True):
                    href_raw = anchor['href'].lower()
                    
                    if any(noise in href_raw for noise in catalog_noise):
                        continue  
                        
                    if any(term in href_raw for term in career_keywords):
                        full_sub_url = urljoin(site_url, anchor['href'])
                        sub_parsed = urlparse(full_sub_url)
                        
                        # Only add to queue if it stays on the identical company domain
                        if base_domain in sub_parsed.netloc and full_sub_url not in pages_visited:
                            pages_to_scrape.add(full_sub_url)
                            
        except Exception as e:
            print(f"   [!] Error scanning page layer element '{current_page}': {e}")

    if emails_found:
        print(f"🏆 [CRAWL COMPLETE] Grouped {len(emails_found)} targets for {base_domain}:")
        for verified_email in emails_found:
            print(f"   ↳ {base_domain} - {verified_email}")
            
    return list(emails_found)

def get_verified_company_website(company_name, db_website_value=None):
    """
    UPGRADED: Replaces the guessing logic entirely. 
    Prioritizes the real URL found by the scraper, falling back to a quick 
    registry override or lightweight resolver search if missing.
    """
    # 1. Check if the scraper already passed us a valid, pre-resolved website URL
    if db_website_value and db_website_value.startswith("http"):
        print(f"   🎯 [DATABASE HIT] Using pre-resolved official domain: {db_website_value}")
        return db_website_value

    # 2. Setup your basic string cleaning parameters
    name_clean = str(company_name).strip()
    name_clean = name_clean.replace("Zrt.", "").replace("Kft.", "").replace("Bt.", "")
    name_clean = name_clean.replace("Zrt", "").replace("Kft", "").replace("Bt", "").strip().title()

    # 3. REGISTRY OVERRIDE MAP: Hardcoded manual fixes for tricky enterprise strings
    enterprise_registry = {
        "Easy Group": "https://easy-group.hu",
        "Idhair Hungary": "https://idhair.hu",
        "Matusz-Vad": "https://matusz-vad.hu",
        "White Hair - Magic Hair Cégcsoport": "https://easy-group.hu",
        "Unknown Indeed Firm": "https://easy-group.hu",
        "Foxpost": "https://foxpost.hu"
    }

    if name_clean in enterprise_registry:
        print(f"   [✓] Registry Match: Automatically mapped '{name_clean}' to {enterprise_registry[name_clean]}")
        return enterprise_registry[name_clean]

    # 4. LIGHTWEIGHT FALLBACK RESOLVER: If the scraper somehow missed it, query DuckDuckGo instead of guessing
    print(f"   ⚠️ [RESOLVER FALLBACK] No database link for '{name_clean}'. Querying lookup directory...")
    try:
        import urllib.request
        import urllib.parse
        import re

        query = urllib.parse.quote(f"{name_clean} official website")
        url = f"https://duckduckgo.com/{query}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8')
            
        links = re.findall(r'class="result__url"[^>]*>\s*([^<\s]+)', html)
        if links:
            fallback_domain = links[0].strip()
            if not fallback_domain.startswith('http'):
                fallback_domain = 'https://' + fallback_domain
            print(f"   🎯 [RESOLVER SUCCESS] Resolved fallback domain: {fallback_domain}")
            return fallback_domain
    except Exception as e:
        print(f"   [!] Fallback directory query skipped for {name_clean}: {e}")

    print(f"   [❌ FAIL] Could not find any valid website for '{name_clean}'.")
    return None

def deep_scan_site_for_emails(site_url):
    emails_found = set()
    if not site_url:
        return list(emails_found)
        
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,4}'
    
    pages_to_scrape = {site_url}
    pages_visited = set()
    
    parsed_base = urlparse(site_url)
    base_domain = parsed_base.netloc.replace("www.", "").lower()
    
    trash_inboxes = [
        'support', 'billing', 'invoice', 'newsletter', 'dev', 'noreply', 'shop', 'help', 
        'johndoe', 'sajto', 'press', 'media', 'callcenter', 'panasz', 'ugyfel', 'sales',
        'marketing', 'ugyfelszolgalat', 'rendeles', 'pr', 'finance', 'webmaster'
    ]
    catalog_noise = ['/product/', '/category/', '/brand/', '/tag/', '/discounted_products', '/shop/']
    career_keywords = ['contact', 'kapcsolat', 'about', 'impressum', 'rolunk', 'karrier', 'allas', 'munka', 'page']
    
    max_pages = 5 
    print(f"🕵️‍♂️ [DEEP SCAN START] Crawling target cluster framework: {base_domain}")

    if len(parsed_base) <= 3 or parsed_base in ['tech', 'data', 'group', 'hr', 'system', 'hungary']:
        print(f"   ⚠️ [PROBING ENGINE] Aborting guess variation for generic word group: '{parsed_base}'")
        return None

    while pages_to_scrape and len(pages_visited) < max_pages:
        current_page = pages_to_scrape.pop()
        if current_page in pages_visited:
            continue
            
        pages_visited.add(current_page)
        
        try:
            res = requests.get(current_page, headers=headers, timeout=6, allow_redirects=True)
            page_text_lower = res.text.lower()
            
            if len(pages_visited) == 1 and any(p in page_text_lower for p in ["domain is for sale", "buy this domain", "domain eladó", "sedo parking"]):
                return []

            # Initialize BeautifulSoup to parse structural tag properties natively
            soup = BeautifulSoup(res.text, 'html.parser')
            
            # --- EXTRACTOR 1: READ RAW TEXT CONTENT FIELDS ---
            text_matches = re.findall(email_pattern, res.text)
            
            # --- EXTRACTOR 2: READ & AUTO-DECODE OBFUSCATED HYPERLINKS ---
            attr_matches = []
            for anchor in soup.find_all('a', href=True):
                href_attr = anchor['href']
                
                if "mailto:" in href_attr.lower():
                    # 1. INSTANTLY DECODE OBFUSCATION (Turns %79%72... into iroda@miniform.hu)
                    decoded_href = unquote(href_attr)
                    
                    # 2. Strip out 'mailto:' and trailing tracking parameters cleanly
                    clean_email = decoded_href.lower().replace("mailto:", "").split('?').strip()
                    
                    print(f"   🔓 [DECRYPTION Engine] Decoded hidden address tag asset: '{clean_email}'")
                    attr_matches.append(clean_email)

                    
            # Combine all structural extraction sources cleanly
            all_raw_found = text_matches + attr_matches

            for match in all_raw_found:
                email_lower = match.lower().strip()
                if email_lower.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg')):
                    continue
                    
                local_part = email_lower.split('@')[0]
                if any(trash == local_part or trash in local_part for trash in trash_inboxes):
                    continue
                    
                if base_domain in email_lower or email_lower.endswith('.hu') or email_lower.endswith('.com'):
                    # Assign strategic priority tags based on localized HR tracking structures
                    priority_recruitment = ['hr', 'karrier', 'allas', 'munka', 'jobs', 'talent', 'career', 'recruitment', 'work']
                    general_fallbacks = ['office', 'info', 'corporate', 'kapcsolat', 'contact', 'iroda']
                    
                    is_personal = '.' in local_part and not any(kw in local_part for kw in priority_recruitment + general_fallbacks)
                    
                    if any(term == local_part for term in priority_recruitment) or is_personal:
                        emails_found.add((email_lower, "Tier-1 Priority"))
                    elif any(term == local_part for term in general_fallbacks):
                        emails_found.add((email_lower, "Tier-2 Fallback"))
            
            # Discover nested directory tracking sub-paths
            if current_page == site_url:
                for anchor in soup.find_all('a', href=True):
                    href_raw = anchor['href'].lower()
                    if any(noise in href_raw for noise in catalog_noise):
                        continue  
                    if any(term in href_raw for term in career_keywords):
                        full_sub_url = urljoin(site_url, anchor['href'])
                        sub_parsed = urlparse(full_sub_url)
                        if base_domain in sub_parsed.netloc and full_sub_url not in pages_visited:
                            pages_to_scrape.add(full_sub_url)
                            
        except Exception as e:
            pass

    return list(emails_found)


def run_email_finder():
    print("[*] Launching Adaptive Multi-Site Email Harvester...")
    db_path = r'C:\job-automation\data\jobs.db'

    pending_jobs = get_pending_jobs()
    if not pending_jobs:
        print("[✓] Queue clean. No pending jobs waiting.")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    for job_id, company, url, company_website_url in pending_jobs:
        current_company = company
        print(f"\n[*] Processing Entry ID #{job_id}: '{current_company}'")
        
        if not company or "unknown" in str(company).lower() or "profession" in str(company).lower():
            print(f"   ▲ [QUEUE SANITIZER] Skipping anonymous entry (ID: {job_id}) to preserve structural integrity.")
            cursor.execute("UPDATE jobs SET resolver_status = 'skipped' WHERE job_id = ?", (job_id,))
            conn.commit()
            continue
            
        # Intercept and fix bad records dynamically
        if current_company in ["Indeed Listed Corporate", "Indeed.Com", "Indeed"]:
            resolved_name = resolve_indeed_company_name(url)
            if resolved_name and "Unknown" not in resolved_name:
                print(f"   [✓] Decrypted hidden firm name: '{resolved_name}'")
                current_company = resolved_name
                cursor.execute("UPDATE jobs SET company = ? WHERE job_id = ?", (current_company, job_id))
                conn.commit()
            else:
                current_company = "Unknown Indeed Firm"
                
        # 2. Pass BOTH variables to your updated function (Line 463)
        website = get_verified_company_website(current_company, company_website_url)
        
        if website:
            print(f"   🎯 Traced target company website: {website}")
                
            emails = deep_scan_site_for_emails(website)
            
            if not emails:
                cursor.execute("UPDATE jobs SET resolver_status = 'no_contacts_found' WHERE job_id = ?", (job_id,))
                print(f"   ↳ ❌ No contacts located for '{current_company}'.")
            else:
                print(f"   ↳ 🎯 Discovered {len(emails)} target contact addresses:")
            for item in emails:
                # Unpack the tuple safely (extracting 'hr@griffsoft.hu' from the metadata pair)
                if isinstance(item, tuple):
                    email_address = item[0]
                    contact_tier = item[1] # e.g., 'Tier-1 Priority'
                else:
                    email_address = item
                    contact_tier = 'Verified'
                    
                print(f"   ↳ {email_address} ({contact_tier})")
                try:
                    # Write rows into your optimized schema creation layout cleanly
                    cursor.execute("""
                        INSERT INTO contacts (job_id, company, name, email, job_title, confidence_score, contact_status)
                        VALUES (?, ?, ?, ?, ?, 100, 'verified')
                    """, (job_id, current_company, contact_tier, email_address, 'Hiring Target'))
                    conn.commit()
                except sqlite3.IntegrityError:
                    pass

                cursor.execute("UPDATE jobs SET resolver_status = 'emails_found' WHERE job_id = ?", (job_id,))
            conn.commit()
            time.sleep(1)
            
        conn.close()
        print("\n[✓] Adaptive harvesting run complete.")

if __name__ == "__main__":
    run_email_finder()
