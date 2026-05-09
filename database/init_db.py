import pymysql
import os
import sys

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_db_connection

def run_sql_file(filename):
    # Ensure we look for the file in the same directory as this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, filename)
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            with open(file_path, 'r') as f:
                sql_commands = f.read().split(';')
                for command in sql_commands:
                    if command.strip():
                        cursor.execute(command)
        conn.commit()
        print(f"Successfully executed {file_path}")
    except Exception as e:
        print(f"Error executing {file_path}: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    run_sql_file('schema.sql')
