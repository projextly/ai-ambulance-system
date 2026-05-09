import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

from models.driver import register_driver, check_driver_login, get_db_connection

def test_registration_flow():
    print("Testing Registration Flow...")
    
    test_data = {
        "name": "Test Driver",
        "mobile": "1234567890",
        "email": "test@example.com",
        "password": "testpassword123",
        "vehicle_number": "TEST-01",
        "location": "Test City"
    }
    
    # 1. Register
    print(f"Registering {test_data['email']}...")
    success = register_driver(
        test_data['name'], 
        test_data['mobile'], 
        test_data['email'], 
        test_data['password'], 
        test_data['vehicle_number'], 
        test_data['location']
    )
    
    if not success:
        print("FAILED: Registration failed")
        return
    
    print("SUCCESS: Registration successful")
    
    # 2. Get the assigned ID
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT driver_id FROM drivers WHERE email_id = %s", (test_data['email'],))
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        print("FAILED: Could not find registered driver in database")
        return
    
    driver_id = result['driver_id']
    print(f"Driver ID assigned: {driver_id}")
    
    # 3. Test Login
    print("Testing Login...")
    driver = check_driver_login(driver_id, test_data['password'])
    
    if driver:
        print(f"SUCCESS: Login successful for driver {driver_id}")
    else:
        print("FAILED: Login failed for registered driver")
        
    # 4. Cleanup
    print("Cleaning up...")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM drivers WHERE driver_id = %s", (driver_id,))
    conn.commit()
    conn.close()
    print("Cleanup done.")

if __name__ == "__main__":
    test_registration_flow()
