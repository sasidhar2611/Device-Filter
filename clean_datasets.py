import os
import re
import pandas as pd
import numpy as np
import json
from pathlib import Path

# Configuration
USD_TO_INR = 83.5
RAW_DIR = Path("./data/raw")
OUT_DIR = Path("./data/processed")

BRAND_MAP = {
    'SAMSUNG': 'Samsung', 'APPLE': 'Apple', 'REALME': 'Realme', 'XIAOMI': 'Xiaomi',
    'REDMI': 'Redmi', 'POCO': 'Poco', 'VIVO': 'Vivo', 'OPPO': 'Oppo',
    'MOTOROLA': 'Motorola', 'MOTO': 'Motorola', 'ONEPLUS': 'OnePlus', 'GOOGLE': 'Google',
    'NOTHING': 'Nothing', 'IQOO': 'iQOO', 'NOKIA': 'Nokia', 'ASUS': 'Asus',
    'LENOVO': 'Lenovo', 'DELL': 'Dell', 'HP': 'HP', 'ACER': 'Acer', 'MSI': 'MSI', 'RAZER': 'Razer'
}

def setup_dirs():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---- Parsing Helpers ----
def normalize_brand(b):
    if pd.isna(b): return 'Unknown'
    b_up = str(b).strip().upper()
    for key, val in BRAND_MAP.items():
        if key in b_up: return val
    return str(b).title()

def parse_price(val):
    if pd.isna(val): return np.nan
    val_str = str(val).lower().replace(',', '')
    
    # Extract numbers
    nums = re.findall(r'\d+\.?\d*', val_str)
    if not nums: return np.nan
    price = float(nums[0])
    
    # Convert USD
    if '$' in val_str or 'usd' in val_str:
        price = price * USD_TO_INR
        
    return int(price)

def get_price_range(price):
    if pd.isna(price) or price <= 0: return "Unknown"
    if price <= 20000: return "0-20k"
    if price <= 30000: return "20-30k"
    if price <= 50000: return "30-50k"
    if price <= 80000: return "50-80k"
    return "80k+"

def parse_memory(val):
    if pd.isna(val): return np.nan
    nums = re.findall(r'\d+', str(val))
    return int(nums[0]) if nums else np.nan

def parse_camera(val):
    if pd.isna(val): return np.nan
    val_str = str(val).lower()
    # E.g. "48MP + 12MP + 5MP" -> take 48
    nums = re.findall(r'(\d+)mp', val_str)
    if nums: return int(nums[0])
    
    # Just raw numbers fallback
    raw_nums = re.findall(r'\d+', val_str)
    return int(raw_nums[0]) if raw_nums else np.nan

def parse_battery(val):
    if pd.isna(val): return np.nan
    nums = re.findall(r'(\d+)mah', str(val).lower().replace(' ', ''))
    if nums: return int(nums[0])
    raw_nums = re.findall(r'\d{4}', str(val)) # looking for 4 digits
    return int(raw_nums[0]) if raw_nums else np.nan

def parse_laptop_processor(val):
    v = str(val).lower() if not pd.isna(val) else ""
    brand = "Unknown"
    tier = "Unknown"
    
    if "intel" in v or "core" in v or "celeron" in v or "pentium" in v:
        brand = "Intel"
        if "i9" in v: tier = "i9"
        elif "i7" in v: tier = "i7"
        elif "i5" in v: tier = "i5"
        elif "i3" in v: tier = "i3"
    elif "amd" in v or "ryzen" in v:
        brand = "AMD"
        if "ryzen 9" in v: tier = "Ryzen 9"
        elif "ryzen 7" in v: tier = "Ryzen 7"
        elif "ryzen 5" in v: tier = "Ryzen 5"
        elif "ryzen 3" in v: tier = "Ryzen 3"
    elif "apple" in v or " m1" in v or " m2" in v or " m3" in v:
        brand = "Apple"
        if "m3" in v: tier = "M3"
        elif "m2" in v: tier = "M2"
        elif "m1" in v: tier = "M1"
        
    return brand, tier

