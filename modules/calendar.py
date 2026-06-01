from flask import Blueprint, render_template, request, session, redirect, url_for
from config import Config
import sqlite3
from datetime import date, timedelta
import calendar

cal_bp = Blueprint('calendar', __name__, url_prefix='/calendar')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@cal_bp.route('/')
def calendar_view():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    today = date.today()
    year = request.args.get('year', today.year, type=int)
    month = request.args.get('month', today.month, type=int)

    db = get_db()
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])

    role = session.get('role')
    user_id = session['user_id']

    # Егер Staff болса, тек өзіне тағайындалған тапсырмаларды аламыз
    if role == 'STAFF':
        tasks = db.execute("""
            SELECT * FROM tasks 
            WHERE due_date BETWEEN ? AND ? AND assigned_to = ?
            ORDER BY due_date
        """, (first_day.isoformat(), last_day.isoformat(), user_id)).fetchall()
    else:
        tasks = db.execute("""
            SELECT * FROM tasks 
            WHERE due_date BETWEEN ? AND ?
            ORDER BY due_date
        """, (first_day.isoformat(), last_day.isoformat())).fetchall()
    db.close()

    cal = calendar.Calendar(firstweekday=0)
    month_days = cal.monthdayscalendar(year, month)

    return render_template('calendar.html',
                           year=year, month=month,
                           month_days=month_days,
                           tasks=tasks,
                           today=today)