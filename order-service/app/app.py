from flask import Flask, jsonify, request
import mysql.connector
import os
import logging
from datetime import datetime
from flask_cors import CORS  # Add this line
app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
CORS(app)
db_config = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'MYSQL_PASSWORD'),
    'database': os.getenv('DB_NAME', 'order_db')
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def init_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                product_id INT NOT NULL,
                quantity INT NOT NULL,
                total_price DECIMAL(10,2) NOT NULL,
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            INSERT IGNORE INTO orders (user_id, product_id, quantity, total_price, status) 
            VALUES 
            (1, 1, 1, 999.99, 'completed'),
            (2, 2, 2, 39.98, 'pending'),
            (1, 3, 1, 12.50, 'shipped')
        ''')
        
        conn.commit()
        cursor.close()
        conn.close()
        logging.info("Order database initialized successfully")
    except Exception as e:
        logging.error(f"Order database initialization failed: {str(e)}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy", 
        "service": "order-service",
        "timestamp": "2024-01-01T00:00:00Z"
    })

@app.route('/orders', methods=['GET'])
def get_orders():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM orders")
        orders = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(orders)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
        order = cursor.fetchone()
        cursor.close()
        conn.close()
        if order:
            return jsonify(order)
        return jsonify({"error": "Order not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/orders', methods=['POST'])
def create_order():
    try:
        data = request.get_json()
        required_fields = ['user_id', 'product_id', 'quantity', 'total_price']
        
        if not data or any(field not in data for field in required_fields):
            return jsonify({"error": "user_id, product_id, quantity, and total_price are required"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (user_id, product_id, quantity, total_price, status) VALUES (%s, %s, %s, %s, %s)",
            (data['user_id'], data['product_id'], data['quantity'], data['total_price'], data.get('status', 'pending'))
        )
        conn.commit()
        order_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({
            "id": order_id,
            "user_id": data['user_id'],
            "product_id": data['product_id'],
            "quantity": data['quantity'],
            "total_price": float(data['total_price']),
            "status": data.get('status', 'pending')
        }), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    try:
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({"error": "Status is required"}), 400
        
        valid_statuses = ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']
        if data['status'] not in valid_statuses:
            return jsonify({"error": f"Invalid status. Must be one of: {valid_statuses}"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE orders SET status = %s WHERE id = %s",
            (data['status'], order_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"id": order_id, "status": data['status']})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5002, debug=True)
