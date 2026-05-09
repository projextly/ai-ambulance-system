from flask import Flask, render_template, jsonify
from flask.json.provider import DefaultJSONProvider
from datetime import datetime
import decimal

from routes.patient_routes import patient_bp
from routes.driver_routes import driver_bp

class CustomJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super().default(obj)

app = Flask(__name__)
app.json = CustomJSONProvider(app)

# Register Blueprints
app.register_blueprint(patient_bp)
app.register_blueprint(driver_bp)

# Pages
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/driver')
def driver():
    return render_template('driver.html')

@app.route('/dashboard')
def dashboard():
    return render_template('driver_dashboard.html')

@app.route('/request')
def request_page():
    return render_template('request.html')

@app.route('/tracking')
def tracking():
    return render_template('tracking.html')


import socket

def get_local_ip():
    try:
        # Create a dummy socket to find the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

if __name__ == '__main__':
    local_ip = get_local_ip()
    print(f"\n{'='*50}")
    print(f"AI Ambulance System is running!")
    print(f"Local:   http://localhost:5000")
    print(f"Network: http://{local_ip}:5000")
    print(f"{'='*50}\n")
    
    # Listen on all network interfaces to allow phone/laptop access
    app.run(host='0.0.0.0', port=5000, debug=True)