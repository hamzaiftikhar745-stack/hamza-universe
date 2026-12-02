from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import sqlite3
import os
import time

app = Flask(__name__, static_folder='.', static_url_path='')
DB_FILE = 'hamza_universe.db'
UPLOAD_FOLDER = '.'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ADMIN_PASS = 'hamza123'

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
    return send_from_directory('.', 'index.html')

@app.route('/admin')
def admin_page():
    return send_from_directory('.', 'admin.html')

# --- PUBLIC APIs ---
@app.route('/api/universe', methods=['GET'])
def get_universe():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    status = c.execute("SELECT text FROM status WHERE id = 1").fetchone()['text']
    photos = [dict(row) for row in c.execute("SELECT * FROM photos ORDER BY id DESC").fetchall()]
    projects = [dict(row) for
