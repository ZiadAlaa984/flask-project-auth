from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import re

app = Flask(__name__)
DB_NAME = "users.db"

# =========================
# DATABASE
# =========================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def get_user_by_email(email):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_user_by_id(user_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None


# =========================
# SIGNUP
# =========================
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.form
        errors = []

        if not data.get('name'):
            errors.append("Name is required")
        if not data.get('email'):
            errors.append("Email is required")
        if not data.get('password'):
            errors.append("Password is required")

        if data.get('email') and not re.match(
            r'^[\w\.-]+@[\w\.-]+\.\w+$', data['email']
        ):
            errors.append("Invalid email format")

        if get_user_by_email(data['email']):
            errors.append("Email already exists")

        if errors:
            return render_template('signup.html', errors=errors)

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (data['name'], data['email'], data['password'])
        )
        conn.commit()
        conn.close()

        return redirect(url_for('login'))

    return render_template('signup.html')


# =========================
# LOGIN
# =========================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.form
        errors = []

        if not data.get('email'):
            errors.append("Email is required")
        if not data.get('password'):
            errors.append("Password is required")

        user = get_user_by_email(data.get('email'))

        if not user:
            errors.append("Wrong email")
        elif user['password'] != data['password']:
            errors.append("Wrong password")

        if errors:
            return render_template('login.html', errors=errors)

        response = redirect(url_for('home'))
        response.set_cookie('user_id', str(user['id']))
        return response

    return render_template('login.html')


# =========================
# HOME
# =========================
@app.route('/')
def home():
    user_id = request.cookies.get('user_id')
    if not user_id:
        return redirect(url_for('login'))

    user = get_user_by_id(user_id)
    return render_template('home.html', user=user)


# =========================
# LOGOUT
# =========================
@app.route('/logout')
def logout():
    response = redirect(url_for('login'))
    response.delete_cookie('user_id')
    return response


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
