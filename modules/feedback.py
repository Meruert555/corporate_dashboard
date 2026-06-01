from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from config import Config
import sqlite3
from datetime import datetime

feedback_bp = Blueprint('feedback', __name__, url_prefix='/feedback')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@feedback_bp.route('/', methods=['GET', 'POST'])
def feedback_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db = get_db()
    role = session.get('role')
    user_id = session['user_id']

    if request.method == 'POST':
        fb_type = request.form.get('type')
        message = request.form.get('message')
        is_anonymous = request.form.get('anonymous') == 'on'  # checkbox берсе

        if not message or not fb_type:
            flash('Пікір түрі мен мәтінін толтырыңыз.', 'error')
            return redirect(url_for('feedback.feedback_page'))

        user_id_db = None if is_anonymous else user_id
        db.execute(
            "INSERT INTO feedbacks (user_id, type, message, created_at) VALUES (?, ?, ?, ?)",
            (user_id_db, fb_type, message, datetime.now())
        )
        db.commit()
        flash('Пікіріңіз жіберілді. Рақмет!', 'success')
        return redirect(url_for('feedback.feedback_page'))

    # GET: Admin/HR үшін барлық пікірлер, Staff үшін тек форма
    if role in ('ADMIN', 'HR'):
        feedbacks = db.execute(
            "SELECT id, user_id, type, message, is_read, created_at FROM feedbacks ORDER BY created_at DESC"
        ).fetchall()
        db.close()
        return render_template('feedback_admin.html', feedbacks=feedbacks)
    else:
        db.close()
        return render_template('feedback_staff.html')