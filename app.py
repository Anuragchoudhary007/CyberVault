from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet
import os

app = Flask(__name__)
app.secret_key = 'super_secret_key'  # change this before submission
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cybervault.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Generate/load encryption key
if not os.path.exists("encryption.key"):
    with open("encryption.key", "wb") as f:
        f.write(Fernet.generate_key())

with open("encryption.key", "rb") as f:
    cipher = Fernet(f.read())

# ================= Database Models ==================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(200))

class Password(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    site = db.Column(db.String(150))
    username = db.Column(db.String(150))
    password_encrypted = db.Column(db.LargeBinary)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

with app.app_context():
    db.create_all()

# ================= Routes ==================
@app.route('/')
def home():
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        hashed_pwd = generate_password_hash(pwd)
        if User.query.filter_by(username=uname).first():
            flash('Username already exists!')
            return redirect(url_for('register'))
        user = User(username=uname, password=hashed_pwd)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! Please login.')
        return redirect(url_for('home'))
    return render_template('register.html')

@app.route('/login', methods=['POST'])
def login():
    uname = request.form['username']
    pwd = request.form['password']
    user = User.query.filter_by(username=uname).first()
    if user and check_password_hash(user.password, pwd):
        session['user'] = user.username
        return redirect(url_for('dashboard'))
    flash('Invalid credentials!')
    return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('home'))
    user = User.query.filter_by(username=session['user']).first()
    passwords = Password.query.filter_by(user_id=user.id).all()
    decrypted = [(p.id, p.site, p.username, cipher.decrypt(p.password_encrypted).decode()) for p in passwords]
    return render_template('dashboard.html', passwords=decrypted, username=session['user'])

@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user' not in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        site = request.form['site']
        uname = request.form['username']
        pwd = request.form['password']
        enc_pwd = cipher.encrypt(pwd.encode())
        user = User.query.filter_by(username=session['user']).first()
        new_pwd = Password(site=site, username=uname, password_encrypted=enc_pwd, user_id=user.id)
        db.session.add(new_pwd)
        db.session.commit()
        flash('Password added successfully!')
        return redirect(url_for('dashboard'))
    return render_template('add_password.html')

@app.route('/delete/<int:id>')
def delete(id):
    if 'user' not in session:
        return redirect(url_for('home'))
    record = Password.query.get(id)
    db.session.delete(record)
    db.session.commit()
    flash('Password deleted.')
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out successfully!')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
