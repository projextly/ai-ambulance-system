import pymysql
from config import get_db_connection

def migrate():
    try:
        connection = get_db_connection()
        with connection.cursor() as cursor:
            # Create feedback table
            sql = """
            CREATE TABLE IF NOT EXISTS feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                request_id INT NOT NULL,
                driver_id INT NOT NULL,
                rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (request_id) REFERENCES patient_requests(id),
                FOREIGN KEY (driver_id) REFERENCES drivers(driver_id)
            );
            """
            cursor.execute(sql)
            print("Feedback table created successfully!")
        
        connection.commit()
        connection.close()
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate()
