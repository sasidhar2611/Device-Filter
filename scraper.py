import os
import time
import random
import json
import logging
from pathlib import Path
import requests
from bs4 import BeautifulSoup

# Try Selenium imports
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Selenium or webdriver-manager not available. Will use requests only fallback.")

# Setup Logging
logging.basicConfig(
    filename='scrape_errors.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Paths
PROCESS_DIR = Path("./data/processed")
OUTPUT_FILE = PROCESS_DIR / "image_links.json"

# User Agents
UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1"
]

def get_random_headers():
    return {
        "User-Agent": random.choice(UAS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5"
    }

def setup_driver():
    if not SELENIUM_AVAILABLE: return None
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument(f"user-agent={random.choice(UAS)}")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--log-level=3")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.implicitly_wait(5)
    return driver

# ---- Scraping Functions ----

def scrape_gsmarena_image(driver, device_name):
    # This is a mock scraper logic outlining the process natively 
    # Searching GSMArena via DDG or directly is best.
    try:
        search_url = f"https://www.google.com/search?q=site:gsmarena.com+{device_name.replace(' ', '+')}"
        headers = get_random_headers()
        res = requests.get(search_url, headers=headers, timeout=10)
        
        if res.status_code != 200:
            return None, None
            
        soup = BeautifulSoup(res.text, 'html.parser')
        links = soup.find_all('a', href=True)
        
        gsm_url = None
        for l in links:
            if 'gsmarena.com' in l['href'] and '.php' in l['href']:
                gsm_url = l['href']
                break
                
        if not gsm_url: return None, None
        
        # Scrape GSMArena page
        time.sleep(random.uniform(2, 4)) # Delay
        page_res = requests.get(gsm_url, headers=get_random_headers(), timeout=10)
        
        if page_res.status_code == 200:
            p_soup = BeautifulSoup(page_res.text, 'html.parser')
            # Typically GSMArena features image in a specific div
            img_div = p_soup.find('div', {'class': 'specs-photo-main'})
            if img_div:
                img_tag = img_div.find('img')
                if img_tag and img_tag.get('src'):
                    return img_tag['src'], gsm_url
                    
        return None, gsm_url
    except Exception as e:
        logging.error(f"GSMArena scrape failed for {device_name}: {e}")
        return None, None

def scrape_flipkart_buy_link(driver, device_name):
    try:
        url = f"https://www.flipkart.com/search?q={device_name.replace(' ', '+')}"
        if driver:
            driver.get(url)
            soup = BeautifulSoup(driver.page_source, 'html.parser')
        else:
            res = requests.get(url, headers=get_random_headers(), timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            
        # Try finding typical item anchor
        items = soup.find_all('a', href=True)
        for item in items:
            href = item.get('href')
            if '/p/itm' in href or '/p/' in href:
                return "https://www.flipkart.com" + href
                
        return url # fallback to search results
    except Exception as e:
        logging.error(f"Flipkart scrape failed for {device_name}: {e}")
        return None

# ---- Main Engine ----

def run_scraper(limit=50):
    """
    Runs the scraper mapping logic.
    For demonstration capability preventing massive blocks it runs on a limited set inherently.
    """
    print("Starting Supplementary Web Scraper...")
    
    mobiles_path = PROCESS_DIR / "clean_mobiles.json"
    if not mobiles_path.exists():
        print("clean_mobiles.json not found! Run clean_datasets.py first.")
        return
        
    with open(mobiles_path, 'r') as f:
        mobiles = json.load(f)
        
    # We'll just scrape a tiny subset initially to prevent timeouts/bans in this build config
    targets = mobiles[:limit]
    results = {}
    
    driver = setup_driver()
    
    for i, dev in enumerate(targets):
        name = f"{dev['brand']} {dev['name']}"
        print(f"[{i+1}/{limit}] Scraping data for: {name}")
        
        # Scrape Image & GSMArena Link
        img_url, ref_url = scrape_gsmarena_image(driver, name)
        time.sleep(random.uniform(1, 3))
        
        # Scrape Buy Link
        buy_url = scrape_flipkart_buy_link(driver, name)
        time.sleep(random.uniform(1, 3))
        
        results[dev['name']] = {
            "image_url": img_url,
            "gsmarena_url": ref_url,
            "flipkart_url": buy_url
        }
        
    if driver: driver.quit()
    
    # Save Output
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(results, f, indent=2)
        
    print(f"Scraping complete. Results written to {OUTPUT_FILE}")
    print("Any failures automatically logged to scrape_errors.log")

if __name__ == "__main__":
    run_scraper(limit=25) # Cap demo run to 25 items gracefully
