import pymysql
import sys
import os

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_db_connection
from models.patient_request import accept_request, get_request_status

def test_accept():
    request_id = 28 # From our db check
    driver_id = 104 # From our db check
    
    print(f"Testing accept_request for request {request_id} and driver {driver_id}...")
    
    status_before = get_request_status(request_id)
    print(f"Status before: {status_before}")
    
    try:
        accept_request(request_id, driver_id)
        print("Function called successfully.")
    except Exception as e:
        print(f"Error calling accept_request: {e}")
        
    status_after = get_request_status(request_id)
    print(f"Status after: {status_after}")

if __name__ == "__main__":
    test_accept()
