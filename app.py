from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import sqlite3
import os
import time

app = Flask(__name__, static_folder='public', static_url_path='')
DB_FILE = 'hamza_universe.db'
UPLOAD_FOLDER = os.path.join('public', 'images')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ADMIN_PASS = 'hamza123'  # Apna secret admin password

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # 1. Live Status
    c.execute('CREATE TABLE IF NOT EXISTS status (id INTEGER PRIMARY KEY, text TEXT NOT NULL)')
    c.execute("INSERT OR IGNORE INTO status (id, text) VALUES (1, 'Lahore, PK • Building Next-Gen Full-Stack Web 🚀')")
    
    # 2. Dynamic Photo Gallery
    c.execute('''CREATE TABLE IF NOT EXISTS photos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    caption TEXT NOT NULL,
                    likes INTEGER DEFAULT 0
                )''')
    c.execute("SELECT COUNT(*) FROM photos")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO photos (filename, caption, likes) VALUES (?, ?, ?)", [
            ('pic1.jpg', 'Lahore Vibes ✨', 12),
            ('pic2.jpg', 'Late Night Code 💻', 19),
            ('pic3.jpg', 'Creative Mode 🎨', 15)
        ])

    # 3. Dynamic Projects & Canva Designs
    c.execute('''CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tag TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    link TEXT DEFAULT '#'
                )''')
    c.execute("SELECT COUNT(*) FROM projects")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO projects (tag, title, description, link) VALUES (?, ?, ?, ?)", [
            ('Full-Stack App', 'Hamza Clinic System', 'Complete clinic management web application built with Node.js, Express, and local database deployment.', 'https://github.com/hamzaiftikhar745-stack'),
            ('Python & Web', 'HamzaOS Digital Universe', 'Full-stack Python Flask + SQLite portfolio featuring dual-mode UI, NGL Q&A, and live admin panel.', '#'),
            ('Canva & Branding', 'Visual Brand Identities', 'Logos, promotional posters, and social media campaigns designed for salons and startups.', '#')
        ])

    # 4. Bucket List & Life Goals
    c.execute('''CREATE TABLE IF NOT EXISTS goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER DEFAULT 0
                )''')
    c.execute("SELECT COUNT(*) FROM goals")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO goals (title, completed) VALUES (?, ?)", [
            ('Complete BS Information Technology (BS IT)', 1),
            ('Complete Python & Web Internship (CodeAlpha)', 1),
            ('Build a Next-Gen Full-Stack Personal Universe', 1),
            ('Land a Remote US/UK Full-Stack / IT Role', 0),
            ('Launch 5 Live SaaS / Full-Stack Products', 0)
        ])

    # 5. Anonymous NGL Q&A
    c.execute('''CREATE TABLE IF NOT EXISTS ngl (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    answer TEXT DEFAULT ''
                )''')
    c.execute("SELECT COUNT(*) FROM ngl")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO ngl (question, answer) VALUES (?, ?)", 
                  ('Bhai itni zabardast website kis stack mein banayi hai?', 'Shukriya! Yeh Python Flask, SQLite, aur Vanilla JS se bani hai—zero templates! 🔥'))

    # 6. Guestbook
    c.execute('''CREATE TABLE IF NOT EXISTS guestbook (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    message TEXT NOT NULL
                )''')
    # 7. Private Hire/Contact Inbox
    c.execute('''CREATE TABLE IF NOT EXISTS inbox (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender TEXT NOT NULL,
                    email TEXT NOT NULL,
                    message TEXT NOT NULL
                )''')

    conn.commit()
    conn.close()

init_db()

# --- PAGES ---
@app.route('/')
def home():
    return send_from_directory('public', 'index.html')

@app.route('/admin')
def admin_page():
    return send_from_directory('public', 'admin.html')

# --- PUBLIC APIs ---
@app.route('/api/universe', methods=['GET'])
def get_universe():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    status = c.execute("SELECT text FROM status WHERE id = 1").fetchone()['text']
    photos = [dict(row) for row in c.execute("SELECT * FROM photos ORDER BY id DESC").fetchall()]
    projects = [dict(row) for row in c.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()]
    goals = [dict(row) for row in c.execute("SELECT * FROM goals ORDER BY id ASC").fetchall()]
    ngl_public = [dict(row) for row in c.execute("SELECT * FROM ngl WHERE answer != '' ORDER BY id DESC").fetchall()]
    ngl_all = [dict(row) for row in c.execute("SELECT * FROM ngl ORDER BY id DESC").fetchall()]
    messages = [dict(row) for row in c.execute("SELECT * FROM guestbook ORDER BY id DESC").fetchall()]
    
    conn.close()
    return jsonify({
        "status": status,
        "photos": photos,
        "projects": projects,
        "goals": goals,
        "ngl_public": ngl_public,
        "ngl_all": ngl_all,
        "messages": messages
    })

