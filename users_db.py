import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'portfolio.db'

def init_users_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,  
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ticker_symbol TEXT NOT NULL,
            shares REAL NOT NULL,
            purchase_price REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) 
        )
    """)
    #This user_id column is a foreign key. It creates a relationship between the portfolio table and the users table.

    conn.commit()
    conn.close()

def add_user(username, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    hash_password = generate_password_hash(password)

    try:
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hash_password))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return False

    conn.close()
    return True

def get_user(username):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user_record = cursor.fetchone()
    conn.close()
    return user_record

def add_stock_to_portfolio(user_id, ticker, shares, price):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO portfolio (user_id, ticker_symbol, shares, purchase_price) VALUES (?, ?, ?, ?)',
        (user_id, ticker, shares, price)
    )
    conn.commit()
    conn.close()

def get_user_portfolio(user_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT ticker_symbol, shares, purchase_price FROM portfolio WHERE user_id = ?', (user_id,))
    portfolio = cursor.fetchall()
    conn.close()
    return portfolio


if __name__ == '__main__':
    init_users_db()

