def calculate_bill(price_per_day, number_of_days):
    return price_per_day * number_of_days

def request_booking(conn, user_id, car_id, total_price, rent_days):
    """Creates a booking with 'pending' status and records rental days."""
    cursor = conn.cursor()
    cursor.execute("INSERT INTO bookings (user_id, car_id, total_price, rent_days, status) VALUES (?, ?, ?, ?, 'pending')", 
                   (user_id, car_id, total_price, rent_days))
    conn.commit() # saves the changes permanently to the database

def approve_booking(conn, booking_id):
    """Admin approves the booking and makes the car unavailable."""
    cursor = conn.cursor()
    
    # Get the car_id for this booking first
    cursor.execute("SELECT car_id FROM bookings WHERE id = ?", (booking_id,))
    res = cursor.fetchone()
    if res:
        car_id = res['car_id']
        # 1. Set status to approved
        cursor.execute("UPDATE bookings SET status = 'approved' WHERE id = ?", (booking_id,))
        # 2. Make car unavailable
        cursor.execute("UPDATE cars SET available = 0 WHERE id = ?", (car_id,))
        conn.commit()
        return True
    return False