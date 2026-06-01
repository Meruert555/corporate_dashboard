from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify
from config import Config
import sqlite3
from datetime import date, datetime, timedelta

tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@tasks_bp.route('/')
def task_list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db = get_db()
    role = session.get('role')
    user_id = session['user_id']

    if role in ('ADMIN', 'HR'):
        users_data = db.execute("SELECT id, full_name FROM users WHERE role != 'ADMIN'").fetchall()
        tasks = db.execute("""
            SELECT t.*, u.full_name as assignee_name 
            FROM tasks t LEFT JOIN users u ON t.assigned_to = u.id
            ORDER BY t.created_at DESC
        """).fetchall()
        db.close()
        return render_template('tasks_admin.html', tasks=tasks, users_data=users_data)
    else:
        tasks = db.execute("""
            SELECT * FROM tasks WHERE assigned_to = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()
        db.close()
        return render_template('tasks_staff.html', tasks=tasks)

@tasks_bp.route('/add', methods=['POST'])
def add_task():
    if session.get('role') != 'ADMIN':
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('tasks.task_list'))

    title = request.form.get('title')
    description = request.form.get('description', '')
    assigned_to = request.form.get('assigned_to')
    due_date = request.form.get('due_date')

    if not title:
        flash('Тапсырма атауы міндетті.', 'error')
        return redirect(url_for('tasks.task_list'))

    db = get_db()
    db.execute(
        "INSERT INTO tasks (title, description, assigned_to, due_date, created_at) VALUES (?, ?, ?, ?, ?)",
        (title, description, assigned_to if assigned_to else None, due_date, datetime.now())
    )
    db.commit()
    db.close()
    flash('Тапсырма қосылды.', 'success')
    return redirect(url_for('tasks.task_list'))

@tasks_bp.route('/update-status', methods=['POST'])
def update_status():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    task_id = request.form.get('task_id')
    new_status = request.form.get('status')
    allowed_statuses = ['PENDING', 'IN_PROGRESS', 'COMPLETED']
    if new_status not in allowed_statuses:
        flash('Қате статус.', 'error')
        return redirect(url_for('tasks.task_list'))

    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        db.close()
        flash('Тапсырма табылмады.', 'error')
        return redirect(url_for('tasks.task_list'))

    if session.get('role') != 'ADMIN' and task['assigned_to'] != session['user_id']:
        db.close()
        flash('Бұл тапсырманы өзгертуге рұқсат жоқ.', 'error')
        return redirect(url_for('tasks.task_list'))

    db.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))
    db.commit()
    db.close()
    flash('Статус жаңартылды.', 'success')
    return redirect(url_for('tasks.task_list'))

@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    if session.get('role') != 'ADMIN':
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('tasks.task_list'))

    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    db.close()
    flash('Тапсырма жойылды.', 'info')
    return redirect(url_for('tasks.task_list'))

@tasks_bp.route('/api/heatmap')
def heatmap_data():
    if 'user_id' not in session:
        return jsonify({})
    db = get_db()
    start_date = (date.today() - timedelta(days=365)).isoformat()
    rows = db.execute("""
        SELECT DATE(created_at) as day, COUNT(*) as count
        FROM tasks
        WHERE created_at >= ?
        GROUP BY day
        ORDER BY day
    """, (start_date,)).fetchall()
    db.close()
    data = {}
    for r in rows:
        data[r['day']] = r['count']
    return jsonify(data)