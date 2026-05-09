import sys
import os
import pymysql
import json
from datetime import datetime

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        import decimal
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super(DateTimeEncoder, self).default(obj)

try:
    from config import get_db_connection
    conn = get_db_connection()
    with conn.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT driver_id, name, status FROM drivers")
        drivers = cursor.fetchall()
        print("--- DRIVERS ---")
        print(json.dumps(drivers, indent=2))
        
        cursor.execute("SELECT id, driver_id, status, created_at FROM patient_requests ORDER BY created_at DESC LIMIT 5")
        requests = cursor.fetchall()
        print("\n--- RECENT REQUESTS ---")
        print(json.dumps(requests, indent=2, cls=DateTimeEncoder))
    conn.close()
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
