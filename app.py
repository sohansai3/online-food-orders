import os
import sqlite3
from functools import wraps
from datetime import datetime

from flask import Flask, g, redirect, render_template, request, session, url_for, jsonify
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "database", "food_delivery.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config["DATABASE"] = DATABASE


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            role TEXT NOT NULL DEFAULT 'customer'
        );
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cuisine TEXT NOT NULL,
            address TEXT NOT NULL,
            rating REAL NOT NULL DEFAULT 4.5,
            delivery_time TEXT NOT NULL,
            delivery_fee REAL NOT NULL DEFAULT 0,
            image TEXT NOT NULL,
            description TEXT
        );
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            image TEXT NOT NULL,
            popular INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            restaurant_id INTEGER NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Preparing',
            address TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (item_id) REFERENCES menu_items(id)
        );
        """
    )
    db.commit()


def seed_db():
    db = get_db()
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        db.execute(
            "INSERT INTO users (name, email, password, phone, role) VALUES (?, ?, ?, ?, ?)",
            ("Alex Morgan", "alex@example.com", generate_password_hash("password"), "555-0101", "customer"),
        )
        db.execute(
            "INSERT INTO users (name, email, password, phone, role) VALUES (?, ?, ?, ?, ?)",
            ("Restaurant Manager", "manager@bites.com", generate_password_hash("password"), "555-0102", "restaurant"),
        )
        db.execute(
            "INSERT INTO users (name, email, password, phone, role) VALUES (?, ?, ?, ?, ?)",
            ("Admin", "admin@bites.com", generate_password_hash("password"), "555-0103", "admin"),
        )

    if db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 0:
        restaurants = [
            ("Bella Italia", "Italian", "18 Orchard Avenue", 4.8, "25–35 min", 2.49,
             "https://images.unsplash.com/photo-1552566626-52f8b828add9?auto=format&fit=crop&w=900&q=85",
             "Handmade pasta, wood-fired pizza, and timeless Italian favorites."),
            ("Green Garden", "Healthy", "42 Market Street", 4.7, "20–30 min", 1.99,
             "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=900&q=85",
             "Bright seasonal bowls, fresh juices, and nourishing vegetarian meals."),
            ("Spice Route", "Indian", "7 Curry Lane", 4.9, "30–40 min", 2.99,
             "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=900&q=85",
             "Fragrant curries and regional classics prepared with bold spices."),
            ("Burger Haus", "American", "91 West Park", 4.6, "15–25 min", 1.49,
             "https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=900&q=85",
             "Smash burgers, crispy sides, and thick shakes made to order."),
            ("Sakura Sushi", "Japanese", "12 River Road", 4.8, "25–35 min", 3.49,
             "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?auto=format&fit=crop&w=900&q=85",
             "Fresh sushi, warm ramen, and modern Japanese plates."),
            ("Taco Fiesta", "Mexican", "33 Sunset Plaza", 4.5, "20–30 min", 1.99,
             "https://images.unsplash.com/photo-1551504734-5ee1c4a1479b?auto=format&fit=crop&w=900&q=85",
             "Street-style tacos, burritos, and house-made salsas."),
        ]
        db.executemany(
            "INSERT INTO restaurants (name,cuisine,address,rating,delivery_time,delivery_fee,image,description) "
            "VALUES (?,?,?,?,?,?,?,?)",
            restaurants,
        )

    if db.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0] == 0:
        items = [
            (1, "Truffle Mushroom Pasta", "Silky pasta, roasted mushrooms, parmesan, and truffle cream.", 18.50, "Pasta",
             "https://images.unsplash.com/photo-1473093295043-cdd812d0e601?auto=format&fit=crop&w=700&q=85", 1),
            (1, "Wood-Fired Margherita", "San Marzano tomatoes, fresh mozzarella, basil, and olive oil.", 16.00, "Pizza",
             "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=700&q=85", 1),
            (1, "Classic Tiramisu", "Espresso-soaked layers with mascarpone cream.", 8.50, "Dessert",
             "https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?auto=format&fit=crop&w=700&q=85", 0),
            (2, "Rainbow Buddha Bowl", "Avocado, quinoa, chickpeas, roasted vegetables, and tahini.", 14.50, "Bowls",
             "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=700&q=85", 1),
            (2, "Green Protein Smoothie", "Spinach, banana, mango, oat milk, and plant protein.", 7.50, "Drinks",
             "https://images.unsplash.com/photo-1610970881699-44a5587cabec?auto=format&fit=crop&w=700&q=85", 0),
            (2, "Berry Chia Pudding", "Coconut milk, chia seeds, berries, and maple.", 7.00, "Dessert",
             "https://images.unsplash.com/photo-1494597564530-871f2b93ac55?auto=format&fit=crop&w=700&q=85", 0),
            (3, "Butter Chicken", "Tender chicken simmered in a rich tomato and butter sauce.", 17.50, "Curry",
             "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&w=700&q=85", 1),
            (3, "Vegetable Samosas", "Crisp pastries filled with spiced potato and peas.", 7.50, "Starters",
             "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=700&q=85", 0),
            (3, "Garlic Naan", "Warm tandoor bread brushed with garlic butter.", 4.50, "Sides",
             "https://images.unsplash.com/photo-1617692855027-33b14f061079?auto=format&fit=crop&w=700&q=85", 0),
            (4, "The Haus Burger", "Double beef, cheddar, pickles, onions, and signature sauce.", 15.50, "Burgers",
             "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=700&q=85", 1),
            (4, "Loaded Fries", "Skin-on fries, cheese sauce, scallions, and crispy shallots.", 8.50, "Sides",
             "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=700&q=85", 0),
            (4, "Chocolate Shake", "Chocolate ice cream blended until thick and creamy.", 6.50, "Drinks",
             "https://images.unsplash.com/photo-1579954115545-a955e57c4e71?auto=format&fit=crop&w=700&q=85", 0),
            (5, "Sakura Sushi Set", "Chef's selection of eight nigiri and six rolls.", 24.00, "Sushi",
             "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?auto=format&fit=crop&w=700&q=85", 1),
            (5, "Spicy Tonkotsu Ramen", "Pork broth, noodles, egg, chashu, and chili oil.", 18.50, "Ramen",
             "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=700&q=85", 1),
            (5, "Chicken Gyoza", "Pan-seared dumplings with ponzu dipping sauce.", 9.50, "Starters",
             "https://images.unsplash.com/photo-1626804475297-41608ea09aeb?auto=format&fit=crop&w=700&q=85", 0),
            (6, "Street Taco Trio", "Three tacos with your choice of carne asada or chicken.", 13.50, "Tacos",
             "https://images.unsplash.com/photo-1551504734-5ee1c4a1479b?auto=format&fit=crop&w=700&q=85", 1),
            (6, "Chicken Burrito", "Rice, beans, grilled chicken, pico, cheese, and salsa.", 14.00, "Burritos",
             "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&w=700&q=85", 0),
            (6, "Churros", "Cinnamon sugar churros with chocolate sauce.", 6.50, "Dessert",
             "https://images.unsplash.com/photo-1624371414361-e670edf489c9?auto=format&fit=crop&w=700&q=85", 0),
        ]
        db.executemany(
            "INSERT INTO menu_items (restaurant_id,name,description,price,category,image,popular) "
            "VALUES (?,?,?,?,?,?,?)",
            items,
        )
    db.commit()


@app.before_request
def load_context():
    init_db()
    seed_db()


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login", next=request.path))
            if role and session.get("role") not in ([role] if isinstance(role, str) else role):
                return redirect(url_for("index"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def cart():
    return session.setdefault("cart", {})


@app.context_processor
def inject_globals():
    db = get_db()
    cart_count = sum(int(q) for q in cart().values())
    user = None
    if "user_id" in session:
        user = db.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    return {"cart_count": cart_count, "current_user": user}


@app.route("/")
def index():
    db = get_db()
    search = request.args.get("q", "").strip()
    cuisine = request.args.get("cuisine", "").strip()
    query = "SELECT * FROM restaurants WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE ? OR cuisine LIKE ?)"
        params.extend((f"%{search}%", f"%{search}%"))
    if cuisine:
        query += " AND cuisine = ?"
        params.append(cuisine)
    query += " ORDER BY rating DESC"
    restaurants = db.execute(query, params).fetchall()
    cuisines = db.execute("SELECT DISTINCT cuisine FROM restaurants ORDER BY cuisine").fetchall()
    popular = db.execute(
        "SELECT m.*, r.name AS restaurant_name FROM menu_items m "
        "JOIN restaurants r ON r.id = m.restaurant_id WHERE m.popular = 1 LIMIT 8"
    ).fetchall()
    return render_template("index.html", restaurants=restaurants, cuisines=cuisines,
                           popular=popular, search=search, cuisine=cuisine)


@app.route("/restaurant/<int:restaurant_id>")
def restaurant(restaurant_id):
    db = get_db()
    venue = db.execute("SELECT * FROM restaurants WHERE id = ?", (restaurant_id,)).fetchone()
    if not venue:
        return render_template("404.html"), 404
    category = request.args.get("category", "")
    query = "SELECT * FROM menu_items WHERE restaurant_id = ?"
    params = [restaurant_id]
    if category:
        query += " AND category = ?"
        params.append(category)
    items = db.execute(query, params).fetchall()
    categories = db.execute(
        "SELECT DISTINCT category FROM menu_items WHERE restaurant_id = ? ORDER BY category",
        (restaurant_id,),
    ).fetchall()
    return render_template("restaurant.html", restaurant=venue, items=items,
                           categories=categories, category=category)


@app.route("/cart")
def cart_page():
    db = get_db()
    lines = []
    subtotal = 0
    for item_id, quantity in cart().items():
        item = db.execute(
            "SELECT m.*, r.name AS restaurant_name, r.delivery_fee "
            "FROM menu_items m JOIN restaurants r ON r.id = m.restaurant_id WHERE m.id = ?",
            (item_id,),
        ).fetchone()
        if item:
            line_total = item["price"] * int(quantity)
            subtotal += line_total
            lines.append({"item": item, "quantity": int(quantity), "total": line_total})
    delivery_fee = lines[0]["item"]["delivery_fee"] if lines else 0
    tax = round(subtotal * 0.08, 2)
    return render_template("cart.html", lines=lines, subtotal=subtotal,
                           delivery_fee=delivery_fee, tax=tax, grand_total=subtotal + delivery_fee + tax)


@app.route("/cart/add", methods=["POST"])
def add_to_cart():
    item_id = str(request.form["item_id"])
    quantity = int(request.form.get("quantity", 1))
    db = get_db()
    item = db.execute("SELECT restaurant_id FROM menu_items WHERE id = ?", (item_id,))
    item = item.fetchone()
    if not item:
        return redirect(url_for("index"))
    existing_restaurant = None
    for cart_item_id in cart():
        existing = db.execute(
            "SELECT restaurant_id FROM menu_items WHERE id = ?", (cart_item_id,)
        ).fetchone()
        if existing:
            existing_restaurant = existing["restaurant_id"]
            break
    if existing_restaurant and existing_restaurant != item["restaurant_id"]:
        session["cart"] = {}
    cart()[item_id] = cart().get(item_id, 0) + quantity
    session.modified = True
    return redirect(request.referrer or url_for("cart_page"))


@app.route("/cart/update", methods=["POST"])
def update_cart():
    item_id = str(request.form["item_id"])
    quantity = max(0, int(request.form.get("quantity", 0)))
    if quantity:
        cart()[item_id] = quantity
    else:
        cart().pop(item_id, None)
    session.modified = True
    return redirect(url_for("cart_page"))


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    session["cart"] = {}
    session.modified = True
    return redirect(url_for("cart_page"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required()
def checkout():
    db = get_db()
    if not cart():
        return redirect(url_for("cart_page"))

    lines = []
    subtotal = 0
    restaurant_id = None
    for item_id, quantity in cart().items():
        item = db.execute(
            "SELECT m.*, r.delivery_fee FROM menu_items m "
            "JOIN restaurants r ON r.id = m.restaurant_id WHERE m.id = ?",
            (item_id,),
        ).fetchone()
        if item:
            restaurant_id = item["restaurant_id"]
            line_total = item["price"] * int(quantity)
            subtotal += line_total
            lines.append((item, int(quantity), line_total))
    delivery_fee = db.execute("SELECT delivery_fee FROM restaurants WHERE id = ?", (restaurant_id,)).fetchone()[0]
    tax = round(subtotal * 0.08, 2)
    grand_total = subtotal + delivery_fee + tax

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        payment = request.form.get("payment", "Card")
        if not address:
            return render_template("checkout.html", lines=lines, subtotal=subtotal,
                                   delivery_fee=delivery_fee, tax=tax, grand_total=grand_total,
                                   error="Please enter a delivery address.")
        cursor = db.execute(
            "INSERT INTO orders (user_id,restaurant_id,total,status,address,payment_method,created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (session["user_id"], restaurant_id, grand_total, "Preparing", address, payment,
             datetime.utcnow().isoformat(timespec="minutes")),
        )
        order_id = cursor.lastrowid
        for item, quantity, line_total in lines:
            db.execute(
                "INSERT INTO order_items (order_id,item_id,name,price,quantity) VALUES (?,?,?,?,?)",
                (order_id, item["id"], item["name"], item["price"], quantity),
            )
        db.commit()
        session["cart"] = {}
        session.modified = True
        return redirect(url_for("order_detail", order_id=order_id))
    return render_template("checkout.html", lines=lines, subtotal=subtotal,
                           delivery_fee=delivery_fee, tax=tax, grand_total=grand_total)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip()
        if not name or not email or len(password) < 6:
            return render_template("register.html", error="Enter a name, valid email, and a 6-character password.")
        db = get_db()
        if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
            return render_template("register.html", error="An account with that email already exists.")
        cursor = db.execute(
            "INSERT INTO users (name,email,password,phone,role) VALUES (?,?,?,?,?)",
            (name, email, generate_password_hash(password), phone, "customer"),
        )
        db.commit()
        session.update(user_id=cursor.lastrowid, role="customer", name=name)
        return redirect(url_for("index"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not check_password_hash(user["password"], password):
            return render_template("login.html", error="Invalid email or password.")
        session.update(user_id=user["id"], role=user["role"], name=user["name"])
        if user["role"] == "admin":
            return redirect(url_for("admin_dashboard"))
        if user["role"] == "restaurant":
            return redirect(url_for("restaurant_dashboard"))
        return redirect(request.args.get("next") or url_for("index"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/orders")
@login_required()
def orders():
    db = get_db()
    customer_orders = db.execute(
        "SELECT o.*, r.name AS restaurant_name, r.image AS restaurant_image "
        "FROM orders o JOIN restaurants r ON r.id=o.restaurant_id "
        "WHERE o.user_id=? ORDER BY o.id DESC",
        (session["user_id"],),
    ).fetchall()
    return render_template("orders.html", orders=customer_orders)


@app.route("/orders/<int:order_id>")
@login_required()
def order_detail(order_id):
    db = get_db()
    order = db.execute(
        "SELECT o.*, r.name AS restaurant_name, r.image AS restaurant_image "
        "FROM orders o JOIN restaurants r ON r.id=o.restaurant_id "
        "WHERE o.id=? AND o.user_id=?",
        (order_id, session["user_id"]),
    ).fetchone()
    if not order:
        return render_template("404.html"), 404
    items = db.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall()
    return render_template("order_detail.html", order=order, items=items)


@app.route("/dashboard")
@login_required(role=["restaurant", "admin"])
def restaurant_dashboard():
    db = get_db()
    if session["role"] == "admin":
        return redirect(url_for("admin_dashboard"))
    venue_orders = db.execute(
        "SELECT o.*, u.name AS customer_name FROM orders o "
        "JOIN users u ON u.id=o.user_id ORDER BY o.id DESC LIMIT 20"
    ).fetchall()
    stats = db.execute(
        "SELECT COUNT(*) AS order_count, COALESCE(SUM(total),0) AS revenue FROM orders"
    ).fetchone()
    return render_template("restaurant_dashboard.html", orders=venue_orders, stats=stats)


@app.route("/dashboard/order/<int:order_id>/status", methods=["POST"])
@login_required(role=["restaurant", "admin"])
def update_order_status(order_id):
    status = request.form.get("status")
    if status not in ("Preparing", "Out for delivery", "Delivered", "Cancelled"):
        return redirect(request.referrer or url_for("restaurant_dashboard"))
    db = get_db()
    db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    db.commit()
    return redirect(request.referrer or url_for("restaurant_dashboard"))


@app.route("/admin")
@login_required(role="admin")
def admin_dashboard():
    db = get_db()
    stats = {
        "users": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "restaurants": db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0],
        "orders": db.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        "revenue": db.execute("SELECT COALESCE(SUM(total),0) FROM orders").fetchone()[0],
    }
    recent_orders = db.execute(
        "SELECT o.*, u.name AS customer_name, r.name AS restaurant_name "
        "FROM orders o JOIN users u ON u.id=o.user_id JOIN restaurants r ON r.id=o.restaurant_id "
        "ORDER BY o.id DESC LIMIT 10"
    ).fetchall()
    restaurants = db.execute("SELECT * FROM restaurants ORDER BY rating DESC").fetchall()
    users = db.execute("SELECT id,name,email,role FROM users ORDER BY id").fetchall()
    return render_template("admin_dashboard.html", stats=stats, recent_orders=recent_orders,
                           restaurants=restaurants, users=users)


@app.route("/api/cart/count")
def cart_count():
    return jsonify(count=sum(int(q) for q in cart().values()))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
