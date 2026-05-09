pimport pymysql
import sys
import os

# Add the project root to sys.path to import config
sys.path.append(os.getcwd())

from config import get_db_connection

def migrate():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        print("Starting migration...")
        
        # 1. Disable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        
        # 2. Modify driver_id to AUTO_INCREMENT
        # First check if it's already auto_increment
        cursor.execute("DESCRIBE drivers")
        columns = cursor.fetchall()
        driver_id_col = next(col for col in columns if col['Field'] == 'driver_id')
        
        if 'auto_increment' not in driver_id_col['Extra'].lower():
            print("Adding AUTO_INCREMENT to driver_id...")
            cursor.execute("ALTER TABLE drivers MODIFY COLUMN driver_id INT AUTO_INCREMENT;")
        
        # 3. Add new columns if they don't exist
        existing_columns = [col['Field'] for col in columns]
        
        if 'email_id' not in existing_columns:
            print("Adding email_id...")
            # Add as nullable first to avoid UNIQUE constraint violation on existing empty strings
            cursor.execute("ALTER TABLE drivers ADD COLUMN email_id VARCHAR(100) AFTER mobile_number;")
            
            # Update existing rows with placeholder data
            cursor.execute("""
                UPDATE drivers SET 
                email_id = CONCAT(LOWER(REPLACE(name, ' ', '')), driver_id, '@example.com')
                WHERE email_id IS NULL OR email_id = '';
            """)
            
            # Now set to NOT NULL and UNIQUE
            cursor.execute("ALTER TABLE drivers MODIFY COLUMN email_id VARCHAR(100) NOT NULL UNIQUE;")
        
        if 'vehicle_number' not in existing_columns:
            print("Adding vehicle_number...")
            cursor.execute("ALTER TABLE drivers ADD COLUMN vehicle_number VARCHAR(20) AFTER email_id;")
            cursor.execute("UPDATE drivers SET vehicle_number = CONCAT('BR01-', driver_id) WHERE vehicle_number IS NULL OR vehicle_number = '';")
            cursor.execute("ALTER TABLE drivers MODIFY COLUMN vehicle_number VARCHAR(20) NOT NULL;")
            
        if 'location' not in existing_columns:
            print("Adding location...")
            cursor.execute("ALTER TABLE drivers ADD COLUMN location VARCHAR(150) AFTER vehicle_number;")
            cursor.execute("UPDATE drivers SET location = 'Patna' WHERE location IS NULL OR location = '';")
            cursor.execute("ALTER TABLE drivers MODIFY COLUMN location VARCHAR(150) NOT NULL;")
            
        if 'created_at' not in existing_columns:
            print("Adding created_at...")
            cursor.execute("ALTER TABLE drivers ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP AFTER updated_at;")
        
        # 4. Enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        
        conn.commit()
        print("Migration completed successfully.")
    except Exception as e:
        print(f"Migration failed: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()
