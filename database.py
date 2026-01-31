import sqlite3

def get_connection():
    conn = sqlite3.connect("car_rental.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Users: id, username, password, role
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )""")
    
    # Cars: id, make, model, price, available (1=yes, 0=no)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cars (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        make TEXT,
        model TEXT,
        price REAL,
        available INTEGER DEFAULT 1
    )""")
    
    # Bookings: id, user_id, car_id, total_price, status (pending/approved)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        car_id INTEGER,
        total_price REAL,
        rent_days INTEGER,
        status TEXT DEFAULT 'pending'
    )""")
    
    conn.commit()
    conn.close()

def insert_initial_data():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if we already have users, if not, add some
    cursor.execute("SELECT * FROM users")
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
        cursor.execute("INSERT INTO users (username, password, role) VALUES ('user', 'user123', 'customer')")
    
    # Check if we already have cars, if not, add some
    cursor.execute("SELECT * FROM cars")
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO cars (make, model, price, available) VALUES ('Toyota', 'Camry', 50.0, 1)")
        cursor.execute("INSERT INTO cars (make, model, price, available) VALUES ('Honda', 'Civic', 45.0, 1)")
        cursor.execute("INSERT INTO cars (make, model, price, available) VALUES ('Tesla', 'Model 3', 100.0, 1)")
    
    conn.commit()
    conn.close()

# Always make sure tables exist when this file is imported
create_tables()
insert_initial_data()