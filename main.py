import os
import database
import logic

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def migrate_database():
    """Fixes existing database issues like missing columns or NULL values."""
    conn = database.get_connection()
    cursor = conn.cursor()
    
    # 1. Add status column to bookings if it doesn't exist
    try:
        cursor.execute("ALTER TABLE bookings ADD COLUMN status TEXT DEFAULT 'pending'")
        conn.commit()
    except:
        # Column already exists
        pass

    # 2. Add rent_days column to bookings if it doesn't exist
    try:
        cursor.execute("ALTER TABLE bookings ADD COLUMN rent_days INTEGER DEFAULT 0")
        conn.commit()
    except:
        # Column already exists
        pass

    # 3. Fix NULL available values in cars table
    cursor.execute("UPDATE cars SET available = 1 WHERE available IS NULL")
    conn.commit()
    conn.close()

def main():
    # Run migration before starting the app to fix errors
    migrate_database()
    
    conn = database.get_connection()
    while True:
        clear()
        print("=== CAR RENTAL SYSTEM ===")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Select: ")

        if choice == "1":
            user = login(conn)
            if user:
                if user['role'] == 'admin':
                    admin_menu(conn)
                else:
                    customer_menu(conn, user['id'])
        elif choice == "2":
            register(conn)
        elif choice == "3":
            break
    conn.close()

def register(conn):
    clear()
    print("--- USER REGISTRATION ---")
    u = input("Choose Username: ")
    p = input("Choose Password: ")
    print("Select Role: 1. Customer  2. Admin")
    r_choice = input("Choice: ")
    
    role = "customer"
    if r_choice == "2":
        role = "admin"

    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (u, p, role))
        conn.commit()
        print(f"Registration Successful as {role.capitalize()}!")
    except:
        print("Username already exists!")
    input("Press Enter...")

def login(conn):
    print("\n--- LOGIN ---")
    u = input("Username: ")
    p = input("Password: ")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (u, p))
    user = cursor.fetchone()
    if not user:
        input("Invalid login. Enter...")
    return user

def customer_menu(conn, user_id):
    while True:
        clear()
        print("--- CUSTOMER MENU ---")
        print("1. View Available Cars")
        print("2. Rent a Car (Submit Request)")
        print("3. My Booking Status")
        print("4. Logout")
        c = input("Choice: ")

        if c == "1":
            show_cars(conn)
            input("\nEnter...")
        elif c == "2":
            show_cars(conn)
            cid = input("\nEnter Car ID: ")
            days = int(input("How many days? "))
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cars WHERE id=? AND available=1", (cid,))
            car = cursor.fetchone()
            if car:
                total = logic.calculate_bill(car['price'], days)
                # Updated to pass 'days' to the logic layer
                logic.request_booking(conn, user_id, cid, total, days)
                print(f"Request Sent! Wait for admin to approve. Total: ${total} for {days} days.")
            input("Enter...")
        elif c == "3":
            cursor = conn.cursor()
            # Updated query to include rent_days
            cursor.execute("SELECT b.id, c.make, b.total_price, b.status, b.rent_days FROM bookings b JOIN cars c ON b.car_id = c.id WHERE b.user_id=?", (user_id,))
            for b in cursor.fetchall():
                print(f"ID: {b['id']} | Car: {b['make']} | Days: {b['rent_days']} | Cost: ${b['total_price']} | Status: {b['status']}")
            input("\nEnter...")
        elif c == "4": break

def admin_menu(conn):
    while True:
        clear()
        print("--- ADMIN MENU ---")
        print("1. Add New Car")
        print("2. Approve Pending Bookings")
        print("3. View All Bookings")
        print("4. Logout")
        c = input("Choice: ")

        if c == "1":
            make = input("Make: ")
            model = input("Model: ")
            price = float(input("Price/Day: "))
            cursor = conn.cursor()
            # Explicitly set available to 1 to avoid NULLs on new cars
            cursor.execute("INSERT INTO cars (make, model, price, available) VALUES (?, ?, ?, 1)", (make, model, price))
            conn.commit()
            print("Car Added!")
            input("Enter...")
        elif c == "2":
            cursor = conn.cursor()
            # Updated query to show rent_days to the admin
            cursor.execute("SELECT b.id, u.username, c.make, b.rent_days FROM bookings b JOIN users u ON b.user_id=u.id JOIN cars c ON b.car_id=c.id WHERE b.status='pending'")
            pendings = cursor.fetchall()
            for p in pendings:
                print(f"ID: {p['id']} | User: {p['username']} | Car: {p['make']} | Days: {p['rent_days']}")
            if pendings:
                bid = input("\nEnter Booking ID to approve: ")
                if logic.approve_booking(conn, bid):
                    print("Approved!")
            else: print("No pending requests.")
            input("Enter...")
        elif c == "3":
            cursor = conn.cursor()
            # Updated to show rent_days in the full history
            cursor.execute("SELECT * FROM bookings")
            for b in cursor.fetchall():
                print(f"ID: {b['id']} | Status: {b['status']} | Days: {b['rent_days']} | Total: ${b['total_price']}")
            input("Enter...")
        elif c == "4": break

def show_cars(conn):
    cursor = conn.cursor()
    # Updated to ensure only cars with available=1 (not NULL) are shown
    cursor.execute("SELECT * FROM cars WHERE available = 1")
    for car in cursor.fetchall():
        print(f"ID: {car['id']} | {car['make']} {car['model']} | ${car['price']}")

if __name__ == "__main__":
    main()