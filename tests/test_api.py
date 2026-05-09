import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def test_flow():
    print("Starting AI Ambulance System Verification Test...")
    
    # 1. Driver Login
    print("\n[1] Testing Driver Login...")
    login_data = {"driver_id": "101", "password": "1234"}
    res = requests.post(f"{BASE_URL}/driver_login", json=login_data)
    print(f"Response: {res.json()}")
    
    # 2. Update Driver Location (available)
    print("\n[2] Testing Driver Location Update...")
    loc_data = {"driver_id": "101", "latitude": 12.9716, "longitude": 77.5946}
    res = requests.post(f"{BASE_URL}/update_driver_location", json=loc_data)
    print(f"Response: {res.json()}")

    # 3. Patient Request Ambulance
    print("\n[3] Testing Patient Request...")
    req_data = {"latitude": 12.9720, "longitude": 77.5950}
    res = requests.post(f"{BASE_URL}/request_ambulance", json=req_data)
    resp_json = res.json()
    print(f"Response: {resp_json}")
    
    if resp_json['status'] == 'success':
        request_id = resp_json['request_id']
        driver_id = resp_json['driver_id']
        
        # 4. Check Request for Driver
        print(f"\n[4] Checking Request for Driver {driver_id}...")
        res = requests.get(f"{BASE_URL}/check_request/{driver_id}")
        print(f"Response: {res.json()}")
        
        # 5. Accept Request
        print("\n[5] Testing Request Acceptance...")
        accept_data = {"driver_id": driver_id, "request_id": request_id}
        res = requests.post(f"{BASE_URL}/accept_request", json=accept_data)
        print(f"Response: {res.json()}")
        
        # 6. Complete Trip
        print("\n[6] Testing Trip Completion...")
        complete_data = {"driver_id": driver_id, "request_id": request_id}
        res = requests.post(f"{BASE_URL}/complete_trip", json=complete_data)
        print(f"Response: {res.json()}")

if __name__ == "__main__":
    try:
        test_flow()
    except Exception as e:
        print(f"Error: {e}. Make sure the Flask app is running on {BASE_URL}")
