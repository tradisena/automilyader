from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'automilyader-super-secret-key'

# Menembak langsung ke database asli sesuai dengan Tab Explorer lokal Anda
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///C:/project/automilyader/data/database/database.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- Model Database Sesuai Live Viewer Anda ---
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default='admin') # Kolom level akses (admin, pemasar)
    status = db.Column(db.String(20), default='active')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash('Username atau Password salah!', 'error')
            
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    return render_template('home.html')

@app.route('/get-module/<module_name>')
@login_required
def get_module(module_name):
    if module_name == 'admin_user':
        # Mengambil semua user yang memiliki role 'admin' untuk ditampilkan di list
        admins = User.query.filter(User.role.like('%admin%')).all()
        return render_template('useradmin.html', admins=admins)
    
    modules = {
        'admin_app': 'userapp.html',
        'ai_center': 'aicenter.html',
        'wa_control': 'whatsappcenter.html',
        'tokens': 'configurasi.html'
    }
    template = modules.get(module_name)
    return render_template(template) if template else "Modul tidak ditemukan", 404

# API Tambah Admin Baru ke Tabel users
@app.route('/api/add-admin', methods=['POST'])
@login_required
def add_admin():
    if current_user.role != 'admin':
        return jsonify({'status': 'error', 'message': 'Hanya level admin/root yang bisa menambah admin baru'}), 403
        
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'status': 'error', 'message': 'Username sudah terdaftar!'}), 400
        
    hashed_password = generate_password_hash(data['password'], method='pbkdf2:sha256')
    new_admin = User(
        username=data['username'],
        password_hash=hashed_password,
        full_name=data['username'].capitalize() + " Administrator",
        role=data['role'].lower(), # menyimpan level akses (admin)
        status='active'
    )
    db.session.add(new_admin)
    db.session.commit()
    return jsonify({'status': 'success'})

# --- Proteksi Akun Awal fhamie ---
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='fhamie').first():
        hashed_pw = generate_password_hash('78191919', method='pbkdf2:sha256')
        root_user = User(
            username='fhamie', 
            password_hash=hashed_pw, 
            full_name='Fhamie Root Admin', 
            role='admin', 
            status='active'
        )
        db.session.add(root_user)
        db.session.commit()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8020, debug=True)