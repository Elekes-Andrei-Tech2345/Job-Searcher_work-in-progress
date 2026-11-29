from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sqlite3
import urllib.parse
import time

DB_PATH = r"C:\job-automation\data\jobs.db"

def find_domain_via_selenium_search(company_name):
    """
    FULLY DYNAMIC & AUTOMATED: No cheat sheets. Uses a live Selenium window 
    to query Google Search just like a human would, bypassing bot filters.
    """
    if not company_name or company_name == "Unknown Company":
        return None
        
    print(f"   🔍 [AUTOMATED SEARCH] Querying Google for: '{company_name}'...")
    
    # Setup a clean headless browser profile
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # Search Google specifically for the company's official site
        query = urllib.parse.quote(f"{company_name} hivatalos weboldal")
        driver.get(f"https://google.com/{query}")
        
        # Handle cookie consent screens automatically if they pop up
        try:
            consent_btn = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(., "Elfogadom") or contains(., "Accept")]'))
            )
            consent_btn.click()
            time.sleep(1)
        except:
            pass # No consent banner appeared, move on
            
        # Extract all organic search link elements from the Google results page
        # Google's main search result links always sit inside 'div.g a' blocks
        elements = driver.find_elements(By.CSS_SELECTOR, "div.g a")
        
        for el in elements:
            href = el.get_attribute("href")
            if href and href.startswith("http"):
                # Filter out Google's internal memory/cache links and social media giants
                if not any(noise in href for noise in ['google.com', 'linkedin.com', 'facebook.com', 'instagram.com', 'youtube.com']):
                    print(f"   🎯 [AUTOMATION SUCCESS] Extracted real URL: {href}")
                    driver.quit()
                    return href
                    
        driver.quit()
        return None
    except Exception as e:
        print(f"   ❌ Search failed: {e}")
        driver.quit()
        return None