def parse_gpu(val):
    v = str(val).lower() if not pd.isna(val) else ""
    brand = "Unknown"
    if "nvidia" in v or "rtx" in v or "gtx" in v or "geforce" in v: brand = "NVIDIA"
    elif "amd" in v or "radeon" in v: brand = "AMD"
    elif "intel" in v or "iris" in v or "arc" in v: brand = "Intel"
    elif "apple" in v: brand = "Apple"
    return brand

# ---- Processing Main ----
def process_mobiles():
    print("Processing Mobiles...")
    mobile_data_paths = list(RAW_DIR.glob("smartphones-*/*.csv")) + list(RAW_DIR.glob("mobile-price-*/*.csv"))
    
    all_mobiles = []
    
    for path in mobile_data_paths:
        try:
            df = pd.read_csv(path)
            
            # Map common column names aggressively since Kaggle datasets vary wildly
            cols = {c.lower().strip(): c for c in df.columns}
            
            # Extract basic Info
            name_col = cols.get('model', cols.get('name', cols.get('device', next(iter(cols.values())))))
            brand_col = cols.get('brand', cols.get('company', None))
            price_col = cols.get('price', cols.get('price_in_inr', None))
            
            ram_col = cols.get('ram', cols.get('ram_gb', None))
            rom_col = cols.get('storage', cols.get('rom', cols.get('internal_storage', None)))
            cam_col = cols.get('primary_camera', cols.get('rear_camera', cols.get('camera', None)))
            front_cam_col = cols.get('front_camera', cols.get('selfie_camera', None))
            batt_col = cols.get('battery', cols.get('battery_capacity', None))
            os_col = cols.get('os', cols.get('operating_system', None))
            design_col = cols.get('design', cols.get('screen_type', None))
            
            # Iterate and normalize rows
            for _, row in df.iterrows():
                try:
                    name = str(row[name_col])
                    # Ensure we don't grab generic index digits
                    if not name or name.isdigit(): continue
                    
                    # Basic Extraction
                    brand = row[brand_col] if brand_col else name.split()[0]
                    brand_norm = normalize_brand(brand)
                    price_val = parse_price(row[price_col] if price_col else np.nan)
                    
                    # Specs
                    screen_design = "flat"  # Default
                    if design_col and not pd.isna(row[design_col]):
                        d_val = str(row[design_col]).lower()
                        if "curved" in d_val: screen_design = "curved"
                        elif "fold" in d_val or "flip" in d_val: screen_design = "folding"
                    
                    mobile = {
                        "category": "mobile",
                        "name": name,
                        "brand": brand_norm,
                        "price": price_val,
                        "price_range": get_price_range(price_val),
                        "ram": parse_memory(row[ram_col]) if ram_col else np.nan,
                        "storage": parse_memory(row[rom_col]) if rom_col else np.nan,
                        "rear_camera_mp": parse_camera(row[cam_col]) if cam_col else np.nan,
                        "front_camera_mp": parse_camera(row[front_cam_col]) if front_cam_col else np.nan,
                        "battery_mah": parse_battery(row[batt_col]) if batt_col else np.nan,
                        "os": str(row[os_col]) if os_col and not pd.isna(row[os_col]) else "Unknown",
                        "screen_design": screen_design
                    }
                    all_mobiles.append(mobile)
                except Exception:
                    continue # Skip malformed rows
                    
        except Exception as e:
            print(f"Error reading {path}: {e}")

    # Build DataFrame
    res_df = pd.DataFrame(all_mobiles)
    
    # Deduplicate based on combined name + brand
    res_df['search_key'] = res_df['name'].str.lower() + res_df['brand'].str.lower()
    res_df = res_df.drop_duplicates(subset=['search_key'], keep='first').drop('search_key', axis=1)
    
    # Fill missing values
    num_cols = res_df.select_dtypes(include=['float64', 'int64']).columns
    for c in num_cols:
        res_df[c] = res_df[c].fillna(res_df[c].median())
        
    str_cols = res_df.select_dtypes(include=['object']).columns
    for c in str_cols:
        res_df[c] = res_df[c].fillna("Unknown")
        
    # Drop rows with no valid price after filling (if any)
    res_df = res_df[res_df['price'] > 0]
    
    # Add fake UUID for linking
    res_df['id'] = [f"mob_{i}" for i in range(len(res_df))]
    
    # Output to JSON
    json_path = OUT_DIR / "clean_mobiles.json"
    res_df.to_json(json_path, orient="records", indent=2)
    print(f"Saved {len(res_df)} cleaned mobiles to {json_path}")
    
