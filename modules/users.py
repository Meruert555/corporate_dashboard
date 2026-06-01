from flask import Blueprint, render_template, request, session, redirect, url_for, flash, send_file
from config import Config
import sqlite3
import os
from werkzeug.security import generate_password_hash
from utils.qr_utils import generate_qr

users_bp = Blueprint('users', __name__, url_prefix='/users')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@users_bp.route('/', methods=['GET'])
def user_list():
    if session.get('role') not in ('ADMIN', 'HR'):
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('dashboard'))

    db = get_db()
    users = db.execute("SELECT id, full_name, email, role, mood, qr_code_path FROM users ORDER BY role, full_name").fetchall()
    db.close()
    return render_template('users.html', users=users)

@users_bp.route('/add', methods=['POST'])
def add_user():
    if session.get('role') != 'ADMIN':
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('users.user_list'))

    full_name = request.form.get('full_name')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role')

    if not all([full_name, email, password, role]):
        flash('Барлық өрістерді толтырыңыз.', 'error')
        return redirect(url_for('users.user_list'))

    db = get_db()
    try:
        hashed_pw = generate_password_hash(password)
        cur = db.execute(
            "INSERT INTO users (full_name, email, password, role) VALUES (?, ?, ?, ?)",
            (full_name, email, hashed_pw, role)
        )
        user_id = cur.lastrowid

        # QR код генерациясы
        qr_data = f"USER_ID:{user_id}|NAME:{full_name}|ROLE:{role}"
        qr_filename = f"user_{user_id}.png"
        qr_path = os.path.join(Config.UPLOAD_FOLDER, 'qrcodes', qr_filename)
        generate_qr(qr_data, qr_path)

        # qr_code_path сақтау
        db.execute("UPDATE users SET qr_code_path = ? WHERE id = ?", (qr_path, user_id))
        db.commit()
        flash(f'{full_name} қызметкері қосылды.', 'success')
    except sqlite3.IntegrityError:
        flash('Бұл email бұрыннан тіркелген.', 'error')
    finally:
        db.close()
    return redirect(url_for('users.user_list'))

@users_bp.route('/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if session.get('role') != 'ADMIN':
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('users.user_list'))

    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    db.close()

    # QR файлын өшіру (бар болса)
    qr_file = os.path.join(Config.UPLOAD_FOLDER, 'qrcodes', f'user_{user_id}.png')
    if os.path.exists(qr_file):
        os.remove(qr_file)

    flash('Қызметкер жойылды.', 'info')
    return redirect(url_for('users.user_list'))

@users_bp.route('/qr/<int:user_id>')
def view_qr(user_id):
    # Өз QR-ын кез келген рөл көре алады
    if session.get('role') not in ('ADMIN', 'HR') and session.get('user_id') != user_id:
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('dashboard'))

    db = get_db()
    user = db.execute("SELECT qr_code_path FROM users WHERE id = ?", (user_id,)).fetchone()
    db.close()
    if user and user['qr_code_path'] and os.path.exists(user['qr_code_path']):
        return send_file(user['qr_code_path'], mimetype='image/png')
    flash('QR коды табылмады.', 'error')
    return redirect(url_for('users.user_list'))