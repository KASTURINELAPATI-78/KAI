import os
import sqlite3

# Define the database path
DB_PATH = os.path.join("database", "chat.db")

# ==========================================
# Create & Migrate Database
# ==========================================
def create_database():
    os.makedirs("database", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Conversations Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT DEFAULT 'New Chat',
        pinned INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 2. Messages Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER,
        role TEXT,
        message TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(conversation_id) REFERENCES conversations(id)
    )
    """)

    # 3. Migration Check: Force add 'pinned' column if missing
    cursor.execute("PRAGMA table_info(conversations)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if "pinned" not in columns:
        try:
            cursor.execute("ALTER TABLE conversations ADD COLUMN pinned INTEGER DEFAULT 0")
            conn.commit()
        except sqlite3.OperationalError:
            pass

    conn.commit()
    conn.close()

# ==========================================
# CRUD Operations (Required by app.py)
# ==========================================

def create_conversation(title="New Chat"):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO conversations (title, pinned) VALUES (?, 0)", (title,))
    conversation_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return conversation_id

def add_message(conversation_id, role, message):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO messages (conversation_id, role, message) 
        VALUES (?, ?, ?)
    """, (conversation_id, role, message))
    conn.commit()
    conn.close()

# Alias for app.py saving mechanism
def save_message(conversation_id, role, message):
    return add_message(conversation_id, role, message)

def get_messages(conversation_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, message, created_at 
        FROM messages 
        WHERE conversation_id = ? 
        ORDER BY created_at ASC
    """, (conversation_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_conversations():
    create_database()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, title, pinned, created_at
            FROM conversations
            WHERE id IN (
                SELECT DISTINCT conversation_id
                FROM messages
            )
            ORDER BY pinned DESC, created_at DESC
        """)
        rows = cursor.fetchall()
    except sqlite3.OperationalError:
        cursor.execute("SELECT id, title, created_at FROM conversations ORDER BY created_at DESC")
        rows = cursor.fetchall()
    finally:
        conn.close()

    result = []
    for row in rows:
        d = dict(row)
        d["pinned"] = bool(d.get("pinned", 0))
        result.append(d)

    return result

def update_title(conversation_id, title):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE conversations 
        SET title = ? 
        WHERE id = ?
    """, (title, conversation_id))
    conn.commit()
    conn.close()

def delete_conversation(conversation_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
    cursor.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
    conn.commit()
    conn.close()