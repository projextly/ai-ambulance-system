from flask import Blueprint, request, jsonify, render_template
from models.driver import (
    check_driver_login, update_driver_location, update_driver_status, 
    register_driver, get_driver_by_mobile, get_driver_by_email, save_otp, verify_otp, 
    reset_driver_password_by_email
)
from models.patient_request import get_request_for_driver, accept_request, complete_request, unassign_driver
from models.feedback import get_feedback_by_driver
from utils.sms_helper import send_sms_otp
from utils.email_helper import send_email_otp
import random

driver_bp = Blueprint('driver', __name__)

@driver_bp.route('/driver_feedback/<int:driver_id>', methods=['GET'])
def get_driver_feedback_route(driver_id):
    feedback = get_feedback_by_driver(driver_id)
    return jsonify({"status": "success", "feedback": feedback})

@driver_bp.route('/driver_login', methods=['POST'])
def driver_login():
    data = request.json
    mobile_number = data.get('mobile_number')
    password = data.get('password')

    driver = check_driver_login(mobile_number, password)

    if driver:
        driver_id = driver['driver_id']
        # Mark as available on login to clear any previous stuck 'busy' state
        # But ONLY if they don't have an active assigned/accepted request
        active_req = get_request_for_driver(driver_id)
        if not active_req:
            update_driver_status(driver_id, 'available')
            
        return jsonify({
            "status": "success",
            "message": "Login success",
            "driver_id": driver_id
        })
    return jsonify({
        "status": "error",
        "message": "Invalid credentials"
    })


@driver_bp.route('/driver_register', methods=['GET', 'POST'])
def driver_register():
    if request.method == 'POST':
        data = request.json
        name = data.get('name')
        mobile = data.get('mobile')
        email = data.get('email')
        password = data.get('password')
        vehicle_number = data.get('vehicle_number')
        location = data.get('location')

        # Basic validation
        if not all([name, mobile, email, password, vehicle_number, location]):
            return jsonify({"status": "error", "message": "All fields are required"})
        
        if len(mobile) != 10:
             return jsonify({"status": "error", "message": "Mobile number must be 10 digits"})
        
        if len(password) < 6:
            return jsonify({"status": "error", "message": "Password must be at least 6 characters"})

        success = register_driver(name, mobile, email, password, vehicle_number, location)
        if success:
            return jsonify({
                "status": "success", 
                "message": "Registration successful! You can now log in."
            })
        else:
            return jsonify({
                "status": "error", 
                "message": "Registration failed. Email or Mobile might already exist."
            })

    return render_template('driver_register.html')


@driver_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        data = request.json
        action = data.get('action')
        email = data.get('email')

        if action == 'send_otp':
            driver = get_driver_by_email(email)
            if driver:
                otp = str(random.randint(100000, 999999))
                save_otp(email, otp)
                
                # Send Email OTP
                result = send_email_otp(email, otp)
                
                if result == "simulated":
                    return jsonify({
                        "status": "success", 
                        "message": f"SIMULATION MODE: Check server console for OTP sent to {email}"
                    })
                elif result is True:
                    return jsonify({"status": "success", "message": f"OTP sent to your registered email: {email}"})
                else:
                    return jsonify({"status": "error", "message": "Failed to send Email. Please check SMTP settings."})
            else:
                return jsonify({"status": "error", "message": "Email address not registered"})

        elif action == 'verify_otp':
            otp = data.get('otp')
            if verify_otp(email, otp):
                return jsonify({"status": "success", "message": "OTP verified"})
            else:
                return jsonify({"status": "error", "message": "Invalid or expired OTP"})

        elif action == 'reset_password':
            new_password = data.get('new_password')
            if len(new_password) < 6:
                 return jsonify({"status": "error", "message": "Password must be at least 6 characters"})
            
            reset_driver_password_by_email(email, new_password)
            return jsonify({"status": "success", "message": "Password reset successfully! You can now login."})

    return render_template('forgot_password.html')


@driver_bp.route('/update_driver_location', methods=['POST'])
def update_location():
    data = request.json

    update_driver_location(
        data['driver_id'],
        data['latitude'],
        data['longitude']
    )

    return jsonify({"status": "success", "message": "Location updated"})


@driver_bp.route('/check_request/<int:driver_id>', methods=['GET'])
def check_request(driver_id):
    req = get_request_for_driver(driver_id)

    if req:
        return jsonify({
            "status": "success",
            "request": req
        })

    return jsonify({"status": "error", "message": "No request"})


@driver_bp.route('/reject_request', methods=['POST'])
def reject_req():
    data = request.json
    try:
        request_id = int(data['request_id'])
        driver_id = int(data['driver_id'])

        unassign_driver(request_id)
        update_driver_status(driver_id, 'available')

        return jsonify({"status": "success", "message": "Request rejected"})
    except (KeyError, ValueError, TypeError) as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@driver_bp.route('/accept_request', methods=['POST'])
def accept_req():
    data = request.json
    try:
        request_id = int(data['request_id'])
        driver_id = int(data['driver_id'])

        accept_request(request_id, driver_id)
        # Status is already 'busy' from assignment, but we can ensure it
        update_driver_status(driver_id, 'busy')

        return jsonify({"status": "success", "message": "Request accepted"})
    except (KeyError, ValueError, TypeError) as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@driver_bp.route('/complete_trip', methods=['POST'])
def complete_trip_route():
    data = request.json
    try:
        driver_id = int(data['driver_id'])
        request_id = int(data['request_id'])

        complete_request(request_id)
        update_driver_status(driver_id, 'available')

        return jsonify({"status": "success", "message": "Trip completed"})
    except (KeyError, ValueError, TypeError) as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@driver_bp.route('/driver_offline', methods=['POST'])
def driver_offline():
    try:
        data = request.get_json(silent=True) or request.form
        driver_id = data.get('driver_id')
        if driver_id:
            update_driver_status(int(driver_id), 'offline')
            return jsonify({'status': 'success'})
    except Exception:
        pass
    return jsonify({'status': 'error'}), 400
