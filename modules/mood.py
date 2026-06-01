from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify
from config import Config
import sqlite3
from datetime import date, datetime, timedelta

mood_bp = Blueprint('mood', __name__, url_prefix='/mood')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@mood_bp.route('/', methods=['GET', 'POST'])
def mood_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db = get_db()
    role = session.get('role')
    user_id = session['user_id']
    today = date.today().isoformat()

    if request.method == 'POST':
        # Рұқсат: тек STAFF (немесе ADMIN/HR өзі үшін)
        mood = request.form.get('mood')
        note = request.form.get('note', '')
        if mood not in ('HAPPY', 'NEUTRAL', 'SAD'):
            flash('Көңіл-күйді таңдаңыз.', 'error')
            return redirect(url_for('mood.mood_page'))

        # Бүгін бұрыннан бар ма?
        existing = db.execute(
            "SELECT id FROM mood_logs WHERE user_id = ? AND log_date = ?",
            (user_id, today)
        ).fetchone()

        if existing:
            db.execute(
                "UPDATE mood_logs SET mood = ?, note = ? WHERE id = ?",
                (mood, note, existing['id'])
            )
            msg = 'Көңіл-күй жаңартылды.'
        else:
            db.execute(
                "INSERT INTO mood_logs (user_id, mood, note, log_date) VALUES (?, ?, ?, ?)",
                (user_id, mood, note, today)
            )
            msg = 'Көңіл-күй сақталды.'

        # Қолданушының соңғы mood-ын users кестесіне жазу (мәлімет үшін)
        db.execute("UPDATE users SET mood = ? WHERE id = ?", (mood, user_id))
        db.commit()
        flash(msg, 'success')
        return redirect(url_for('mood.mood_page'))

    # GET сұрау: статистика немесе форма
    if role in ('ADMIN', 'HR'):
        # Бүгінгі барлық қолданушылардың mood-ы
        today_stats = db.execute("""
            SELECT u.full_name, u.role, COALESCE(m.mood, 'NONE') as mood, m.note
            FROM users u
            LEFT JOIN mood_logs m ON u.id = m.user_id AND m.log_date = ?
            ORDER BY u.role, u.full_name
        """, (today,)).fetchall()

        # Жалпы сандар
        happy = sum(1 for r in today_stats if r['mood'] == 'HAPPY')
        neutral = sum(1 for r in today_stats if r['mood'] == 'NEUTRAL')
        sad = sum(1 for r in today_stats if r['mood'] == 'SAD')
        none = sum(1 for r in today_stats if r['mood'] == 'NONE')

        # Smart Hint: қатарынан 2+ күн SAD
        two_days_ago = (date.today() - timedelta(days=2)).isoformat()
        sad_users = db.execute("""
            SELECT u.full_name FROM mood_logs m
            JOIN users u ON m.user_id = u.id
            WHERE m.mood = 'SAD' AND m.log_date >= ?
            GROUP BY m.user_id
            HAVING COUNT(*) >= 2
        """, (two_days_ago,)).fetchall()
        hints = [f"{u['full_name']} қатарынан 2+ күн SAD" for u in sad_users]

        db.close()
        return render_template('mood_admin.html',
                               stats=today_stats,
                               happy=happy, neutral=neutral, sad=sad, none=none,
                               hints=hints)
    else:
        # STAFF үшін өзінің бүгінгі жазбасы
        my_mood = db.execute(
            "SELECT mood, note FROM mood_logs WHERE user_id = ? AND log_date = ?",
            (user_id, today)
        ).fetchone()
        db.close()
        return render_template('mood_staff.html', my_mood=my_mood)