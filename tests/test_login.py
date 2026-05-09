
import requests

url = "http://localhost:5000/driver_login"
payload = {
    "driver_id": "105",
    "password": "1234"
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.json()}")
except Exception as e:
    print(f"Error: {e}")
