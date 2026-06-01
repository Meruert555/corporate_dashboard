from flask import Flask, render_template, session, redirect, url_for, flash
from config import Config
import sqlite3
import os
from datetime import date, timedelta

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

# Дерекқорды бір рет инициализациялаймыз (кестелер, админ)
def init_db():
    db_path = Config.DATABASE
    schema_path = os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')
    if not os.path.exists(db_path):
        # check_same_thread осы жерде маңызды емес, бір рет қана
        conn = sqlite3.connect(db_path)
        with open(schema_path, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.close()
        print("Дерекқор жаңадан құрылды.")
        from database.seed import seed_admin
        conn = sqlite3.connect(db_path)
        seed_admin(conn)
        conn.close()

init_db()

def get_db():
    """Әр сұрауға жаңа байланыс, көп ағынға рұқсат"""
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

# Blueprint-терді тіркеу
from modules.auth import auth_bp
app.register_blueprint(auth_bp)

from modules.mood import mood_bp
app.register_blueprint(mood_bp)

from modules.users import users_bp
app.register_blueprint(users_bp)

from modules.feedback import feedback_bp
app.register_blueprint(feedback_bp)

from modules.tasks import tasks_bp
app.register_blueprint(tasks_bp)

from modules.hr_docs import hr_bp
app.register_blueprint(hr_bp)

from modules.calendar import cal_bp
from modules.profile import prof_bp

app.register_blueprint(cal_bp)
app.register_blueprint(prof_bp)

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('auth.login'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db = get_db()
    today = date.today().isoformat()

    # Overdue тапсырмаларды автоматты белгілеу
    db.execute("UPDATE tasks SET status = 'OVERDUE' WHERE status != 'COMPLETED' AND due_date < ?", (today,))
    db.commit()

    role = session.get('role')

    # ==================== ADMIN және HR ====================
    if role in ('ADMIN', 'HR'):
        happy = db.execute("SELECT COUNT(*) FROM mood_logs WHERE log_date = ? AND mood = 'HAPPY'", (today,)).fetchone()[0]
        neutral = db.execute("SELECT COUNT(*) FROM mood_logs WHERE log_date = ? AND mood = 'NEUTRAL'", (today,)).fetchone()[0]
        sad = db.execute("SELECT COUNT(*) FROM mood_logs WHERE log_date = ? AND mood = 'SAD'", (today,)).fetchone()[0]
        total = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]

        # Smart hints
        hints = []
        three_days_ago = (date.today() - timedelta(days=3)).isoformat()
        pending_tasks = db.execute(
            "SELECT id, title FROM tasks WHERE status = 'PENDING' AND created_at <= ?",
            (three_days_ago,)
        ).fetchall()
        for t in pending_tasks:
            hints.append(f"Тапсырма #{t['id']} ({t['title']}) 3 күннен бері орындалмай тұр.")

        two_days_ago = (date.today() - timedelta(days=2)).isoformat()
        sad_users = db.execute("""
            SELECT u.full_name FROM mood_logs m
            JOIN users u ON m.user_id = u.id
            WHERE m.mood = 'SAD' AND m.log_date >= ?
            GROUP BY m.user_id HAVING COUNT(*) >= 2
        """, (two_days_ago,)).fetchall()
        for u in sad_users:
            hints.append(f"{u['full_name']} қатарынан 2+ күн төмен көңіл-күйде.")

        overdue_count = db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'OVERDUE'").fetchone()[0]
        if overdue_count > 5:
            hints.append(f"Мерзімі өткен тапсырмалар саны: {overdue_count}. Жүктеме тым жоғары!")

        # Есептерге қажетті мәліметтер
        task_done = db.execute("SELECT COUNT(*) FROM tasks WHERE status='COMPLETED'").fetchone()[0]
        task_in_progress = db.execute("SELECT COUNT(*) FROM tasks WHERE status='IN_PROGRESS'").fetchone()[0]
        task_pending_count = db.execute("SELECT COUNT(*) FROM tasks WHERE status='PENDING'").fetchone()[0]
        task_overdue = db.execute("SELECT COUNT(*) FROM tasks WHERE status='OVERDUE'").fetchone()[0]

        # Соңғы 7 күндегі көңіл-күй
        mood_dates = []
        happy_counts = []
        neutral_counts = []
        sad_counts = []
        for i in range(6, -1, -1):
            d = (date.today() - timedelta(days=i)).isoformat()
            mood_dates.append(d)
            happy_counts.append(db.execute("SELECT COUNT(*) FROM mood_logs WHERE log_date=? AND mood='HAPPY'", (d,)).fetchone()[0])
            neutral_counts.append(db.execute("SELECT COUNT(*) FROM mood_logs WHERE log_date=? AND mood='NEUTRAL'", (d,)).fetchone()[0])
            sad_counts.append(db.execute("SELECT COUNT(*) FROM mood_logs WHERE log_date=? AND mood='SAD'", (d,)).fetchone()[0])

        # Соңғы 10 әрекет
        recent_logs = db.execute("""
            SELECT a.*, u.full_name FROM activity_logs a
            JOIN users u ON a.user_id = u.id
            ORDER BY a.timestamp DESC LIMIT 10
        """).fetchall()

        db.close()
        mood_data = {'happy': happy, 'neutral': neutral, 'sad': sad, 'total': total}
        return render_template('dashboard_admin.html', mood=mood_data, hints=hints,
                               task_done=task_done, task_in_progress=task_in_progress,
                               task_pending=task_pending_count, task_overdue=task_overdue,
                               mood_dates=mood_dates, happy_counts=happy_counts,
                               neutral_counts=neutral_counts, sad_counts=sad_counts,
                               recent_logs=recent_logs)

    # ==================== STAFF ====================
    # (тек қызметкер рөлі қалды)
    my_mood_row = db.execute(
        "SELECT mood FROM mood_logs WHERE user_id = ? AND log_date = ?",
        (session['user_id'], today)
    ).fetchone()
    my_mood = my_mood_row['mood'] if my_mood_row else None

    task_total = db.execute("SELECT COUNT(*) FROM tasks WHERE assigned_to = ?", (session['user_id'],)).fetchone()[0]
    task_completed = db.execute("SELECT COUNT(*) FROM tasks WHERE assigned_to = ? AND status = 'COMPLETED'", (session['user_id'],)).fetchone()[0]
    task_pending = db.execute("SELECT COUNT(*) FROM tasks WHERE assigned_to = ? AND status IN ('PENDING', 'IN_PROGRESS')", (session['user_id'],)).fetchone()[0]

    three_days_later = (date.today() + timedelta(days=3)).isoformat()
    due_soon = db.execute(
        "SELECT COUNT(*) FROM tasks WHERE assigned_to = ? AND status != 'COMPLETED' AND due_date BETWEEN ? AND ?",
        (session['user_id'], today, three_days_later)
    ).fetchone()[0]

    recent_tasks = db.execute(
        "SELECT * FROM tasks WHERE assigned_to = ? ORDER BY created_at DESC LIMIT 5",
        (session['user_id'],)
    ).fetchall()

    qr_exists = db.execute("SELECT qr_code_path FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    qr_code = qr_exists['qr_code_path'] if qr_exists else None

    db.close()
    return render_template('dashboard_staff.html',
                           my_mood=my_mood,
                           task_stats={
                               'total': task_total,
                               'completed': task_completed,
                               'pending': task_pending,
                               'due_soon': due_soon
                           },
                           recent_tasks=recent_tasks,
                           qr_code=qr_code)


@app.route('/heatmap')
def heatmap_view():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return render_template('heatmap.html')

if __name__ == '__main__':
    app.run(debug=True)