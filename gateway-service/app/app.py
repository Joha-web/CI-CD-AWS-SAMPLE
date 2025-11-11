from flask import Flask, jsonify, render_template, request
import requests
import os
import logging
from flask_cors import CORS

app = Flask(__name__, template_folder="../templates", static_folder="../static")
logging.basicConfig(level=logging.INFO)
CORS(app)

# Service URLs - in production, these would be service names in Docker network
SERVICE_URLS = {
    'user': os.getenv('USER_SERVICE_URL', 'http://localhost:5000'),
    'product': os.getenv('PRODUCT_SERVICE_URL', 'http://localhost:5001'),
    'order': os.getenv('ORDER_SERVICE_URL', 'http://localhost:5002'),
    'inventory': os.getenv('INVENTORY_SERVICE_URL', 'http://localhost:5003')
}

def check_service_health(service_name, url):
    try:
        response = requests.get(f"{url}/health", timeout=5)
        if response.status_code == 200:
            return {"status": "healthy", "response": response.json()}
        else:
            return {"status": "unhealthy", "error": f"Status code: {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"status": "unreachable", "error": str(e)}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy", 
        "service": "gateway-service",
        "timestamp": "2024-01-01T00:00:00Z"
    })

@app.route('/api/status')
def service_status():
    """Check status of all microservices"""
    status = {}
    for service, url in SERVICE_URLS.items():
        status[service] = check_service_health(service, url)
    
    return jsonify(status)

# ==================== USER SERVICE ROUTES ====================
@app.route('/api/users', methods=['GET', 'POST'])
def users():
    try:
        if request.method == 'GET':
            response = requests.get(f"{SERVICE_URLS['user']}/users", timeout=5)
        else:  # POST
            response = requests.post(
                f"{SERVICE_URLS['user']}/users",
                json=request.get_json(),
                timeout=5
            )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"User service unavailable: {str(e)}"}), 503

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        response = requests.get(f"{SERVICE_URLS['user']}/users/{user_id}", timeout=5)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"User service unavailable: {str(e)}"}), 503

# ==================== PRODUCT SERVICE ROUTES ====================
@app.route('/api/products', methods=['GET', 'POST'])
def products():
    try:
        if request.method == 'GET':
            response = requests.get(f"{SERVICE_URLS['product']}/products", timeout=5)
        else:  # POST
            response = requests.post(
                f"{SERVICE_URLS['product']}/products",
                json=request.get_json(),
                timeout=5
            )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Product service unavailable: {str(e)}"}), 503

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        response = requests.get(f"{SERVICE_URLS['product']}/products/{product_id}", timeout=5)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Product service unavailable: {str(e)}"}), 503

# ==================== ORDER SERVICE ROUTES ====================
@app.route('/api/orders', methods=['GET', 'POST'])
def orders():
    try:
        if request.method == 'GET':
            response = requests.get(f"{SERVICE_URLS['order']}/orders", timeout=5)
        else:  # POST
            response = requests.post(
                f"{SERVICE_URLS['order']}/orders",
                json=request.get_json(),
                timeout=5
            )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Order service unavailable: {str(e)}"}), 503

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    try:
        response = requests.get(f"{SERVICE_URLS['order']}/orders/{order_id}", timeout=5)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Order service unavailable: {str(e)}"}), 503

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    try:
        response = requests.put(
            f"{SERVICE_URLS['order']}/orders/{order_id}/status",
            json=request.get_json(),
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Order service unavailable: {str(e)}"}), 503

# ==================== INVENTORY SERVICE ROUTES ====================
@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    try:
        response = requests.get(f"{SERVICE_URLS['inventory']}/inventory", timeout=5)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Inventory service unavailable: {str(e)}"}), 503

@app.route('/api/inventory/<int:product_id>', methods=['GET'])
def get_product_inventory(product_id):
    try:
        response = requests.get(f"{SERVICE_URLS['inventory']}/inventory/{product_id}", timeout=5)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Inventory service unavailable: {str(e)}"}), 503

@app.route('/api/inventory/<int:product_id>/update', methods=['PUT'])
def update_inventory(product_id):
    try:
        response = requests.put(
            f"{SERVICE_URLS['inventory']}/inventory/{product_id}/update",
            json=request.get_json(),
            timeout=5
        )
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Inventory service unavailable: {str(e)}"}), 503

@app.route('/api/inventory/low-stock', methods=['GET'])
def get_low_stock():
    try:
        response = requests.get(f"{SERVICE_URLS['inventory']}/inventory/low-stock", timeout=5)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Inventory service unavailable: {str(e)}"}), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
