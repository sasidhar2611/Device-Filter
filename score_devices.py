import os
import json
import argparse
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import mysql.connector

# =========================================================================
# CONFIGURATION & DICTIONARIES
# =========================================================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # Update local dev settings
    'database': 'devicefilter'
}

# --- MOBILE LOOKUPS ---
MOBILE_BRAND_UI_SCORE = {
    "Apple": 95, "Google": 90, "Samsung": 85, "OnePlus": 82,
    "Nothing": 88, "Motorola": 85, "Oppo": 75, "Vivo": 75,
    "Xiaomi": 70, "Poco": 65, "Realme": 68
}

MOBILE_CPU_SCORE = {
    "Snapdragon 8 Gen 3": 100, "A17 Pro": 98, "Dimensity 9300": 95,
    "Snapdragon 8 Gen 2": 90, "A16 Bionic": 88, "Dimensity 9200": 85,
    "Tensor G3": 82, "Snapdragon 7+ Gen 2": 80, "Snapdragon 8+ Gen 1": 78
}

MOBILE_DISPLAY_TIER = {
    "Dynamic AMOLED 2X": 100, "LTPO AMOLED": 95, "AMOLED": 90,
    "OLED": 85, "IPS LCD": 60, "TFT": 40
}

# --- LAPTOP LOOKUPS ---
LAPTOP_BRAND_UI_SCORE = {
    "Apple": 95, "Lenovo": 85, "Dell": 82, "Asus": 80,
    "HP": 75, "Acer": 70, "MSI": 70, "Razer": 85
}

LAPTOP_CPU_TIER = {
    "M3 Max": 100, "i9-14900H": 98, "Ryzen 9 7945HX": 96,
    "M3 Pro": 92, "i7-13700H": 88, "Ryzen 7 7840HS": 85,
    "M2": 80, "i5-13420H": 75, "Ryzen 5 7640HS": 72
}

LAPTOP_GPU_TIER = {
    "RTX 4090": 100, "RTX 4080": 95, "RX 7900m": 92,
    "RTX 4070": 88, "RTX 4060": 82, "RTX 3060": 75,
    "RTX 4050": 70, "Integrated Intel": 40, "Integrated AMD": 45
}

MOBILE_WEIGHTS = {
    'camera': {'rear': 0.7, 'front': 0.3},
    'performance': {'cpu': 0.6, 'ram': 0.4},
    'battery': {'mah': 1.0},
    'multimedia': {'display': 1.0},
    'ui': {'brand_ui': 1.0}
}

LAPTOP_WEIGHTS = {
    'performance': {'cpu': 0.6, 'ram': 0.4},
    'processor': {'cpu': 1.0},
    'gpu': {'gpu': 1.0},
    'screen_size': {'ideal_offset': 1.0},
    'ui': {'brand_ui': 1.0}
}


def get_db_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Exception as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# =========================================================================
# MIN-MAX SCALER LOGIC
# =========================================================================

def normalize_column(df, source_col, target_col):
    """Safely normalizes an array specifically handling NaN bounds."""
    scaler = MinMaxScaler(feature_range=(0, 100))
    # Fill NaN with 0 for computation mapping specifically
    vals = df[source_col].fillna(0).values.reshape(-1, 1)
    df[target_col] = scaler.fit_transform(vals)
    return df

# =========================================================================
# MOBILES SCORING LOGIC
# =========================================================================

