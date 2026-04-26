import os
import json
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

# Build connection pool natively securely
try:
    db_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="df_pool",
        pool_size=5,
        pool_reset_session=True,
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASS', ''),
        database=os.getenv('DB_NAME', 'devicefilter')
    )
except Exception as e:
    print(f"DEBUG DB: No DB Pool: {e}")
    db_pool = None

def get_huge_dataset():
    # Use ABSOLUTE path for reliability in various CWD scenarios
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, "huge_dataset.json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding='utf-8') as f:
                data = json.load(f)
                return data
        except Exception as e:
            print(f"DEBUG DB: Load Failed: {e}")
            return []
    print(f"DEBUG DB: File path not found: {path}")
    return []

# --- PERSISTENT FALLBACK STORE ---
FALLBACK_USER_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users_fallback.json")

def _load_users():
    if os.path.exists(FALLBACK_USER_FILE):
        try:
            with open(FALLBACK_USER_FILE, "r") as f: return json.load(f)
        except: return []
    return []

def _save_users(users):
    try:
        with open(FALLBACK_USER_FILE, "w") as f: json.dump(users, f)
    except: pass

def get_connection():
    if not db_pool: return None
    try:
        return db_pool.get_connection()
    except Exception:
        return None

def fetch_one(query, params=(), dictionary=True):
    conn = get_connection()
    q_lower = query.lower()
    if not conn:
        dataset = get_huge_dataset()
        users = _load_users()
        
        # Mock USER logic for fallback
        if "from users" in q_lower or "users" in q_lower:
            email = params[0] if params else None
            if "email =" in q_lower:
                for u in users:
                    if u['email'] == email: return u
            if "id =" in q_lower:
                uid = params[0] if params else None
                for u in users:
                    if str(u['id']) == str(uid): return u
            return None

        if "from devices" in q_lower and "id =" in q_lower:
            target_id = str(params[0]) if params else ""
            for d in dataset:
                if str(d.get('id')) == target_id: return d
        return None
    try:
        cursor = conn.cursor(dictionary=dictionary)
        cursor.execute(query, params)
        res = cursor.fetchone()
        cursor.close()
        return res
    finally:
        conn.close()

def fetch_all(query, params=(), dictionary=True):
    conn = get_connection()
    q_lower = query.lower()
    if not conn:
        dataset = get_huge_dataset()
        if "from devices" in q_lower:
            # Check for category filter
            cat_filter = None
            if "category =" in q_lower:
                cat_filter = params[0] if params else None
            
            res = [d for d in dataset if d['category'] == cat_filter] if cat_filter else dataset
            
            if "name like" in q_lower or "brand like" in q_lower:
                q_str = str(params[0]).replace('%', '').lower()
                res = [d for d in res if q_str in d['name'].lower() or q_str in d['brand'].lower()]
            return res
        if "buy_links" in q_lower:
            return [{"retailer_name": "Amazon", "url": "#"}, {"retailer_name": "Flipkart", "url": "#"}]
        return []
    try:
        cursor = conn.cursor(dictionary=dictionary)
        cursor.execute(query, params)
        res = cursor.fetchall()
        cursor.close()
        return res
    finally:
        conn.close()

def execute(query, params=()):
    conn = get_connection()
    if not conn:
        q_lower = query.lower()
        if "insert into users" in q_lower:
            users = _load_users()
            new_id = len(users) + 1
            # Params: (name, email, password_hash, auth_provider)
            user_obj = {
                "id": new_id,
                "name": params[0],
                "email": params[1],
                "password_hash": params[2],
                "auth_provider": params[3] if len(params) > 3 else "local",
                "created_at": "2024-01-01"
            }
            users.append(user_obj)
            _save_users(users)
            return new_id
        return 1
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        return last_id
    finally:
        conn.close()
