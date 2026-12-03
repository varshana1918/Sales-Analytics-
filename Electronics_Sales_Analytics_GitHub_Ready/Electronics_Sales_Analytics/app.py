import os
import secrets
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session
from markupsafe import escape
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "")
if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing. Copy .env.example to .env and set a secret key.")


# =========================
# MYSQL CONNECTION
# =========================

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "electronics_sales"),
    )


# =========================
# LOGIN PAGE
# =========================

@app.route("/")
def home():
    return render_template("login.html")


# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        # Total sales
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS total_sales
            FROM sales
        """)
        total_sales = cursor.fetchone()["total_sales"]

        # Total orders
        cursor.execute("""
            SELECT COUNT(*) AS total_orders
            FROM sales
        """)
        total_orders = cursor.fetchone()["total_orders"]

        # Total quantity
        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0) AS total_quantity
            FROM sales
        """)
        total_quantity = cursor.fetchone()["total_quantity"]

        # Sales by category
        cursor.execute("""
            SELECT
                c.name AS category,
                COALESCE(SUM(s.total_amount), 0) AS sales
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            GROUP BY c.category_id, c.name
            ORDER BY sales DESC
        """)
        category_data = cursor.fetchall()

        for item in category_data:
            item["sales"] = float(item["sales"] or 0)

        # Sales trend
        cursor.execute("""
            SELECT
                sale_date,
                COALESCE(SUM(total_amount), 0) AS sales
            FROM sales
            GROUP BY sale_date
            ORDER BY sale_date
        """)
        sales_trend = cursor.fetchall()

        for item in sales_trend:
            if item["sale_date"]:
                item["sale_date"] = item["sale_date"].strftime("%d %b")
            item["sales"] = float(item["sales"] or 0)

        # Sales details
        cursor.execute("""
            SELECT
                s.sale_id,
                s.sale_date,
                p.product_name,
                c.name AS category,
                s.quantity,
                s.total_amount
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
        """)
        sales_data = cursor.fetchall()

        for item in sales_data:
            item["total_amount"] = float(item["total_amount"] or 0)

        return render_template(
            "dashboard.html",
            total_sales=float(total_sales or 0),
            total_orders=total_orders,
            total_quantity=total_quantity,
            category_data=category_data,
            sales_trend=sales_trend,
            sales_data=sales_data,
            username=session.get("username")
        )

    finally:
        cursor.close()
        db.close()


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT * FROM users WHERE username = %s
        """, (username,))
        user = cursor.fetchone()

    finally:
        cursor.close()
        db.close()

    if user and check_password_hash(user["password"], password):
        session.clear()
        session["username"] = user["username"]
        return redirect(url_for("dashboard"))

    return render_template(
        "login.html",
        error="Incorrect username or password!"
    )


# =========================
# REGISTER PAGE
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        db = get_db_connection()
        cursor = db.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (username, email, password)
                VALUES (%s, %s, %s)
            """, (username, email, password))
            db.commit()
            return redirect(url_for("home"))

        except mysql.connector.Error as error:
            db.rollback()
            return f"Registration failed: {error}"

        finally:
            cursor.close()
            db.close()

    return render_template("register.html")


# =========================
# FORGOT PASSWORD PAGE
# =========================

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        return render_template(
            "forget_password.html",
            error="Self-service password reset is not configured. Please contact the project administrator."
        )
    return render_template("forget_password.html")


# =========================
# ADMIN LOGIN PAGE
# =========================

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        expected_user = os.getenv("ADMIN_USERNAME", "")
        expected_password = os.getenv("ADMIN_PASSWORD", "")
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (expected_user and expected_password
                and secrets.compare_digest(username, expected_user)
                and secrets.compare_digest(password, expected_password)):
            session["admin_authenticated"] = True
            return redirect(url_for("admin_dashboard"))

        return render_template("admin.html", error="Invalid admin credentials or admin login is not configured.")

    return render_template("admin.html")


# =========================
# ADMIN DASHBOARD
# =========================

@app.route("/admin-dashboard")
def admin_dashboard():
    if not session.get("admin_authenticated"):
        return redirect(url_for("admin"))
    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        return render_template("admin_dashboard.html", users=users)
    finally:
        cursor.close()
        db.close()


# =========================
# ADD PRODUCT
# =========================

