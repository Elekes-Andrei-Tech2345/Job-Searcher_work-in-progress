import re
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from googlesearch import search

# 1. Define the exact test URL from your screenshot
TEST_URL = "https://www.profession.hu/allas/junior-konyvelo-computax-plus-kft-budapest-3015673"

def run_isolated_pipeline_test(target_url):
    print(f"🚀 [TEST START] Initializing Headless Selenium Engine...")
    
    # Configure casual desktop profile
    chrome_options = Options()
    chrome_options.add_argument("--headless=new") 
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print(f"🔗 Navigating to test page...")
        driver.get(target_url)
        
        print("⏳ Waiting 5 seconds for background page compilation...")
        time.sleep(5) 
        
        html_content = driver.page_source
        driver.quit()
        print("⚡ Page memory captured. Browser process closed cleanly.")

        # ========================================================
        # STEP 1: PARSE AND RE-ISOLATE COMPANY NAME FROM HTML
        # ========================================================
        soup = BeautifulSoup(html_content, 'html.parser')
        
        extracted_company = "Unknown Company"
        
        # New robust check: Try to grab the exact company name from the main header link first
        company_link_tag = soup.find('a', class_='advertiser-link') or soup.find('div', class_='company-name')
        
        if company_link_tag:
            raw_company = company_link_tag.text.strip()
            print(f"🏢 Found Company Element on Page: '{raw_company}'")
        else:
            # Fallback to title tag parsing if the page layout changes
            doc_title_tag = soup.find('title')
            if doc_title_tag and "munka:" in doc_title_tag.text:
                title_pattern = re.search(r'munka:\s*(.+)$', doc_title_tag.text.strip())
                if title_pattern:
                    raw_company = title_pattern.group(1).strip()
            else:
                raw_company = ""

        if raw_company:
            print(f"   ↳ Extracted Raw String: '{raw_company}'")
            
            # Strip out corporate noise tokens safely (Kft, Zrt, Bt)
            cleaned_suffix = re.sub(r'\b(Kft|Zrt|Bt)\b\.?', '', raw_company, flags=re.IGNORECASE).strip()
            
            # Split cleanly on hyphens or punctuation to get the true brand name
            core_name_match = re.split(r'[-–—,;|]', cleaned_suffix)
            if core_name_match:
                extracted_company = core_name_match[0].strip().title()
                    
        print(f"🎯 Final Sanitized Company Name: '{extracted_company}'")


        if extracted_company == "Unknown Company" or len(extracted_company) <= 2:
            print("❌ Failed to isolate an applicable company profile. Aborting search test.")
            return

        # ========================================================
        # STEP 2: SEARCH BRIDGE (STABLE BROWSER SIMULATION)
        # ========================================================
        search_query = f"{extracted_company} hungary"
        print(f"\n🔍 [BRIDGE] Querying live search index for: '{search_query}'")
        
        real_url = None
        
        try:
            # We pass a clean desktop user_agent to stop Google from blocking the request script
            user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            
            # Using advanced arguments to pass the agent safely
            for url in search(search_query, num_results=5, lang="hu", user_agent=user_agent):
                # Instant boundary checks: Skip listings pointing right back to portals
                if any(noise in url.lower() for noise in ["profession.hu", "linkedin.com", "facebook.com", "professionhu"]):
                    continue
                
                real_url = url
                break # Top valid match acquired, exit loop immediately
                
        except Exception as search_err:
            print(f"⚠️ Search engine request blocked or failed: {search_err}")
            
        if real_url:
            print(f"🏆 [SUCCESS] Target domain resolved successfully!")
            print(f"   ↳ Extracted Corporate Website URL: {real_url}")
            print(f"\n✅ Ready for Email Finder! Pass this URL to your crawl pipeline.")
        else:
            print("⚠️ No valid business domains found in top search indices.")

            
    except Exception as e:
        print(f"❌ [CRASH] Pipeline sequence broken: {e}")

if __name__ == "__main__":
    run_isolated_pipeline_test(TEST_URL)
