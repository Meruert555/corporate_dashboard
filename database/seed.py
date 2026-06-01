import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'corp.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

def create_tables(conn):
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())

def seed_admin(conn):
    # Тексеру: админ бар ма?
    cur = conn.execute("SELECT id FROM users WHERE role = 'ADMIN'")
    if cur.fetchone() is None:
        hashed_pw = generate_password_hash('admin123')
        conn.execute("""
            INSERT INTO users (full_name, email, password, role)
            VALUES (?, ?, ?, ?)
        """, ('Басты Әкімші', 'admin@corp.kz', hashed_pw, 'ADMIN'))
        print("Admin қолданушысы құрылды (email: admin@corp.kz, password: admin123)")
    else:
        print("Admin бұрыннан бар")

if __name__ == '__main__':
    conn = sqlite3.connect(DB_PATH)
    create_tables(conn)
    seed_admin(conn)
    conn.commit()
    conn.close()
    print("Дерекқор дайын.")