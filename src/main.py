from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import mysql.connector

app = Flask(__name__)
app.config['SECRET_KEY'] = "raf"
app.config["JWT_SECRET_KEY"] = "rafjwt"

CORS(app)

jwt = JWTManager(app)

db_config = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "root",
    "database": "projekat2025"
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    role = data.get('role', 'kupac')
    
    if role == 'admin':
        return jsonify({"msg": "Ne mozete se registrovati kao admin!"}), 403

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO users (username, password, email, birth_year, profile_pic, role, balance) VALUES (%s, %s, %s, %s, %s, %s, 0)"
        values = (data['username'], data['password'], data['email'], data.get('birth_year'), data.get('profile_pic', ''), role)
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"msg": "Uspesna registracija!"}), 201
    except mysql.connector.Error as err:
        return jsonify({"msg": str(err)}), 400

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (data.get('username'), data.get('password')))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user:
        access_token = create_access_token(identity=str(user['id']))
        return jsonify(access_token=access_token, role=user['role'], msg="Uspesan login")
    else:
        return jsonify({"msg": "Pogresan username ili password"}), 401

@app.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, username, email, birth_year, role, balance, profile_pic FROM users WHERE id = %s", (current_user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if user:
        return jsonify(user)
    return jsonify({"msg": "Korisnik nije pronađen"}), 404

@app.route('/profile/update', methods=['PUT'])
@jwt_required()
def update_profile():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "UPDATE users SET email=%s, birth_year=%s, profile_pic=%s WHERE id=%s"
    values = (data.get('email'), data.get('birth_year'), data.get('profile_pic'), current_user_id)
    
    cursor.execute(query, values)
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Profil ažuriran"})

@app.route('/add-money', methods=['POST'])
@jwt_required()
def add_money():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    amount = data.get('amount')
    if not amount or amount <= 0:
        return jsonify({"msg": "Iznos mora biti pozitivan"}), 400
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET balance = balance + %s WHERE id = %s", (amount, current_user_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Novac dodat"})

@app.route('/products', methods=['GET'])
@jwt_required()
def get_products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT p.*, u.username as seller_name FROM products p JOIN users u ON p.seller_id = u.id")
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(products)

