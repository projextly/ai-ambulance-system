from config import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash

def check_driver_login(mobile_number, password):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM drivers WHERE mobile_number=%s"
    cursor.execute(query, (mobile_number,))
    driver = cursor.fetchone()

    conn.close()
    
    if driver:
        # Check password hash
        try:
            if check_password_hash(driver['password'], password):
                return driver
        except ValueError:
            # Fallback for plain text passwords if hash check fails
            if driver['password'] == password:
                return driver
            
    return None


def register_driver(name, mobile, email, password, vehicle_number, location):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    hashed_pw = generate_password_hash(password)
    
    query = """
    INSERT INTO drivers (name, mobile_number, email_id, password, vehicle_number, location, status)
    VALUES (%s, %s, %s, %s, %s, %s, 'offline')
    """
    try:
        cursor.execute(query, (name, mobile, email, hashed_pw, vehicle_number, location))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error registering driver: {e}")
        return False
    finally:
        conn.close()


def update_driver_location(driver_id, lat, lon):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    UPDATE drivers 
    SET latitude=%s, longitude=%s, 
        status = IF(status = 'busy', 'busy', 'available'),
        updated_at = NOW()
    WHERE driver_id=%s
    """
    cursor.execute(query, (lat, lon, driver_id))
    conn.commit()
    conn.close()


def update_driver_status(driver_id, status):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "UPDATE drivers SET status=%s WHERE driver_id=%s"
    cursor.execute(query, (status, driver_id))

    conn.commit()
    conn.close()


def get_driver_by_mobile(mobile):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM drivers WHERE mobile_number=%s"
    cursor.execute(query, (mobile,))
    driver = cursor.fetchone()
    conn.close()
    return driver


def get_driver_by_email(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM drivers WHERE email_id=%s"
    cursor.execute(query, (email,))
    driver = cursor.fetchone()
    conn.close()
    return driver


def save_otp(email, otp):
    conn = get_db_connection()
    cursor = conn.cursor()
    # OTP expires in 5 minutes
    query = "UPDATE drivers SET otp=%s, otp_expiry = NOW() + INTERVAL 5 MINUTE WHERE email_id=%s"
    cursor.execute(query, (otp, email))
    conn.commit()
    conn.close()


def verify_otp(email, otp):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM drivers WHERE email_id=%s AND otp=%s AND otp_expiry > NOW()"
    cursor.execute(query, (email, otp))
    driver = cursor.fetchone()
    conn.close()
    return driver is not None


def reset_driver_password_by_email(email, new_password):
    conn = get_db_connection()
    cursor = conn.cursor()
    hashed_pw = generate_password_hash(new_password)
    query = "UPDATE drivers SET password=%s, otp=NULL, otp_expiry=NULL WHERE email_id=%s"
    cursor.execute(query, (hashed_pw, email))
    conn.commit()
    conn.close()


def get_available_drivers():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Only consider drivers who updated their location/heartbeat in last 120s
    query = "SELECT * FROM drivers WHERE status='available' AND updated_at >= NOW() - INTERVAL 120 SECOND"
    cursor.execute(query)
    drivers = cursor.fetchall()

    conn.close()
    return drivers