from config import get_db_connection

def save_feedback(request_id, driver_id, rating, comment):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = "INSERT INTO feedback (request_id, driver_id, rating, comment) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (request_id, driver_id, rating, comment))
        connection.commit()
        connection.close()
        return True
    except Exception as e:
        print(f"Error saving feedback: {e}")
        return False

def get_feedback_by_driver(driver_id):
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = "SELECT * FROM feedback WHERE driver_id = %s ORDER BY created_at DESC"
            cursor.execute(sql, (driver_id,))
            feedback = cursor.fetchall()
        connection.close()
        return feedback
    except Exception as e:
        print(f"Error fetching feedback: {e}")
        return []