@app.route("/add-product", methods=["POST"])
def add_product():
    if "username" not in session:
        return redirect(url_for("home"))

    product_name = request.form.get("product_name", "").strip()
    category = request.form.get("category", "").strip()
    price = request.form.get("price", "").strip()

    if not product_name or not category or not price:
        return """
        <script>
            alert("Please fill all product details!");
            window.history.back();
        </script>
        """

    try:
        price_value = float(price)
        if price_value < 0:
            raise ValueError
    except ValueError:
        return """
        <script>
            alert("Please enter a valid price!");
            window.history.back();
        </script>
        """

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT category_id
            FROM categories
            WHERE name = %s
        """, (category,))
        category_data = cursor.fetchone()

        if not category_data:
            return """
            <script>
                alert("Selected category was not found!");
                window.history.back();
            </script>
            """

        cursor.execute("""
            INSERT INTO products (product_name, category_id, price)
            VALUES (%s, %s, %s)
        """, (product_name, category_data["category_id"], price_value))

        db.commit()
        return redirect(url_for("products"))

    except mysql.connector.Error as error:
        db.rollback()
        return f"""
        <script>
            alert("Product addition failed: {str(error)}");
            window.history.back();
        </script>
        """

    finally:
        cursor.close()
        db.close()


# =========================
# PRODUCTS PAGE
# =========================

@app.route("/products")
def products():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT
                p.product_id,
                p.product_name,
                c.name AS category,
                p.price
            FROM products p
            JOIN categories c ON p.category_id = c.category_id
            ORDER BY p.product_id
        """)
        products_data = cursor.fetchall()

        for product in products_data:
            product["price"] = float(product["price"] or 0)

        product_value = sum(product["price"] for product in products_data)

        return render_template(
            "Product.html",
            products=products_data,
            product_value=product_value,
            username=session.get("username")
        )

    finally:
        cursor.close()
        db.close()


# =========================
# SALES PAGE
# =========================

@app.route("/sales")
def sales():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS total_sales
            FROM sales
        """)
        total_sales = cursor.fetchone()["total_sales"]

        cursor.execute("""
            SELECT COUNT(*) AS total_orders
            FROM sales
        """)
        total_orders = cursor.fetchone()["total_orders"]

        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0) AS products_sold
            FROM sales
        """)
        products_sold = cursor.fetchone()["products_sold"]

        cursor.execute("""
            SELECT
                s.sale_id,
                s.sale_date,
                p.product_name,
                c.name AS category,
                s.quantity,
                s.total_amount
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
        """)
        sales_data = cursor.fetchall()

        for item in sales_data:
            item["total_amount"] = float(item["total_amount"] or 0)

        return render_template(
            "sales.html",
            total_sales=float(total_sales or 0),
            total_orders=total_orders,
            products_sold=products_sold,
            sales_data=sales_data,
            username=session.get("username")
        )

    finally:
        cursor.close()
        db.close()



# =========================
# PAYMENTS PAGE (ANALYTICS ONLY - NO PAYMENT PROCESSING)
# =========================

