import sqlite3
import json
from flask import Flask, jsonify, request, send_from_directory
import os

app = Flask(__name__, static_folder='.')
DB_FILE = "expenses.db"

# --- DEFAULT DATA ---
default_categories = [
    {'id': 1, 'name': 'Food & Dining', 'limit': 300, 'color': '#f59e0b'},
    {'id': 2, 'name': 'Transportation', 'limit': 150, 'color': '#3b82f6'},
    {'id': 3, 'name': 'Housing & Utilities', 'limit': 800, 'color': '#10b981'},
    {'id': 4, 'name': 'Entertainment', 'limit': 100, 'color': '#8b5cf6'},
    {'id': 5, 'name': 'Shopping', 'limit': 200, 'color': '#ec4899'},
    {'id': 6, 'name': 'Others', 'limit': 100, 'color': '#64748b'}
]

default_state = {
    "totalBudget": 0,
    "categories": default_categories,
    "transactions": []
}

# --- DATABASE FUNCTIONS ---
def init_db():
    """Initialize the database with default data if empty."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Create table
    c.execute('''CREATE TABLE IF NOT EXISTS app_state (id INTEGER PRIMARY KEY, data TEXT)''')
    
    # Check if data exists
    c.execute('SELECT data FROM app_state WHERE id = 1')
    row = c.fetchone()
    
    if not row:
        # Insert default state
        c.execute('INSERT INTO app_state (id, data) VALUES (?, ?)', (1, json.dumps(default_state)))
        conn.commit()
        print("Database initialized with default values.")
    
    conn.close()

def get_state():
    """Fetch state from DB."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT data FROM app_state WHERE id = 1')
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row else default_state

def update_state(new_state):
    """Update state in DB."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('UPDATE app_state SET data = ? WHERE id = 1', (json.dumps(new_state),))
    conn.commit()
    conn.close()

# --- ROUTES ---

@app.route('/')
def index():
    """Serve the HTML file."""
    return send_from_directory('.', 'index.html')

@app.route('/api/data', methods=['GET'])
def get_data():
    """API to get all expense data."""
    return jsonify(get_state())

@app.route('/api/data', methods=['POST'])
def save_data():
    """API to save all expense data."""
    try:
        new_data = request.json
        update_state(new_data)
        return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/reset', methods=['POST'])
def reset_data():
    """API to reset data to defaults."""
    update_state(default_state)
    return jsonify({"status": "success"}), 200

if __name__ == '__main__':
    init_db()
    print("Server running at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