def process_laptops():
    print("Processing Laptops...")
    paths = list(RAW_DIR.glob("laptop-price-*/*.csv"))
    
    all_laptops = []
    
    for path in paths:
        try:
            df = pd.read_csv(path)
            cols = {c.lower().strip(): c for c in df.columns}
            
            name_col = cols.get('product', cols.get('name', cols.get('laptop', None)))
            brand_col = cols.get('brand', cols.get('company', None))
            price_col = cols.get('price', cols.get('price_euros', None))
            
            cpu_col = cols.get('cpu', cols.get('processor', None))
            gpu_col = cols.get('gpu', cols.get('vga', None))
            ram_col = cols.get('ram', None)
            storage_col = cols.get('memory', cols.get('storage', None))
            screen_col = cols.get('inches', cols.get('screen_size', None))
            os_col = cols.get('opsys', cols.get('os', None))

            for _, row in df.iterrows():
                try:
                    brand = row[brand_col] if brand_col else "Unknown"
                    name_val = str(row[name_col]) if name_col else "Unknown Laptop"
                    
                    brand_norm = normalize_brand(brand)
                    
                    # Some kaggle datasets quote price in euros. We'll generically handle parsing and convert rate blindly to INR
                    usd_val = parse_price(row[price_col] if price_col else np.nan)
                    # Treat Euro roughly like USD for proxy scale given requirements
                    
                    cpu_raw = str(row[cpu_col]) if cpu_col else ""
                    cpu_brand, cpu_tier = parse_laptop_processor(cpu_raw)
                    
                    gpu_raw = str(row[gpu_col]) if gpu_col else ""
                    gpu_brand = parse_gpu(gpu_raw)
                    
                    screen_val = np.nan
                    if screen_col and not pd.isna(row[screen_col]):
                        nums = re.findall(r'\d+\.?\d*', str(row[screen_col]))
                        if nums: screen_val = float(nums[0])

                    laptop = {
                        "category": "laptop",
                        "name": name_val,
                        "brand": brand_norm,
                        "price": usd_val,
                        "price_range": get_price_range(usd_val),
                        "processor_raw": cpu_raw,
                        "processor_brand": cpu_brand,
                        "processor_tier": cpu_tier,
                        "gpu_raw": gpu_raw,
                        "gpu_brand": gpu_brand,
                        "ram": parse_memory(row[ram_col]) if ram_col else np.nan,
                        "storage": parse_memory(row[storage_col]) if storage_col else np.nan,
                        "screen_inches": screen_val,
                        "os": str(row[os_col]) if os_col and not pd.isna(row[os_col]) else "Unknown",
                    }
                    all_laptops.append(laptop)
                except Exception:
                    pass

        except Exception as e:
            print(f"Error reading {path}: {e}")

    # Build DataFrame
    res_df = pd.DataFrame(all_laptops)
    res_df['search_key'] = res_df['name'].str.lower() + res_df['brand'].str.lower()
    res_df = res_df.drop_duplicates(subset=['search_key'], keep='first').drop('search_key', axis=1)

    # Medians
    num_cols = res_df.select_dtypes(include=['float64', 'int64']).columns
    for c in num_cols: res_df[c] = res_df[c].fillna(res_df[c].median())
    
    # Strings
    str_cols = res_df.select_dtypes(include=['object']).columns
    for c in str_cols: res_df[c] = res_df[c].fillna("Unknown")

    res_df = res_df[res_df['price'] > 0]
    res_df['id'] = [f"lap_{i}" for i in range(len(res_df))]

    json_path = OUT_DIR / "clean_laptops.json"
    res_df.to_json(json_path, orient="records", indent=2)
    print(f"Saved {len(res_df)} cleaned laptops to {json_path}")

if __name__ == "__main__":
    setup_dirs()
    process_mobiles()
    process_laptops()
    print("Data cleaning complete. Output stored in ./data/processed/")