def score_mobiles(df):
    """
    Ingests DataFrame containing mobile specs.
    Outputs DataFrame populated logically with exact metric 0-100 structures.
    """
    print(f"Scoring {len(df)} mobiles...")

    # Parse numerics logic
    def extract_num(val):
        try: return float(''.join(filter(str.isdigit, str(val))))
        except: return 0.0

    # Base extractions locally mapped
    df['n_rear_cam'] = df['rear_camera_mp'].apply(extract_num)
    df['n_front_cam'] = df['front_camera_mp'].apply(extract_num)
    df['n_ram'] = df['ram'].apply(extract_num)
    df['n_batt'] = df['battery_mah'].apply(extract_num)
    
    # Text mapping mappings logically
    df['n_cpu'] = df['processor'].apply(lambda x: MOBILE_CPU_SCORE.get(str(x), 50)) # fallback tier
    df['n_disp'] = df['display_type'].apply(lambda x: MOBILE_DISPLAY_TIER.get(str(x), 50))
    df['n_ui'] = df['brand'].apply(lambda x: MOBILE_BRAND_UI_SCORE.get(str(x), 50))

    # Normalize mapping
    df = normalize_column(df, 'n_rear_cam', 'norm_rear')
    df = normalize_column(df, 'n_front_cam', 'norm_front')
    df = normalize_column(df, 'n_ram', 'norm_ram')
    df = normalize_column(df, 'n_batt', 'norm_batt')
    df = normalize_column(df, 'n_cpu', 'norm_cpu')
    df = normalize_column(df, 'n_disp', 'norm_disp')
    
    # Calculate Explicit Final Metrics securely ensuring max 100.0 caps strictly
    df['camera_score'] = (df['norm_rear'] * MOBILE_WEIGHTS['camera']['rear']) + (df['norm_front'] * MOBILE_WEIGHTS['camera']['front'])
    df['performance_score'] = (df['norm_cpu'] * MOBILE_WEIGHTS['performance']['cpu']) + (df['norm_ram'] * MOBILE_WEIGHTS['performance']['ram'])
    df['battery_score'] = df['norm_batt'] * MOBILE_WEIGHTS['battery']['mah']
    df['multimedia_score'] = df['norm_disp'] * MOBILE_WEIGHTS['multimedia']['display']
    df['ui_score'] = df['n_ui'] # Already mapped natively dynamically on a 0-100 logic index

    # Cap logically ensuring clean data mappings securely via numpy constraints
    score_cols = ['camera_score', 'performance_score', 'battery_score', 'multimedia_score', 'ui_score']
    for c in score_cols: df[c] = np.clip(df[c], 0, 100).round(1)

    return df

# =========================================================================
# LAPTOPS SCORING LOGIC
# =========================================================================

def score_laptops(df):
    """
    Ingests DataFrame containing laptop specs mapping directly natively.
    """
    print(f"Scoring {len(df)} laptops...")

    def extract_num(val): return float(''.join(filter(lambda x: x.isdigit() or x=='.', str(val)))) if pd.notna(val) else 0.0

    df['n_ram'] = df['ram'].apply(extract_num)
    df['n_size'] = df['display_size'].apply(extract_num) # e.g. 15.6

    df['n_cpu'] = df['processor'].apply(lambda x: LAPTOP_CPU_TIER.get(str(x), 50))
    df['n_gpu'] = df['gpu'].apply(lambda x: LAPTOP_GPU_TIER.get(str(x), 50))
    df['n_ui'] = df['brand'].apply(lambda x: LAPTOP_BRAND_UI_SCORE.get(str(x), 50))

    # Normalize components
    df = normalize_column(df, 'n_ram', 'norm_ram')
    df = normalize_column(df, 'n_cpu', 'norm_cpu')
    df = normalize_column(df, 'n_gpu', 'norm_gpu')

    # Specialty score mapping natively for laptops: Screen size.
    # We create a metric whereby 15.6 is mapped peak optimal dynamically offset mapped.
    # A difference of 0 offset maps directly to 100, differences drop penalty cleanly.
    def score_size(sz):
        target = 15.6
        off = abs(sz - target)
        return max(0, 100 - (off * 10)) # penalty multiplier

    df['screen_size_score'] = df['n_size'].apply(score_size)

    # Weights aggregation matrix
    df['performance_score'] = (df['norm_cpu'] * LAPTOP_WEIGHTS['performance']['cpu']) + (df['norm_ram'] * LAPTOP_WEIGHTS['performance']['ram'])
    df['processor_score'] = df['norm_cpu'] * LAPTOP_WEIGHTS['processor']['cpu']
    df['gpu_score'] = df['norm_gpu'] * LAPTOP_WEIGHTS['gpu']['gpu']
    df['ui_score'] = df['n_ui']

    score_cols = ['performance_score', 'processor_score', 'gpu_score', 'ui_score', 'screen_size_score']
    for c in score_cols: df[c] = np.clip(df[c], 0, 100).round(1)

    return df