@app.route('/products/<int:id>', methods=['GET'])
@jwt_required()
def get_product_details(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT p.*, u.username as seller_name FROM products p JOIN users u ON p.seller_id = u.id WHERE p.id = %s", (id,))
    product = cursor.fetchone()
    
    if not product:
        cursor.close()
        conn.close()
        return jsonify({"msg": "Nije nadjeno"}), 404

    cursor.execute("SELECT c.*, u.username FROM comments c JOIN users u ON c.user_id = u.id WHERE c.product_id = %s ORDER BY c.created_at DESC", (id,))
    comments = cursor.fetchall()
    
    cursor.close()
    conn.close()
    product['comments'] = comments
    return jsonify(product)

@app.route('/products/add', methods=['POST'])
@jwt_required()
def add_product():
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT role FROM users WHERE id = %s", (current_user_id,))
    user = cursor.fetchone()
    if user['role'] not in ['prodavac', 'admin']:
        return jsonify({"msg": "Zabranjeno"}), 403

    data = request.get_json()
    query = "INSERT INTO products (name, price, quantity, description, image_url, seller_id) VALUES (%s, %s, %s, %s, %s, %s)"
    values = (data['name'], data['price'], data['quantity'], data.get('description', ''), data.get('image_url', ''), current_user_id)
    cursor.execute(query, values)
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Proizvod dodat"}), 201

@app.route('/products/update/<int:id>', methods=['PUT'])
@jwt_required()
def update_product(id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT role FROM users WHERE id = %s", (current_user_id,))
    role = cursor.fetchone()['role']
    cursor.execute("SELECT seller_id FROM products WHERE id = %s", (id,))
    product = cursor.fetchone()

    if not product: return jsonify({"msg": "Nema proizvoda"}), 404
    if role != 'admin' and str(product['seller_id']) != str(current_user_id):
        return jsonify({"msg": "Zabranjeno"}), 403

    query = "UPDATE products SET name=%s, price=%s, quantity=%s, description=%s, image_url=%s WHERE id=%s"
    values = (data['name'], data['price'], data['quantity'], data.get('description', ''), data.get('image_url', ''), id)
    cursor.execute(query, values)
    conn.commit()
    conn.close()
    return jsonify({"msg": "Proizvod azuriran"})

@app.route('/products/delete/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_product(id):
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT role FROM users WHERE id = %s", (current_user_id,))
    role = cursor.fetchone()['role']
    cursor.execute("SELECT seller_id FROM products WHERE id = %s", (id,))
    product = cursor.fetchone()

    if not product:
        return jsonify({"msg": "Nema proizvoda"}), 404
    if role != 'admin' and str(product['seller_id']) != str(current_user_id):
        return jsonify({"msg": "Zabranjeno"}), 403

    cursor.execute("DELETE FROM products WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Obrisano"})

@app.route('/cart/add/<int:product_id>', methods=['POST'])
@jwt_required()
def add_to_cart(product_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    quantity = data.get('quantity', 1)
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cart_items WHERE user_id = %s AND product_id = %s", (current_user_id, product_id))
    existing = cursor.fetchone()
    
    if existing:
        cursor.execute("UPDATE cart_items SET quantity = quantity + %s WHERE id = %s", (quantity, existing['id']))
    else:
        cursor.execute("INSERT INTO cart_items (user_id, product_id, quantity) VALUES (%s, %s, %s)", (current_user_id, product_id, quantity))
    
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Dodato"})

@app.route('/cart', methods=['GET'])
@jwt_required()
def view_cart():
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT c.id, c.quantity, c.product_id, p.name, p.price, (p.price * c.quantity) as total_price FROM cart_items c JOIN products p ON c.product_id = p.id WHERE c.user_id = %s"
    cursor.execute(query, (current_user_id,))
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(items)

@app.route('/cart/update/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_cart_quantity(product_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    new_quantity = data.get('quantity')
    
    if not new_quantity or new_quantity < 1:
        return jsonify({"msg": "Količina mora biti bar 1"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT quantity FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    
    if not product or product['quantity'] < new_quantity:
        conn.close()
        return jsonify({"msg": "Nema dovoljno na stanju"}), 400

    cursor.execute("UPDATE cart_items SET quantity = %s WHERE user_id = %s AND product_id = %s", (new_quantity, current_user_id, product_id))
    conn.commit()
    conn.close()
    return jsonify({"msg": "Količina ažurirana"})

@app.route('/cart/delete/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_from_cart(product_id):
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cart_items WHERE user_id = %s AND product_id = %s", (current_user_id, product_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Obrisano iz korpe"})

@app.route('/checkout', methods=['POST'])
@jwt_required()
def checkout():
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT balance FROM users WHERE id = %s", (current_user_id,))
        user_row = cursor.fetchone()
        current_balance = float(user_row['balance'])

        cursor.execute("SELECT c.quantity, p.id, p.name, p.price, p.seller_id, p.quantity as stock FROM cart_items c JOIN products p ON c.product_id = p.id WHERE c.user_id = %s", (current_user_id,))
        items = cursor.fetchall()

        if not items: 
            return jsonify({"msg": "Prazna korpa"}), 400

        total_cost = sum(float(i['price']) * int(i['quantity']) for i in items)

        if current_balance < total_cost: 
            return jsonify({"msg": "Nedovoljno sredstava"}), 400

        for i in items:
            if i['stock'] < i['quantity']: 
                raise Exception(f"Nema dovoljno na stanju za {i['name']}")

        new_balance = current_balance - total_cost
        cursor.execute("UPDATE users SET balance = %s WHERE id = %s", (new_balance, current_user_id))
        
        for i in items:
            item_total = float(i['price']) * int(i['quantity'])
            cursor.execute("UPDATE users SET balance = balance + %s WHERE id = %s", (item_total, i['seller_id']))
            cursor.execute("UPDATE products SET quantity = quantity - %s WHERE id = %s", (i['quantity'], i['id']))
            cursor.execute("INSERT INTO orders (user_id, product_name, price, quantity, total_price) VALUES (%s, %s, %s, %s, %s)", (current_user_id, i['name'], i['price'], i['quantity'], item_total))
        
        cursor.execute("DELETE FROM cart_items WHERE user_id = %s", (current_user_id,))
        
        conn.commit()
        return jsonify({"msg": "Uspesna kupovina"})

    except Exception as e:
        conn.rollback()
        return jsonify({"msg": str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@app.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM orders WHERE user_id = %s ORDER BY date_purchased DESC", (current_user_id,))
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(orders)

@app.route('/products/<int:id>/comment', methods=['POST'])
@jwt_required()
def add_comment(id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO comments (product_id, user_id, content) VALUES (%s, %s, %s)", (id, current_user_id, data['content']))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Komentar dodat"})

@app.route('/products/<int:product_id>/comment/delete/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(product_id, comment_id):
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT role FROM users WHERE id = %s", (current_user_id,))
    role = cursor.fetchone()['role']
    cursor.execute("SELECT product_id FROM comments WHERE id = %s", (comment_id,))
    comment = cursor.fetchone()
    if not comment: return jsonify({"msg": "Nema komentara"}), 404
    
    cursor.execute("SELECT seller_id FROM products WHERE id = %s", (comment['product_id'],))
    product = cursor.fetchone()

    if role == 'admin' or str(product['seller_id']) == str(current_user_id):
        cursor.execute("DELETE FROM comments WHERE id = %s", (comment_id,))
        conn.commit()
        return jsonify({"msg": "Obrisano"})
    return jsonify({"msg": "Zabranjeno"}), 403

@app.route('/admin/users', methods=['GET'])
@jwt_required()
def admin_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT role FROM users WHERE id = %s", (get_jwt_identity(),))
    if cursor.fetchone()['role'] != 'admin': return jsonify({"msg": "Zabranjeno"}), 403
    cursor.execute("SELECT id, username, email, role FROM users")
    users = cursor.fetchall()
    conn.close()
    return jsonify(users)

@app.route('/admin/users/update/<int:id>', methods=['PUT'])
@jwt_required()
def admin_update_user(id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT role FROM users WHERE id = %s", (current_user_id,))
    if cursor.fetchone()['role'] != 'admin': return jsonify({"msg": "Zabranjeno"}), 403

    query = "UPDATE users SET email=%s, role=%s WHERE id=%s"
    values = (data.get('email'), data.get('role'), id)
    
    cursor.execute(query, values)
    conn.commit()
    conn.close()
    return jsonify({"msg": "Korisnik ažuriran"})

@app.route('/admin/users/delete/<int:id>', methods=['DELETE'])
@jwt_required()
def admin_delete_user(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT role FROM users WHERE id = %s", (get_jwt_identity(),))
    if cursor.fetchone()['role'] != 'admin': return jsonify({"msg": "Zabranjeno"}), 403
    cursor.execute("DELETE FROM users WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    return jsonify({"msg": "Korisnik obrisan"})

@app.route('/admin/create-admin', methods=['POST'])
@jwt_required()
def create_admin():
    current_user_id = get_jwt_identity()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT role FROM users WHERE id = %s", (current_user_id,))
    if cursor.fetchone()['role'] != 'admin':
        return jsonify({"msg": "Samo admin može kreirati admina"}), 403

    data = request.get_json()
    try:
        query = "INSERT INTO users (username, password, email, role, balance) VALUES (%s, %s, %s, 'admin', 0)"
        cursor.execute(query, (data['username'], data['password'], data['email']))
        conn.commit()
        return jsonify({"msg": "Novi admin kreiran"})
    except Exception as e:
        return jsonify({"msg": str(e)}), 400
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5000)