import os
import sys
import subprocess
import zipfile
from pathlib import Path
import pandas as pd

# Paths
KAGGLE_DIR = Path.home() / ".kaggle"
KAGGLE_JSON = KAGGLE_DIR / "kaggle.json"
DATA_DIR = Path("./data")
RAW_DIR = DATA_DIR / "raw"

# Datasets
DATASETS = [
    {"name": "informrohit1/smartphones-dataset", "type": "mobile"},
    {"name": "iabhishekofficial/mobile-price-classification", "type": "mobile_price"},
    {"name": "arnabchaki/laptop-price-prediction-2023", "type": "laptop"}
]

def check_kaggle_credentials():
    print("Checking Kaggle credentials...")
    if not KAGGLE_JSON.exists():
        print("+" + "-"*78 + "+")
        print("| KAGGLE CREDENTIALS NOT FOUND!                                                |")
        print("| 1. Go to https://www.kaggle.com/account                                      |")
        print("| 2. Scroll down to 'API' and click 'Create New API Token'                     |")
        print("| 3. This will download a 'kaggle.json' file.                                   |")
        print(f"| 4. Place 'kaggle.json' in: {str(KAGGLE_DIR).ljust(41)} |")
        print("+" + "-"*78 + "+")
        sys.exit(1)
    
    # Ensure secure permissions for kaggle.json
    try:
        os.chmod(KAGGLE_JSON, 0o600)
    except Exception:
        pass # May fail on Windows, safe to ignore
    
    print("Kaggle credentials found.")

def download_and_extract():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    
    for ds in DATASETS:
        dataset_name = ds['name']
        folder_name = dataset_name.split('/')[-1]
        out_path = RAW_DIR / folder_name
        
        print(f"\n--- Processing: {dataset_name} ---")
        
        if not out_path.exists():
            print(f"Downloading {dataset_name}...")
            # Run Kaggle API via subprocess
            result = subprocess.run([
                sys.executable, "-m", "kaggle", "datasets", "download", "-d", dataset_name, "-p", str(out_path)
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Error downloading {dataset_name}: {result.stderr}")
                continue
            
            print("Download complete. Extracting files...")
            # Find and extract zip file
            for f in out_path.iterdir():
                if f.suffix == '.zip':
                    with zipfile.ZipFile(f, 'r') as zip_ref:
                        zip_ref.extractall(out_path)
                    print(f"Extracted {f.name}")
                    # Delete zip to save space
                    f.unlink()
        else:
            print(f"Dataset already exists in {out_path}. Skipping download.")

def load_and_inspect():
    print("\n--- Summary of Downloaded Datasets ---")
    
    for folder in RAW_DIR.iterdir():
        if folder.is_dir():
            print(f"\n📁 Dataset: {folder.name}")
            for file in folder.glob("*.csv"):
                print(f"  📄 File: {file.name}")
                try:
                    df = pd.read_csv(file)
                    print(f"     Rows: {len(df)} | Columns: {len(df.columns)}")
                    print(f"     Columns: {', '.join(df.columns.tolist()[:10])}...")
                    print("     Sample (first 5 rows):")
                    print(df.head(5).to_string(max_cols=5))
                except Exception as e:
                    print(f"     Could not read CSV: {e}")

if __name__ == "__main__":
    check_kaggle_credentials()
    download_and_extract()
    load_and_inspect()
    print("\nData acquisition complete. Proceed to clean_datasets.py")
