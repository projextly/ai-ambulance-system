from flask import Blueprint, request, jsonify
from models.patient_request import create_request, assign_driver, get_driver_location, get_request_status
from models.driver import get_available_drivers, update_driver_status
from utils.helpers import find_nearest_driver
from models.feedback import save_feedback

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    data = request.json
    request_id = data.get('request_id')
    driver_id = data.get('driver_id')
    rating = data.get('rating')
    comment = data.get('comment')

    if not all([request_id, driver_id, rating]):
        return jsonify({"status": "error", "message": "Missing required fields"}), 400

    success = save_feedback(request_id, driver_id, rating, comment)
    if success:
        return jsonify({"status": "success", "message": "Feedback submitted successfully"})
    else:
        return jsonify({"status": "error", "message": "Failed to submit feedback"}), 500

@patient_bp.route('/request_ambulance', methods=['POST'])
def request_ambulance():
    data = request.json

    lat = data['latitude']
    lon = data['longitude']

    # 1. Create request
    request_id = create_request(lat, lon)

    # 2. Find nearest available driver
    drivers = get_available_drivers()
    nearest_driver = find_nearest_driver(lat, lon, drivers)

    if nearest_driver:
        # 3. Assign driver and mark as busy immediately to prevent double assignment
        assign_driver(request_id, nearest_driver['driver_id'])
        update_driver_status(nearest_driver['driver_id'], 'busy')

        return jsonify({
            "status": "success",
            "message": "Driver assigned",
            "driver_id": nearest_driver['driver_id'],
            "mobile_number": nearest_driver['mobile_number'],
            "request_id": request_id
        })

    return jsonify({
        "status": "error",
        "message": "No drivers available"
    })


@patient_bp.route('/driver_location/<int:driver_id>', methods=['GET'])
def driver_location(driver_id):
    location = get_driver_location(driver_id)
    return jsonify(location)

@patient_bp.route('/request_status/<int:request_id>', methods=['GET'])
def request_status(request_id):
    status = get_request_status(request_id)
    return jsonify({"status": status})