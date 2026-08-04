import os
import sqlite3
import hashlib
import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)

# FLAW 1: Hardcoded credentials
ADMIN_PASSWORD = "SuperSecret123!"
API_KEY = "sk-1234567890abcdef"

# FLAW 2: Weak hashing (MD5)
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

# FLAW 3: SQL Injection
def get_user(username):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}'"
    c.execute(query)
    result = c.fetchone()
    conn.close()
    return result

# FLAW 4: Command Injection
def ping_host(host):
    result = subprocess.check_output(f"ping -c 4 {host}", shell=True)
    return result.decode()

# FLAW 5: eval() – arbitrary code execution
def calculate(expression):
    return eval(expression)

@app.route('/')
def home():
    return "Welcome to the Vulnerable App!"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed = hash_password(password)
        if username == 'admin' and password == ADMIN_PASSWORD:
            return "Login successful!"
        user = get_user(username)
        if user and user[2] == hashed:
            return f"Welcome {username}!"
        return "Invalid credentials"
    return '''
        <form method="post">
            Username: <input type="text" name="username"><br>
            Password: <input type="password" name="password"><br>
            <input type="submit" value="Login">
        </form>
    '''

@app.route('/ping', methods=['GET'])
def ping():
    host = request.args.get('host', 'localhost')
    output = ping_host(host)
    return f"<pre>{output}</pre>"

@app.route('/calc', methods=['GET'])
def calc():
    expr = request.args.get('expr', '1+1')
    result = calculate(expr)
    return f"Result: {result}"

if __name__ == '__main__':
    app.run(debug=True)
