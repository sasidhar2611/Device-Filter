import json
import uuid
import random
from pathlib import Path

try:
    from thefuzz import process, fuzz
    FUZZ_AVAILABLE = True
except ImportError:
    import difflib
    FUZZ_AVAILABLE = False
    print("thefuzz not found, falling back to diffLib")

PROCESS_DIR = Path("./data/processed")
OUTPUT_DIR = Path("./data/ready")

# Generic Placeholder mappings explicitly configured requested
BRAND_PLACEHOLDERS = {
    "Apple": "https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg",
    "Samsung": "https://upload.wikimedia.org/wikipedia/commons/2/24/Samsung_Logo.svg",
    "OnePlus": "https://upload.wikimedia.org/wikipedia/commons/h/h7/OnePlus_logo.svg",
    "Xiaomi": "https://upload.wikimedia.org/wikipedia/commons/2/29/Xiaomi_logo.svg",
    "Realme": "https://upload.wikimedia.org/wikipedia/commons/1/13/Realme_logo.svg",
    "Dell": "https://upload.wikimedia.org/wikipedia/commons/4/48/Dell_Logo.svg",
    "HP": "https://upload.wikimedia.org/wikipedia/commons/a/ad/HP_logo_2012.svg",
    "Lenovo": "https://upload.wikimedia.org/wikipedia/commons/b/b8/Lenovo_logo_2015.svg",
    "Asus": "https://upload.wikimedia.org/wikipedia/commons/2/2e/ASUS_Logo.svg"
}
DEFAULT_PLACEHOLDER = "https://via.placeholder.com/200x200/111827/00D4FF?text=No+Image"

def load_json(filename):
    path = PROCESS_DIR / filename
    if not path.exists(): return None
    with open(path, 'r') as f:
        return json.load(f)

def find_best_match(target_name, choices_dict, cutoff=0.7):
    choices = list(choices_dict.keys())
    
    if FUZZ_AVAILABLE:
        # returns (match, score)
        res = process.extractOne(target_name, choices, scorer=fuzz.token_sort_ratio)
        if res and res[1] >= (cutoff * 100):
            return choices_dict[res[0]]
    else:
        matches = difflib.get_close_matches(target_name, choices, n=1, cutoff=cutoff)
        if matches:
            return choices_dict[matches[0]]
            
    return None

def mock_score_generator():
    # Simple normal distribution mock generator to pad out our DB organically
    return round(random.gauss(80, 10))

def main():
    print("Starting Merge Phase...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    mobiles = load_json("clean_mobiles.json") or []
    laptops = load_json("clean_laptops.json") or []
    scrape_data = load_json("image_links.json") or {}
    
    stats = {"matched_imgs": 0, "fallback_imgs": 0, "buy_links": 0}
    
    # 1. Merge Mobiles
    final_mobiles = []
    for d in mobiles:
        # Fuzzy match dict
        scraped = find_best_match(d['name'], scrape_data, cutoff=0.7)
        
        # Image
        if scraped and scraped.get("image_url"):
            d["image_url"] = scraped["image_url"]
            stats["matched_imgs"] += 1
        else:
            d["image_url"] = BRAND_PLACEHOLDERS.get(d["brand"], DEFAULT_PLACEHOLDER)
            stats["fallback_imgs"] += 1
            
        # Links
        links = []
        if scraped and scraped.get("flipkart_url"):
            links.append({"retailer": "Flipkart", "url": scraped["flipkart_url"]})
            stats["buy_links"] += 1
        if scraped and scraped.get("gsmarena_url"):
            links.append({"retailer": "GSMArena", "url": scraped["gsmarena_url"]})
        d["buy_links"] = links
        
        # Generator for ML Scores (which would normally come logically from ML engine)
        d["scores"] = {
            "camera": min(100, max(0, mock_score_generator() + (10 if d['brand']=='Apple' else 0))),
            "performance": min(100, max(0, mock_score_generator())),
            "battery": min(100, max(0, mock_score_generator())),
            "multimedia": min(100, max(0, mock_score_generator())),
            "ui": min(100, max(0, mock_score_generator()))
        }
        
        final_mobiles.append(d)
        
    # 2. Merge Laptops (Using primarily fallbacks unless laptop scraped logic handled above)
    final_laptops = []
    for d in laptops:
        d["image_url"] = BRAND_PLACEHOLDERS.get(d["brand"], DEFAULT_PLACEHOLDER)
        stats["fallback_imgs"] += 1
        d["buy_links"] = []
        
        d["scores"] = {
            "processor": min(100, max(0, mock_score_generator())),
            "performance": min(100, max(0, mock_score_generator())),
            "gpu": min(100, max(0, mock_score_generator())),
            "ui": min(100, max(0, mock_score_generator())),
            "screen_size": min(100, max(0, mock_score_generator()))
        }
        final_laptops.append(d)

    # Output Complete
    with open(OUTPUT_DIR / "final_mobiles.json", 'w') as f:
        json.dump(final_mobiles, f, indent=2)
        
    with open(OUTPUT_DIR / "final_laptops.json", 'w') as f:
        json.dump(final_laptops, f, indent=2)

    print("\n--- Merge Summary ---")
    print(f"Total Mobiles Ready: {len(final_mobiles)}")
    print(f"Total Laptops Ready: {len(final_laptops)}")
    print(f"Devices utilizing scraped images: {stats['matched_imgs']}")
    print(f"Devices utilizing brand placeholder fallbacks: {stats['fallback_imgs']}")
    print(f"Buy Links dynamically integrated: {stats['buy_links']}")
    print("\nMerge complete. Final datasets ready inside ./data/ready/")

if __name__ == "__main__":
    main()
