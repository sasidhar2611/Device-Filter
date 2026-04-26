import os
import jwt
import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import db
import auth

from authlib.integrations.flask_client import OAuth
import requests

load_dotenv()

app = Flask(__name__, template_folder='.')
CORS(app)

app.config['SECRET_KEY'] = os.getenv('JWT_SECRET', 'df_secret_key_2024_secure')
app.config['GOOGLE_CLIENT_ID'] = os.getenv('GOOGLE_CLIENT_ID')
app.config['GOOGLE_CLIENT_SECRET'] = os.getenv('GOOGLE_CLIENT_SECRET')

# --- OAuth Setup ---
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=app.config['GOOGLE_CLIENT_ID'],
    client_secret=app.config['GOOGLE_CLIENT_SECRET'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

# --- Routes ---
@app.route('/')
def index(): return render_template('index.html')

@app.route('/login')
def login_page(): return render_template('login.html')

@app.route('/signup')
def signup_page(): return render_template('signup.html')

@app.route('/preferences')
def preferences_page(): return render_template('preferences.html')

@app.route('/results')
def results_page(): return render_template('results.html')

@app.route('/device/<int:id>')
def device_page(id): return render_template('device.html')

@app.route('/compare')
def compare_page(): return render_template('compare.html')

@app.route('/about')
def about_page(): return render_template('about.html')

@app.route('/profile')
def profile_page(): return render_template('profile.html')

@app.route('/mock/amazon/<int:id>')
def amazon_mock(id): return render_template('amazon_mock.html', id=id)

@app.route('/mock/flipkart/<int:id>')
def flipkart_mock(id): return render_template('flipkart_mock.html', id=id)

@app.route('/<path:filename>')
def static_files(filename):
    if filename in ['style.css', 'main.js', 'config.js', 'favicon.svg'] or filename.endswith(('.png', '.json', '.jpg')):
        return send_from_directory('.', filename)
    return jsonify({"error": "Not Found"}), 404

def success_res(data, msg="Success"):
    return jsonify({"success": True, "message": msg, "data": data}), 200

def error_res(msg, code=400):
    return jsonify({"success": False, "message": msg}), code

def map_price_range(price):
    try:
        p = float(price)
        if p <= 20000: return "0-20k"
        if p <= 30000: return "20k-30k"
        if p <= 50000: return "30k-50k"
        if p <= 80000: return "50k-80k"
        return "80k+"
    except: return "80k+"

# --- Authentication ---
@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.get_json() or {}
    name, email, password = data.get('name'), data.get('email'), data.get('password')
    if not all([name, email, password]): return error_res("Missing fields.")
    if db.fetch_one("SELECT id FROM users WHERE email = %s", (email,)): return error_res("User email exists.", 409)
    hashed = auth.hash_password(password)
    user_id = db.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)", (name, email, hashed))
    return success_res({"token": auth.generate_token(user_id, email), "user": {"id": user_id, "name": name, "email": email}})

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    user = db.fetch_one("SELECT * FROM users WHERE email = %s", (data.get('email'),))
    if user and auth.check_password(data.get('password'), user['password_hash']):
        return success_res({"token": auth.generate_token(user['id'], user['email']), "user": {"id": user['id'], "name": user['name'], "email": user['email']}})
    return error_res("Invalid credentials.", 401)

@app.route('/api/auth/me', methods=['GET'])
@auth.token_required
def get_me(current_user_id):
    user = db.fetch_one("SELECT id, name, email, auth_provider, created_at FROM users WHERE id = %s", (current_user_id,))
    return success_res({"user": user}) if user else error_res("User not found.", 404)

# --- OAUTH FLOW ---
@app.route('/auth/oauth/<provider>')
def oauth_start(provider):
    if provider.lower() == 'google' and app.config.get('GOOGLE_CLIENT_ID'):
        redirect_uri = request.host_url.rstrip('/') + '/api/auth/oauth/callback/google'
        return google.authorize_redirect(redirect_uri)
    
    # Fallback to mock for others or if no keys
    return render_template('oauth_mock.html', provider=provider.capitalize())

@app.route('/api/auth/oauth/callback/google')
def google_callback():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')
    if not user_info:
        return error_res("Failed to get user info from Google.", 400)
    
    email = user_info['email']
    name = user_info.get('name', email.split('@')[0])
    
    # Check/Create user
    user = db.fetch_one("SELECT * FROM users WHERE email = %s", (email,))
    if not user:
        user_id = db.execute(
            "INSERT INTO users (name, email, password_hash, auth_provider) VALUES (%s, %s, %s, %s)",
            (name, email, "OAUTH_GOOGLE", "google")
        )
    else:
        user_id = user['id']
    
    jwt_token = auth.generate_token(user_id, email)
    return f"""
        <html><body><script>
            localStorage.setItem('df_token', '{jwt_token}');
            window.location.href = '/preferences';
        </script></body></html>
    """

