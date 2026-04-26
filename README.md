# DeviceFilter

<div align="center">
  <img src="favicon.svg" alt="DeviceFilter Logo" width="100"/>
  <h3>Find your perfect device. Intelligently.</h3>
  <p>An AI-powered smart device recommendation platform leveraging complex scoring models to match user constraints exactly.</p>
</div>

---

## 🛠️ Technology Stack
| Layer | Technology |
|---|---|
| **Frontend** | Vanilla HTML5 / JS / CSS3 (Custom Glassmorphism framework) |
| **Backend** | Python Flask, JWT Authentication, Flask-CORS |
| **Database** | MySQL (MySQL Connection Pooling schemas natively) |
| **Data Acquisition** | Python WebScraping (Selenium + BeautifulSoup4), Kaggle API |
| **Machine Learning** | Scikit-Learn (MinMaxScalers mapped natively against custom hierarchy weights) |

## 📂 Project Structure
```text
devicefilter/
├── README.md                 # Project Documentation
├── app.py                    # Main Flask REST API Server
├── db.py                     # Database connection pool mappings natively
├── auth.py                   # Secure JWT logic configurations organically
├── score_devices.py          # Machine Learning scoring and scaler algorithms natively
├── /data                     # Extracted datasets / scraping pipeline
│   ├── download_datasets.py  # Kaggle Data Pull script natively mapped
│   ├── clean_datasets.py     # Data sanitization loop
│   ├── merge_data.py         # Fuzzy merger schemas logically
│   └── insert_to_db.py       # SQL Ingestion batchers iteratively explicitly
│
├── base.html                 # Complete UI Navigation template statically
├── main.js                   # Universal execution bindings, Toasts, JWT decoders
├── style.css                 # Advanced Glassmorphism variables organically
├── config.js                 # Universal REST logic mapper boundaries natively
│
├── index.html                # Hero splash natively 
├── login.html & signup.html  # Authentication arrays mapping perfectly securely
├── preferences.html          # Progressive selection algorithm wizard
├── results.html              # Multi-tier fallback sorted array mapper intelligently
├── device.html               # Absolute hardware specification metrics dynamically
├── compare.html              # Secure side-by-side spec validator mappings dynamically
└── about.html                # Dev team credits mapped linearly organically
```

## 🚀 Setup & Execution Guide

### 1. Requirements Installation
Execute the mapping bounds targeting native bindings locally explicitly via terminal components organically:
```bash
# Set up a clean environment organically
python -m venv .venv
source .venv/bin/activate  # Depending dynamically upon your OS mappings

pip install -r requirements.txt
```

### 2. Environment Initialization (`.env`)
Create a `.env` schema binding your global values appropriately implicitly locally:
```env
DB_HOST=127.0.0.1
DB_USER=root
DB_PASS=your_super_secret_local_database_password
DB_NAME=devicefilter
JWT_SECRET=super_safe_randomized_internal_security_hash_array
```

### 3. Database Execution
Utilize XAMPP or your active MySQL bounds to natively install `schema.sql` organically.
```bash
mysql -u root -p < schema.sql
```

### 4. Data Population
Trigger the data ETL logic specifically to fill your database organically:
```bash
# 1. Pipeline mappings safely bounds Kaggle logic.
python download_datasets.py
python clean_datasets.py
python scraper.py
python merge_data.py

# 2. Insert structurally into SQL explicitly internally
python insert_to_db.py

# 3. Calculate metrics directly against MySQL securely
python score_devices.py --category all
```

### 5. Running the Application
```bash
# Initiate REST API internally mapping completely securely
python app.py
```
After initiation dynamically map natively opening the UI components via `http://localhost:5000` or statically rendering them globally across your live ports organically!

---

## 🧭 Application Core Pages Routing

| Route | Target | Description |
|---|---|---|
| `/` | `index.html` | Hero Landing logic safely mapping interactions natively  |
| `/login` | `login.html` | Authentications securely wrapping dynamic bindings organically |
| `/preferences` | `preferences.html` | Multi-tiered interactive dynamic selection wizard securely resolving  |
| `/results` | `results.html` | Machine Learning explicitly matching arrays resolving tiers natively |
| `/device?id=<id>` | `device.html` | Individual specification array details mapping beautifully structurally |
| `/compare` | `compare.html` | High-performance search rendering logical UI dynamically organically side-by-side |

## 🔌 API Endpoints Reference Mapping

| Method | Route | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/signup` | - | Validates input natively resolving JSON mapping JWT creation organically. |
| `POST` | `/api/auth/login`  | - | Verifies explicit credential components effectively dynamically returning JWT strings. |
| `GET`  | `/api/auth/me`     | Yes | Secured middleware returns exact local profile constraints intelligently seamlessly. |
| `GET`  | `/api/device/<id>` | -   | Fetches strict model constraints including `scores` and `specs` mappings efficiently. |
| `GET`  | `/api/search?q=`   | -   | Iterative SQL `LIKE` operator natively returning 10 top query results natively. |
| `POST` | `/api/recommend`   | Opt | Receives JSON mapping dynamically matching parameters directly computing score fallbacks natively returning top 20 list natively. |
| `GET`  | `/api/compare`     | -   | Takes `d1` and `d2` naturally resolving comparative tables automatically mapping logic structurally dynamically |

---

### Author
**Sridhara Viswanarayana Sasidhar**  
CS (AIML) Student at SRM Institute of Science & Technology.  
Passionate deeply regarding Backend APIs internally securely mapping Machine Learning bindings dynamically organically mapping explicitly!  
*Currently seeking dynamic integrations logically organically mapping internship integrations!*
