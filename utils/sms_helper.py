import requests

# Fast2SMS API Key - Replace this with your real API key from Fast2SMS.com
FAST2SMS_API_KEY = "YOUR_FAST2SMS_API_KEY_HERE"

def send_sms_otp(mobile, otp):
    """
    Sends a real SMS OTP using Fast2SMS API.
    You need to create an account on fast2sms.com and get your API key.
    """
    if FAST2SMS_API_KEY == "YOUR_FAST2SMS_API_KEY_HERE":
        print("\n" + "="*50)
        print(f"!!! SMS SIMULATION MODE !!!")
        print(f"To: {mobile}")
        print(f"OTP: {otp}")
        print("To send real SMS, update FAST2SMS_API_KEY in utils/sms_helper.py")
        print("="*50 + "\n")
        return "simulated"

    url = "https://www.fast2sms.com/dev/bulkV2"
    
    payload = {
        "variables_values": otp,
        "route": "otp",
        "numbers": mobile,
    }
    
    headers = {
        'authorization': FAST2SMS_API_KEY,
        'Content-Type': "application/x-www-form-urlencoded",
        'Cache-Control': "no-cache",
    }

    try:
        response = requests.post(url, data=payload, headers=headers)
        result = response.json()
        if result.get("return"):
            print(f"SUCCESS: OTP successfully sent to {mobile} via Fast2SMS")
            return True
        else:
            error_msg = result.get('message', 'Unknown Error')
            print(f"FAST2SMS ERROR: {error_msg}")
            return False
    except Exception as e:
        print(f"SYSTEM ERROR sending SMS: {e}")
        return False
