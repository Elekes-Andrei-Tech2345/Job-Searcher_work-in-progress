import re
import time
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

TEST_URL = "https://www.profession.hu/allas/junior-konyvelo-computax-plus-kft-budapest-3015673"

def run_isolated_pipeline_test(target_url):
    print(f"🚀 [TEST START] Initializing Headless Selenium Engine...")
    
    chrome_options = Options()
    chrome_options.add_argument("--headless=new") 
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print(f"🔗 Navigating to test page...")
        driver.get(target_url)
        
        print("⏳ Waiting 5 seconds for page content...")
        time.sleep(5) 
        
        html_content = driver.page_source
        driver.quit()
        print("⚡ Page memory captured. Browser process closed cleanly.")

        # ========================================================
        # STEP 1: EXTRACT THE CLEANED WORD GROUP
        # ========================================================
        soup = BeautifulSoup(html_content, 'html.parser')
        doc_title_tag = soup.find('title')
        
        extracted_company = "Unknown Company"
        
        if doc_title_tag and "munka:" in doc_title_tag.text:
            title_pattern = re.search(r'munka:\s*(.+)$', doc_title_tag.text.strip())
            if title_pattern:
                raw_company = title_pattern.group(1).strip()
                cleaned_suffix = re.sub(r'\b(Kft|Zrt|Bt)\b\.?', '', raw_company, flags=re.IGNORECASE).strip()
                core_name_match = re.split(r'[-–—,;|]', cleaned_suffix)
                if core_name_match:
                    extracted_company = core_name_match.strip().lower() # keep lowercase for URL build
                    
        print(f"🎯 Target Core String for Domain Build: '{extracted_company}'")

        if extracted_company == "unknown company" or len(extracted_company) <= 2:
            print("❌ Failed to isolate string. Aborting.")
            return

        # ========================================================
        # STEP 2: BRUTE-FORCE URL DOMAIN PROBING
        # ========================================================
        # Common corporate endings in Europe/global business
        tlds = ['hu', 'biz', 'com', 'eu', 'net', 'co.hu', 'org']
        
        # Build variations based on the full raw clean name and the split name
        # Handles both "computax.hu" and "computaxplus.hu" setups
        full_clean_string = re.sub(r'[^a-zA-Z0-9]', '', extracted_company)
        first_word_string = re.sub(r'[^a-zA-Z0-9]', '', extracted_company.split()[0])
        
        base_names = list(set([first_word_string, full_clean_string]))
        
        real_url = None
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

        print("\n⚡ [PROBING ENGINE] Testing network response for generated domains...")
        
        for name in base_names:
            for tld in tlds:
                target_domain = f"https://www.{name}.{tld}"
                print(f"   ➔ Probing: {target_domain}")
                
                try:
                    # Fast network ping (timeout 3 seconds, head request only to save bandwidth)
                    response = requests.head(target_domain, headers=headers, timeout=3, allow_redirects=True)
                    
                    # If server responds with OK status codes, the site is live and valid!
                    if response.status_code == 200: 
                        real_url = target_domain
                        print(f"   💥 [LIVE STATE DETECTED] Server responded with code: {response.status_code}")
                        break
                except requests.RequestException:
                    # Connection failed or domain doesn't exist, move to next domain variation
                    continue
            if real_url:
                break
                
        if real_url:
            print(f"\n🏆 [SUCCESS] Found actual working website domain!")
            print(f"   ↳ URL resolved to pass to Email Finder: {real_url}")
        else:
            print("\n❌ All generated domain combinations failed network verification.")
            
    except Exception as e:
        print(f"❌ [CRASH] Code failure: {e}")

if __name__ == "__main__":
    run_isolated_pipeline_test(TEST_URL)
