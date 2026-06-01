from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from config import Config
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

prof_bp = Blueprint('profile', __name__, url_prefix='/profile')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@prof_bp.route('/', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_info':
            full_name = request.form.get('full_name')
            email = request.form.get('email')
            if full_name and email:
                db.execute("UPDATE users SET full_name = ?, email = ? WHERE id = ?",
                           (full_name, email, session['user_id']))
                db.commit()
                session['user_name'] = full_name
                flash('Ақпарат жаңартылды.', 'success')
            else:
                flash('Барлық өрістерді толтырыңыз.', 'error')
        elif action == 'change_password':
            old_pw = request.form.get('old_password')
            new_pw = request.form.get('new_password')
            if check_password_hash(user['password'], old_pw):
                db.execute("UPDATE users SET password = ? WHERE id = ?",
                           (generate_password_hash(new_pw), session['user_id']))
                db.commit()
                flash('Құпиясөз өзгертілді.', 'success')
            else:
                flash('Ескі құпиясөз қате.', 'error')
        return redirect(url_for('profile.profile'))

    db.close()
    return render_template('profile.html', user=user)