# =========================================================================
# DATABASE INTEGRATION
# =========================================================================

def update_scores_in_db(scores_df, category):
    """
    Accepts dataframe of generated explicit scores safely bound into explicit schemas.
    Executes an UPSERT structure explicitly rewriting scores matching devices natively.
    """
    conn = get_db_connection()
    if not conn: return
    cursor = conn.cursor()

    print(f"Executing database score mappings for {len(scores_df)} elements...")

    if category == 'mobile':
        q = """
            INSERT INTO device_scores 
            (device_id, category, camera_score, performance_score, battery_score, multimedia_score, ui_score)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
            camera_score=VALUES(camera_score), performance_score=VALUES(performance_score),
            battery_score=VALUES(battery_score), multimedia_score=VALUES(multimedia_score), ui_score=VALUES(ui_score)
        """
        data = [
            (int(r['device_id']), 'mobile', r['camera_score'], r['performance_score'], 
             r['battery_score'], r['multimedia_score'], r['ui_score'])
            for _, r in scores_df.iterrows()
        ]
    else:
        q = """
            INSERT INTO device_scores 
            (device_id, category, performance_score, processor_score, gpu_score, screen_size_score, ui_score)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
            performance_score=VALUES(performance_score), processor_score=VALUES(processor_score),
            gpu_score=VALUES(gpu_score), screen_size_score=VALUES(screen_size_score), ui_score=VALUES(ui_score)
        """
        data = [
            (int(r['device_id']), 'laptop', r['performance_score'], r['processor_score'], 
             r['gpu_score'], r['screen_size_score'], r['ui_score'])
            for _, r in scores_df.iterrows()
        ]

    # Execute efficiently via executemany iteration loops mapping constraints
    chunk_size = 500
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i+chunk_size]
        cursor.executemany(q, chunk)
        conn.commit()

    cursor.close()
    conn.close()
    print("Database UPDATE explicitly complete natively.")

# =========================================================================
# MAIN EXECUTION ROUTER
# =========================================================================

def fetch_data(category):
    conn = get_db_connection()
    if not conn: return pd.DataFrame()
    
    if category == 'mobile':
        q = "SELECT d.id as device_id, d.brand, ms.* FROM devices d JOIN mobile_specs ms ON d.id = ms.device_id WHERE d.category = 'mobile'"
    else:
        q = "SELECT d.id as device_id, d.brand, ls.* FROM devices d JOIN laptop_specs ls ON d.id = ls.device_id WHERE d.category = 'laptop'"
        
    df = pd.read_sql(q, conn)
    conn.close()
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DeviceFilter ML Scorer Schema Engine")
    parser.add_argument("--category", type=str, choices=['mobile', 'laptop', 'all'], default='all', help="Category to execute explicit scoring mappings securely.")
    args = parser.parse_args()

    targets = ['mobile', 'laptop'] if args.category == 'all' else [args.category]

    for cat in targets:
        print(f"\n--- Initiating Model Configuration Pipeline: {cat.upper()} ---")
        df_raw = fetch_data(cat)
        
        if df_raw.empty:
            print("No structurally bound data fetched heavily from internal tables. Trigger fallback JSON logic explicitly if mapping physically needed.")
            continue
            
        if cat == 'mobile': res_df = score_mobiles(df_raw)
        else: res_df = score_laptops(df_raw)

        # Map to explicit JSON backups purely for architecture verification safety mechanically
        os.makedirs("./data/scores", exist_ok=True)
        res_df.to_json(f"./data/scores/device_scores_{cat}.json", orient='records', indent=2)

        # Trigger DB
        update_scores_in_db(res_df, cat)
