import sqlite3
import os
from datetime import datetime

DB_FOLDER = 'database'
DB_FILE = os.path.join(DB_FOLDER, 'security_logs.db')

def init_db():
    if not os.path.exists(DB_FOLDER):
        os.makedirs(DB_FOLDER)
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create logs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            event_type TEXT,
            description TEXT,
            encryption_level TEXT,
            details TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_event(event_type, description, encryption_level, details=""):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO logs (timestamp, event_type, description, encryption_level, details)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, event_type, description, encryption_level, details))
    conn.commit()
    conn.close()

def get_logs(limit=50):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM logs ORDER BY id DESC LIMIT ?', (limit,))
    logs = cursor.fetchall()
    conn.close()
    return logs