@app.route("/payments")
def payments():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        # This project currently stores transaction totals in the sales table.
        # Display them as sales/payment records without pretending to process payments.
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS total_amount,
                   COUNT(*) AS total_records,
                   COALESCE(SUM(CASE WHEN sale_date = CURDATE() THEN total_amount ELSE 0 END), 0) AS today_amount
            FROM sales
        """)
        summary = cursor.fetchone()

        cursor.execute("""
            SELECT s.sale_id AS payment_id,
                   s.sale_id AS order_id,
                   s.sale_date AS payment_date,
                   p.product_name,
                   c.name AS category,
                   s.quantity,
                   s.total_amount AS amount
            FROM sales s
            LEFT JOIN products p ON s.product_id = p.product_id
            LEFT JOIN categories c ON p.category_id = c.category_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
        """)
        payments_data = cursor.fetchall()

        for item in payments_data:
            item["amount"] = float(item["amount"] or 0)
            if item.get("payment_date"):
                item["payment_date_display"] = item["payment_date"].strftime("%d %b %Y")
            else:
                item["payment_date_display"] = "—"

        return render_template(
            "payments.html",
            payments=payments_data,
            total_records=summary["total_records"] or 0,
            total_amount=float(summary["total_amount"] or 0),
            today_amount=float(summary["today_amount"] or 0),
            username=session.get("username")
        )
    finally:
        cursor.close()
        db.close()


# =========================
# CUSTOMERS PAGE
# =========================

@app.route("/customers")
def customers():
    if "username" not in session:
        return redirect(url_for("home"))

    return render_template(
        "customers.html",
        username=session.get("username")
    )


# =========================
# REPORTS PAGE
# =========================

@app.route("/reports")
def reports():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) AS total_sales
            FROM sales
        """)
        total_sales = cursor.fetchone()["total_sales"]

        cursor.execute("""
            SELECT COUNT(*) AS total_orders
            FROM sales
        """)
        total_orders = cursor.fetchone()["total_orders"]

        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0) AS total_quantity
            FROM sales
        """)
        total_quantity = cursor.fetchone()["total_quantity"]

        cursor.execute("""
            SELECT
                c.name AS category,
                COALESCE(SUM(s.total_amount), 0) AS sales
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            GROUP BY c.category_id, c.name
            ORDER BY sales DESC
        """)
        category_data = cursor.fetchall()

        for item in category_data:
            item["sales"] = float(item["sales"] or 0)

        cursor.execute("""
            SELECT
                s.sale_id,
                s.sale_date,
                p.product_name,
                c.name AS category,
                s.quantity,
                s.total_amount
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            JOIN categories c ON p.category_id = c.category_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
        """)
        sales_data = cursor.fetchall()

        for item in sales_data:
            item["total_amount"] = float(item["total_amount"] or 0)

        return render_template(
            "reports.html",
            total_sales=float(total_sales or 0),
            total_orders=total_orders,
            total_quantity=total_quantity,
            category_data=category_data,
            sales_data=sales_data,
            username=session.get("username")
        )

    finally:
        cursor.close()
        db.close()


# =========================
# OFFERS PAGE
# =========================

@app.route("/offers")
def offers():
    if "username" not in session:
        return redirect(url_for("home"))

    return render_template(
        "offers.html",
        username=session.get("username")
    )


# =========================
# INVENTORY PAGE
# =========================

@app.route("/inventory")
def inventory():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT
                i.inventory_id,
                i.product_id,
                p.product_name,
                i.stock_quantity,
                i.minimum_stock,
                i.maximum_stock,
                i.updated_at
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            ORDER BY i.inventory_id DESC
        """)
        inventory_data = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*) AS total_products
            FROM inventory
        """)
        total_products = cursor.fetchone()["total_products"]

        cursor.execute("""
            SELECT COALESCE(SUM(stock_quantity), 0) AS total_stock
            FROM inventory
        """)
        total_stock = cursor.fetchone()["total_stock"]

        cursor.execute("""
            SELECT COUNT(*) AS low_stock
            FROM inventory
            WHERE stock_quantity > 0
              AND stock_quantity <= minimum_stock
        """)
        low_stock = cursor.fetchone()["low_stock"]

        cursor.execute("""
            SELECT COUNT(*) AS out_of_stock
            FROM inventory
            WHERE stock_quantity <= 0
        """)
        out_of_stock = cursor.fetchone()["out_of_stock"]

        return render_template(
            "inventory.html",
            inventory_data=inventory_data,
            total_products=total_products,
            total_stock=total_stock,
            low_stock=low_stock,
            out_of_stock=out_of_stock,
            username=session.get("username")
        )

    finally:
        cursor.close()
        db.close()


# =========================
# SUPPLIERS PAGE
# =========================

@app.route("/suppliers")
def suppliers():
    if "username" not in session:
        return redirect(url_for("home"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute("""
            SELECT
                supplier_id,
                supplier_name,
                contact_person,
                email,
                phone,
                address,
                products_supplied,
                status,
                created_at
            FROM suppliers
            ORDER BY supplier_id DESC
        """)
        suppliers_data = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*) AS total_suppliers
            FROM suppliers
        """)
        total_suppliers = cursor.fetchone()["total_suppliers"]

        cursor.execute("""
            SELECT COUNT(*) AS active_suppliers
            FROM suppliers
            WHERE status = 'Active'
        """)
        active_suppliers = cursor.fetchone()["active_suppliers"]

        cursor.execute("""
            SELECT COUNT(*) AS inactive_suppliers
            FROM suppliers
            WHERE status <> 'Active' OR status IS NULL
        """)
        inactive_suppliers = cursor.fetchone()["inactive_suppliers"]

        # Total products supplied across all suppliers
        cursor.execute("""
            SELECT COALESCE(SUM(products_supplied), 0) AS total_products_supplied
            FROM suppliers
        """)
        total_products_supplied = cursor.fetchone()["total_products_supplied"]

        return render_template(
            "suppliers.html",
            suppliers=suppliers_data,
            suppliers_data=suppliers_data,
            total_suppliers=total_suppliers,
            active_suppliers=active_suppliers,
            inactive_suppliers=inactive_suppliers,
            total_products_supplied=total_products_supplied,
            username=session.get("username")
        )

    finally:
        cursor.close()
        db.close()


