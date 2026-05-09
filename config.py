import pymysql
import pymysql.cursors

def get_db_connection():
    # Using PyMySQL for compatibility with Python 3.14+
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",  # Ensure this matches your MySQL password
        database="ambulance_system",
        cursorclass=pymysql.cursors.DictCursor
    )