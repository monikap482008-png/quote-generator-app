from flask import Flask, render_template
import sqlite3
import requests
import os

app = Flask(__name__)
DB = "quotes.db"
API_URL = "https://dummyjson.com/quotes/random"

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute('''CREATE TABLE IF NOT EXISTS history
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
         text TEXT UNIQUE,
         author TEXT,
         fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM history ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    return rows

def save_quote(text, author):
    conn = sqlite3.connect(DB)
    try:
        conn.execute("INSERT INTO history (text, author) VALUES (?, ?)", (text, author))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()

@app.route('/')
def home():
    init_db()
    quote = None
    author = ""
    message = ""
    try:
        res = requests.get(API_URL, timeout=5)
        data = res.json()
        quote = data.get("quote")
        author = data.get("author", "Unknown")
        if quote:
            save_quote(quote, author)
    except Exception:
        message = "API la irundhu quote eduka mudiyala, konjam kazhichu try pannunga."
    history = get_history()
    return render_template('index.html', quote=quote, author=author, history=history, message=message)

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