# =========================
# ADD SUPPLIER
# =========================

@app.route("/add_supplier", methods=["POST"])
def add_supplier():
    if "username" not in session:
        return redirect(url_for("home"))

    supplier_name = request.form.get("supplier_name", "").strip()
    if not supplier_name:
        return redirect(url_for("suppliers"))

    contact_person = request.form.get("contact_person", "").strip() or None
    phone = request.form.get("phone", "").strip() or None
    email = request.form.get("email", "").strip() or None
    address = request.form.get("address", "").strip() or None
    status = request.form.get("status", "Active").strip()
    if status not in {"Active", "Inactive"}:
        status = "Active"
    try:
        products_supplied = int(request.form.get("products_supplied", "0") or 0)
        if products_supplied < 0:
            raise ValueError
    except ValueError:
        return redirect(url_for("suppliers"))

    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("""
            INSERT INTO suppliers
                (supplier_name, contact_person, email, phone, address, products_supplied, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (supplier_name, contact_person, email, phone, address, products_supplied, status))
        db.commit()
    except mysql.connector.Error:
        db.rollback()
        app.logger.exception("Could not add supplier")
    finally:
        cursor.close()
        db.close()
    return redirect(url_for("suppliers"))


# =========================
# SETTINGS PAGE
# =========================

@app.route("/settings", methods=["GET", "POST"])
def settings():
    if "username" not in session:
        return redirect(url_for("home"))

    # Store lightweight user preferences in the signed Flask session.
    preferences = session.get("app_settings", {
        "notifications_enabled": True,
        "compact_tables": False,
        "default_page": "dashboard"
    })

    if request.method == "POST":
        default_page = request.form.get("default_page", "dashboard")
        if default_page not in {"dashboard", "products", "sales", "payments"}:
            default_page = "dashboard"
        preferences = {
            "notifications_enabled": request.form.get("notifications_enabled") == "on",
            "compact_tables": request.form.get("compact_tables") == "on",
            "default_page": default_page
        }
        session["app_settings"] = preferences
        session.modified = True
        return redirect(url_for("settings", saved="1"))

    return render_template(
        "settings.html",
        username=session.get("username"),
        preferences=preferences,
        saved=request.args.get("saved") == "1"
    )


# =========================
# PROFILE PAGE
# =========================

@app.route("/profile")
def profile():
    if "username" not in session:
        return redirect(url_for("home"))

    username = escape(session.get("username", "User"))
    initial = str(username)[:1].upper() if username else "U"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Profile | Electronics Sales Analytics</title>
<style>
body{{font-family:Arial,sans-serif;background:#f5f7fb;color:#172033;margin:0;display:grid;place-items:center;min-height:100vh}}
.card{{background:white;padding:32px;border-radius:16px;box-shadow:0 8px 30px #0f172a12;width:min(420px,calc(100% - 48px));text-align:center}}
.avatar{{margin:auto;width:72px;height:72px;border-radius:50%;background:#2563eb;color:white;display:grid;place-items:center;font-size:28px;font-weight:bold}}
h1{{font-size:24px}}p{{color:#64748b}}.links{{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:24px}}
a{{padding:11px 16px;border-radius:8px;text-decoration:none;background:#2563eb;color:white}}a.secondary{{background:#e2e8f0;color:#172033}}
</style></head><body><main class="card"><div class="avatar">{initial}</div><h1>My Profile</h1><p><strong>Username:</strong> {username}</p><p>Role: Administrator</p><div class="links"><a href="/dashboard">Back to Dashboard</a><a class="secondary" href="/logout">Logout</a></div></main></body></html>'''


# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# =========================
# RUN FLASK
# =========================

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", port=int(os.getenv("PORT", "5000")))