@app.route('/api/auth/oauth/callback', methods=['GET'])
def oauth_callback():
    provider = request.args.get('provider', 'Google')
    # Simulate a user based on provider
    email = f"user_{provider.lower()}@example.com"
    name = f"{provider} User"
    
    # Check if user exists
    user = db.fetch_one("SELECT * FROM users WHERE email = %s", (email,))
    if not user:
        # Create user with provider info
        user_id = db.execute(
            "INSERT INTO users (name, email, password_hash, auth_provider) VALUES (%s, %s, %s, %s)",
            (name, email, "OAUTH_USER", provider.lower())
        )
    else:
        user_id = user['id']
    
    token = auth.generate_token(user_id, email)
    # Redirect to a frontend handler that saves the token
    return f"""
        <html><body><script>
            localStorage.setItem('df_token', '{token}');
            window.location.href = '/preferences';
        </script></body></html>
    """

# --- Devices API ---
@app.route('/api/device/<int:id>', methods=['GET'])
def get_device(id):
    device = db.fetch_one("SELECT * FROM devices WHERE id = %s", (id,))
    if not device: return error_res("Device not found.", 404)
    specs = device.get('specs') or {}
    scores = {k: v for k, v in device.items() if '_score' in k}
    links = db.fetch_all("SELECT retailer_name, url FROM buy_links WHERE device_id = %s", (id,))
    # FLATTEN for frontend
    return success_res({
        "id": device['id'],
        "name": device['name'],
        "brand": device['brand'],
        "category": device['category'],
        "price": float(device['price']),
        "image_url": device['image_url'],
        "specs": specs,
        "scores": scores,
        "buy_links": links
    })

@app.route('/api/search', methods=['GET'])
def search_devices():
    q_str = request.args.get('q', '')
    cat = request.args.get('category')
    query = "SELECT id, name, brand, price, image_url, category FROM devices WHERE (name LIKE %s OR brand LIKE %s)"
    params = [f"%{q_str}%", f"%{q_str}%"]
    if cat:
        query += " AND category = %s"
        params.append(cat)
    return success_res(db.fetch_all(query, tuple(params)))

@app.route('/api/compare', methods=['GET'])
def compare_devices():
    def get_full(id):
        if not id: return None
        d = db.fetch_one("SELECT * FROM devices WHERE id = %s", (id,))
        if not d: return None
        s = {k: v for k, v in d.items() if '_score' in k}
        sp = d.get('specs') or {}
        bl = db.fetch_all("SELECT retailer_name, url FROM buy_links WHERE device_id = %s", (id,))
        return {**d, "scores": s, "specs": sp, "buy_links": bl, "price": float(d['price'])}
    return success_res({"device_1": get_full(request.args.get('d1')), "device_2": get_full(request.args.get('d2'))})

# --- RECOMMENDATION ENGINE ---
@app.route('/api/recommend', methods=['POST'])
def recommend():
    try:
        req = request.get_json() or {}
        cat = req.get('device_type') or req.get('category') or 'mobile'
        budget = req.get('budget', '80k+')
        brands = [b.lower() for b in req.get('brands', [])]
        p1 = req.get('primary_usage', '').replace('_score', '')
        p2 = req.get('secondary_usage', '').replace('_score', '')
        design = req.get('design', '')

        rows = db.fetch_all("SELECT * FROM devices WHERE category = %s", (cat,))
        if not rows: return success_res([])

        results = []
        for r in rows:
            price_cat = map_price_range(r['price'])
            price_match = (price_cat == budget)
            brand_match = not brands or r['brand'].lower() in brands
            design_match = not design or r.get('screen_design') == design

            s1 = float(r.get(f"{p1}_score") or 0.0)
            s2 = float(r.get(f"{p2}_score") or 0.0) if p2 else 0.0
            
            v_keys = ['camera_score', 'performance_score', 'battery_score', 'multimedia_score', 'ui_score', 'processor_score', 'gpu_score', 'screen_size_score']
            v_arr = [float(r[k]) for k in v_keys if r.get(k) is not None]
            base_quality = sum(v_arr)/len(v_arr) if v_arr else 50.0
            
            final_score = base_quality
            if p1: final_score = (s1 * 0.6) + (base_quality * 0.4)
            if p2: final_score = (s1 * 0.5) + (s2 * 0.3) + (base_quality * 0.2)

            if price_match and brand_match and design_match:
                tag = "exact"
                score_boost = 100
            elif price_match or brand_match:
                tag = "close_match"
                score_boost = 50
            else:
                tag = "also_consider"
                score_boost = 0

            results.append({
                "id": r['id'], "name": r['name'], "brand": r['brand'], "price": float(r['price']),
                "image_url": r['image_url'], "weighted_score": round(final_score + score_boost, 1),
                "pref1_score": round(s1, 1), "pref2_score": round(s2, 1),
                "match_type": tag
            })

        results.sort(key=lambda x: x['weighted_score'], reverse=True)
        results = results[:20]
        for i, res in enumerate(results): res["rank"] = i + 1
        return success_res(results)
    except Exception as e:
        print(f"DEBUG ERROR: {e}")
        return error_res(f"Engine failed: {str(e)}", 500)

if __name__ == '__main__':
    print("--- DEVICEFILTER SERVER STARTED ON PORT 5005 WITH HUGE DATASET ---")
    app.run(debug=True, port=int(os.getenv('PORT', 5005)))
