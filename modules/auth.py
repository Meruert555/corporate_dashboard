from flask import Blueprint, request, redirect, url_for, session, render_template, flash
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3
from config import Config

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()
        if user and check_password_hash(user['password'], password):
            session.clear()
            session['user_id'] = user['id']
            session['user_name'] = user['full_name']
            session['role'] = user['role']
            flash(f'Қош келдіңіз, {user["full_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Email немесе құпиясөз қате.', 'error')
    return render_template('login.html')

from flask import make_response

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Жүйеден шықтыңыз.', 'info')
    return redirect(url_for('auth.login'))