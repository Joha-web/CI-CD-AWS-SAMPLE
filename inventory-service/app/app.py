from flask import Flask, jsonify, request
import mysql.connector
import os
import logging
from flask_cors import CORS  # Add this line
app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
CORS(app)
db_config = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'MYSQL_PASSWORD'),
    'database': os.getenv('DB_NAME', 'inventory_db')
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def init_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory (
                id INT AUTO_INCREMENT PRIMARY KEY,
                product_id INT NOT NULL UNIQUE,
                quantity INT NOT NULL,
                low_stock_threshold INT DEFAULT 10,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            INSERT IGNORE INTO inventory (product_id, quantity, low_stock_threshold) 
            VALUES 
            (1, 50, 5),
            (2, 200, 20),
            (3, 15, 10)
        ''')
        
        conn.commit()
        cursor.close()
        conn.close()
        logging.info("Inventory database initialized successfully")
    except Exception as e:
        logging.error(f"Inventory database initialization failed: {str(e)}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy", 
        "service": "inventory-service",
        "timestamp": "2024-01-01T00:00:00Z"
    })

@app.route('/inventory', methods=['GET'])
def get_inventory():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM inventory")
        inventory = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(inventory)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/inventory/<int:product_id>', methods=['GET'])
def get_product_inventory(product_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM inventory WHERE product_id = %s", (product_id,))
        inventory = cursor.fetchone()
        cursor.close()
        conn.close()
        if inventory:
            return jsonify(inventory)
        return jsonify({"error": "Product not found in inventory"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/inventory/<int:product_id>/update', methods=['PUT'])
def update_inventory(product_id):
    try:
        data = request.get_json()
        if not data or 'quantity' not in data:
            return jsonify({"error": "Quantity is required"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if product exists in inventory
        cursor.execute("SELECT * FROM inventory WHERE product_id = %s", (product_id,))
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute(
                "UPDATE inventory SET quantity = %s WHERE product_id = %s",
                (data['quantity'], product_id)
            )
        else:
            cursor.execute(
                "INSERT INTO inventory (product_id, quantity) VALUES (%s, %s)",
                (product_id, data['quantity'])
            )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({"product_id": product_id, "quantity": data['quantity']})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/inventory/low-stock', methods=['GET'])
def get_low_stock():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM inventory WHERE quantity <= low_stock_threshold")
        low_stock_items = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(low_stock_items)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5003, debug=True)
