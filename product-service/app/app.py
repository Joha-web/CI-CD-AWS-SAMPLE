from flask import Flask, jsonify, request
import mysql.connector
import os
import logging
from flask_cors import CORS  
app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
CORS(app)
db_config = {
    'host': os.getenv('DB_HOST', '172.17.0.1'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'MYSQL_PASSWORD'),
    'database': os.getenv('DB_NAME', 'product_db')
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def init_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                category VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            INSERT IGNORE INTO products (name, price, category) 
            VALUES 
            ('Laptop', 999.99, 'Electronics'),
            ('Book', 19.99, 'Education'),
            ('Coffee Mug', 12.50, 'Kitchen')
        ''')
        
        conn.commit()
        cursor.close()
        conn.close()
        logging.info("Product database initialized successfully")
    except Exception as e:
        logging.error(f"Product database initialization failed: {str(e)}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy", 
        "service": "product-service",
        "timestamp": "2024-01-01T00:00:00Z"
    })

@app.route('/products', methods=['GET'])
def get_products():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, price, category, created_at FROM products")
        products = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(products)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, price, category FROM products WHERE id = %s", (product_id,))
        product = cursor.fetchone()
        cursor.close()
        conn.close()
        if product:
            return jsonify(product)
        return jsonify({"error": "Product not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()
        if not data or 'name' not in data or 'price' not in data:
            return jsonify({"error": "Name and price are required"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, category) VALUES (%s, %s, %s)",
            (data['name'], data['price'], data.get('category', 'General'))
        )
        conn.commit()
        product_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({
            "id": product_id, 
            "name": data['name'], 
            "price": float(data['price']), 
            "category": data.get('category', 'General')
        }), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001, debug=True)
