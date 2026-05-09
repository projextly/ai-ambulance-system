from config import get_db_connection

def create_request(lat, lon):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO patient_requests (latitude, longitude, driver_id, status)
    VALUES (%s, %s, NULL, 'waiting')
    """
    cursor.execute(query, (lat, lon))
    conn.commit()

    request_id = cursor.lastrowid
    conn.close()

    return request_id


def assign_driver(request_id, driver_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    UPDATE patient_requests 
    SET driver_id=%s, status='assigned'
    WHERE id=%s
    """
    cursor.execute(query, (driver_id, request_id))

    conn.commit()
    conn.close()


def get_request_for_driver(driver_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Recovery: also return 'accepted' requests so driver can resume after refresh
    query = """
    SELECT * FROM patient_requests 
    WHERE driver_id=%s AND status IN ('assigned', 'accepted')
    ORDER BY created_at DESC
    LIMIT 1
    """
    cursor.execute(query, (driver_id,))
    req = cursor.fetchone()

    conn.close()
    return req


def unassign_driver(request_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    UPDATE patient_requests 
    SET driver_id=NULL, status='waiting'
    WHERE id=%s
    """
    cursor.execute(query, (request_id,))

    conn.commit()
    conn.close()


def accept_request(request_id, driver_id):
    print(f"[DB] Attempting to accept request {request_id} for driver {driver_id}")
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
    UPDATE patient_requests 
    SET status='accepted'
    WHERE id=%s AND driver_id=%s
    """
    cursor.execute(query, (int(request_id), int(driver_id)))
    rows = cursor.rowcount
    conn.commit()
    conn.close()
    print(f"[DB] accept_request: {rows} rows updated.")
    return rows > 0


def get_driver_location(driver_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT latitude, longitude FROM drivers WHERE driver_id=%s", (driver_id,))
    data = cursor.fetchone()

    conn.close()
    return data

def complete_request(request_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "UPDATE patient_requests SET status='completed' WHERE id=%s"
    cursor.execute(query, (request_id,))

    conn.commit()
    conn.close()

def get_request_status(request_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT status FROM patient_requests WHERE id=%s"
    cursor.execute(query, (request_id,))
    data = cursor.fetchone()

    conn.close()
    return data['status'] if data else None