@app.route('/api/like/<int:photo_id>', methods=['POST'])
def like_photo(photo_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE photos SET likes = likes + 1 WHERE id = ?", (photo_id,))
    c.execute("SELECT likes FROM photos WHERE id = ?", (photo_id,))
    new_count = c.fetchone()[0]
    conn.commit()
    conn.close()
    return jsonify({"likes": new_count})

@app.route('/api/guestbook', methods=['POST'])
def add_guestbook():
    data = request.json
    name, msg = data.get('name', '').strip(), data.get('message', '').strip()
    if not name or not msg:
        return jsonify({"error": "Required"}), 400
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT INTO guestbook (name, message) VALUES (?, ?)", (name, msg))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/ngl', methods=['POST'])
def ask_ngl():
    q = request.json.get('question', '').strip()
    if not q:
        return jsonify({"error": "Required"}), 400
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT INTO ngl (question, answer) VALUES (?, '')", (q,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# --- ADMIN APIs ---
def check_auth(pw):
    return pw == ADMIN_PASS

@app.route('/api/admin/status', methods=['POST'])
def update_status():
    data = request.json
    if not check_auth(data.get('password')): return jsonify({"error": "Unauthorized"}), 403
    conn = sqlite3.connect(DB_FILE)
    conn.execute("UPDATE status SET text = ? WHERE id = 1", (data.get('status'),))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/upload-photo', methods=['POST'])
def upload_photo():
    if not check_auth(request.form.get('password')): return jsonify({"error": "Unauthorized"}), 403
    file = request.files.get('photo')
    caption = request.form.get('caption', 'New Memory ✨')
    is_profile = request.form.get('is_profile') == 'true'
    
    if not file: return jsonify({"error": "No file"}), 400
    
    if is_profile:
        filename = 'hamza.jpg'
    else:
        ext = os.path.splitext(secure_filename(file.filename))[1] or '.jpg'
        filename = f"memory_{int(time.time())}{ext}"
        
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    
    if not is_profile:
        conn = sqlite3.connect(DB_FILE)
        conn.execute("INSERT INTO photos (filename, caption, likes) VALUES (?, ?, 0)", (filename, caption))
        conn.commit()
        conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/project', methods=['POST'])
def add_project():
    data = request.json
    if not check_auth(data.get('password')): return jsonify({"error": "Unauthorized"}), 403
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT INTO projects (tag, title, description, link) VALUES (?, ?, ?, ?)",
                 (data['tag'], data['title'], data['description'], data.get('link', '#')))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/goal', methods=['POST'])
def manage_goal():
    data = request.json
    if not check_auth(data.get('password')): return jsonify({"error": "Unauthorized"}), 403
    conn = sqlite3.connect(DB_FILE)
    if data.get('action') == 'toggle':
        conn.execute("UPDATE goals SET completed = 1 - completed WHERE id = ?", (data['id'],))
    elif data.get('action') == 'add':
        conn.execute("INSERT INTO goals (title, completed) VALUES (?, 0)", (data['title'],))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/ngl-reply', methods=['POST'])
def reply_ngl():
    data = request.json
    if not check_auth(data.get('password')): return jsonify({"error": "Unauthorized"}), 403
    conn = sqlite3.connect(DB_FILE)
    conn.execute("UPDATE ngl SET answer = ? WHERE id = ?", (data['answer'], data['id']))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/delete', methods=['POST'])
def delete_item():
    data = request.json
    if not check_auth(data.get('password')): return jsonify({"error": "Unauthorized"}), 403
    table = data.get('table')
    if table not in ['photos', 'projects', 'guestbook', 'ngl', 'goals']:
        return jsonify({"error": "Invalid table"}), 400
    conn = sqlite3.connect(DB_FILE)
    conn.execute(f"DELETE FROM {table} WHERE id = ?", (data['id'],))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

if __name__ == '__main__':
    print("🚀 Hamza's Full-Stack Universe: http://localhost:3000")
    print("🔐 Admin Dashboard: http://localhost:3000/admin")
    app.run(port=3000, debug=True)