from flask import Blueprint, render_template, request, session, redirect, url_for, flash, send_file
from config import Config
import sqlite3
import os
from datetime import date
from utils.pdf_utils import generate_certificate_pdf

hr_bp = Blueprint('hr', __name__, url_prefix='/hr')

def get_db():
    db = sqlite3.connect(Config.DATABASE, **Config.SQLITE_ARGS)
    db.row_factory = sqlite3.Row
    return db

@hr_bp.route('/', methods=['GET', 'POST'])
def hr_page():
    if session.get('role') not in ('ADMIN', 'HR'):
        flash('Рұқсат жоқ.', 'error')
        return redirect(url_for('dashboard'))

    db = get_db()
    users = db.execute("SELECT id, full_name FROM users").fetchall()

    if request.method == 'POST':
        user_id = request.form.get('user_id')
        cert_type = request.form.get('cert_type')
        cert_date = request.form.get('cert_date', date.today().isoformat())

        if not user_id or not cert_type:
            flash('Барлық өрістерді толтырыңыз.', 'error')
            return redirect(url_for('hr.hr_page'))

        user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            db.close()
            flash('Қызметкер табылмады.', 'error')
            return redirect(url_for('hr.hr_page'))

        # QR кодтың жолын анықтау (қызметкердің бұрын жасалған QR-ы)
        qr_path = user['qr_code_path'] if user['qr_code_path'] and os.path.exists(user['qr_code_path']) else None

        # PDF атын жасау
        pdf_filename = f"certificate_{user_id}_{cert_type}_{date.today().isoformat()}.pdf"
        pdf_output = os.path.join(Config.UPLOAD_FOLDER, 'pdfs', pdf_filename)
        generate_certificate_pdf(user['full_name'], cert_type, cert_date, qr_path, pdf_output)

        # Дерекқорға жазу
        db.execute(
            "INSERT INTO certificates (user_id, cert_type, qr_code, pdf_path, issued_by, issued_date) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, cert_type, qr_path, pdf_output, session['user_id'], date.today().isoformat())
        )
        db.commit()
        db.close()

        flash('Анықтама PDF құрылды.', 'success')
        # PDF-ті автоматты жүктеу
        return send_file(pdf_output, as_attachment=True)

    db.close()
    today = date.today().isoformat()
    return render_template('hr_docs.html', users=users, today=today)