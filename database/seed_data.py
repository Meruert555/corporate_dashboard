import sqlite3
import os
from datetime import date, timedelta, datetime
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'corp.db')

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def clear_all_data(db):
    """Барлық кестелерді тазалау"""
    tables = ['mood_logs', 'feedbacks', 'tasks', 'certificates', 'activity_logs']
    for t in tables:
        db.execute(f"DELETE FROM {t}")
    db.execute("DELETE FROM users")
    db.commit()

def create_test_users(db):
    """8 тестілік қызметкер + 1 админ + 1 HR"""
    users = [
        ('Басты Әкімші', 'admin@corp.kz', generate_password_hash('admin123'), 'ADMIN'),
        ('Айнұр Алшерова', 'ainur@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Бекжан Мұратов', 'bekzhan@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Динара Қайратқызы', 'dinara@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Ербол Нұрланов', 'erbol@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Жанар Сәдуақасова', 'zhanar@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Қайрат Әбдірахманов', 'kairat@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Гүлмира Әлиева', 'gulmira@corp.kz', generate_password_hash('hr123'), 'HR'),
        ('Меруерт Төлегенова', 'meruert@corp.kz', generate_password_hash('staff123'), 'STAFF'),
        ('Нұржан Сапаров', 'nurzhan@corp.kz', generate_password_hash('staff123'), 'STAFF'),
    ]
    for u in users:
        db.execute("INSERT INTO users (full_name, email, password, role) VALUES (?, ?, ?, ?)", u)
    db.commit()
    print("10 қызметкер қосылды.")

def create_test_tasks(db):
    """20 түрлі тапсырма – created_at әртүрлі күндерде"""
    users = db.execute("SELECT id, role FROM users").fetchall()
    staff_ids = [u['id'] for u in users if u['role'] == 'STAFF']
    hr_id = [u['id'] for u in users if u['role'] == 'HR'][0]
    admin_id = [u['id'] for u in users if u['role'] == 'ADMIN'][0]

    tasks = [
        ('Тоқсандық қаржылық есепті дайындау', 'Барлық бөлімдерден мәлімет жинау', staff_ids[0], 'PENDING', (date.today() - timedelta(days=300)).isoformat(), (date.today() - timedelta(days=300)).isoformat()),
        ('Клиенттер базасын жаңарту', 'Ескі контактілерді тексеру', staff_ids[1], 'IN_PROGRESS', (date.today() - timedelta(days=280)).isoformat(), (date.today() - timedelta(days=280)).isoformat()),
        ('Кеңсеге кеңсе тауарларын сатып алу', 'Қағаз, қалам, картридж', staff_ids[2], 'COMPLETED', (date.today() - timedelta(days=260)).isoformat(), (date.today() - timedelta(days=260)).isoformat()),
        ('Жаңа қызметкерге оқыту өткізу', 'Ішкі жүйелермен таныстыру', staff_ids[3], 'PENDING', (date.today() - timedelta(days=240)).isoformat(), (date.today() - timedelta(days=240)).isoformat()),
        ('Маркетингтік науқан жоспарын құру', 'Әлеуметтік желі науқаны', staff_ids[4], 'IN_PROGRESS', (date.today() - timedelta(days=220)).isoformat(), (date.today() - timedelta(days=220)).isoformat()),
        ('Серверлік жабдықты жаңарту', 'Жад және процессор', staff_ids[5], 'COMPLETED', (date.today() - timedelta(days=200)).isoformat(), (date.today() - timedelta(days=200)).isoformat()),
        ('Корпоративтік сайттың жаңа дизайны', 'Бас бет және байланыс', staff_ids[6], 'COMPLETED', (date.today() - timedelta(days=180)).isoformat(), (date.today() - timedelta(days=180)).isoformat()),
        ('Қоймадағы тауарларды түгендеу', 'Барлық қорды санау', staff_ids[7], 'COMPLETED', (date.today() - timedelta(days=160)).isoformat(), (date.today() - timedelta(days=160)).isoformat()),
        ('Клиенттерге сауалнама жіберу', 'Қанағаттану деңгейін анықтау', staff_ids[0], 'COMPLETED', (date.today() - timedelta(days=140)).isoformat(), (date.today() - timedelta(days=140)).isoformat()),
        ('Жабдықтаушымен келісім жасау', 'Жаңа келісім-шарт', staff_ids[1], 'COMPLETED', (date.today() - timedelta(days=120)).isoformat(), (date.today() - timedelta(days=120)).isoformat()),
        ('Жылдық жоспарды бекіту', 'Басшылыққа презентация', staff_ids[2], 'COMPLETED', (date.today() - timedelta(days=100)).isoformat(), (date.today() - timedelta(days=100)).isoformat()),
        ('Өрт қауіпсіздігі бойынша оқыту', 'Барлық қызметкерлерге', staff_ids[3], 'COMPLETED', (date.today() - timedelta(days=90)).isoformat(), (date.today() - timedelta(days=90)).isoformat()),
        ('Айлық есепті тексеру', 'Бухгалтерияға тапсыру', staff_ids[4], 'COMPLETED', (date.today() - timedelta(days=70)).isoformat(), (date.today() - timedelta(days=70)).isoformat()),
        ('HR сауалнамасын дайындау', 'Қызметкерлерге арналған', hr_id, 'COMPLETED', (date.today() - timedelta(days=50)).isoformat(), (date.today() - timedelta(days=50)).isoformat()),
        ('Кеңсе кеңістігін қайта жоспарлау', 'Жаңа бөлмелер', admin_id, 'PENDING', (date.today() - timedelta(days=30)).isoformat(), (date.today() - timedelta(days=30)).isoformat()),
        ('Ішкі аудит жүргізу', 'Қаржылық құжаттар', staff_ids[5], 'COMPLETED', (date.today() - timedelta(days=20)).isoformat(), (date.today() - timedelta(days=20)).isoformat()),
        ('Корпоративтік мереке ұйымдастыру', 'Жаңа жылдық кеш', staff_ids[6], 'PENDING', (date.today() - timedelta(days=15)).isoformat(), (date.today() - timedelta(days=15)).isoformat()),
        ('Бағдарламалық жаңарту', 'Барлық компьютерге', staff_ids[7], 'COMPLETED', (date.today() - timedelta(days=10)).isoformat(), (date.today() - timedelta(days=10)).isoformat()),
        ('Деректерді резервтік көшірмелеу', 'Апта сайынғы', staff_ids[0], 'COMPLETED', (date.today() - timedelta(days=5)).isoformat(), (date.today() - timedelta(days=5)).isoformat()),
        ('Клиенттік қолдау жүйесін тексеру', 'Ticket жүйесі', staff_ids[1], 'COMPLETED', (date.today() - timedelta(days=2)).isoformat(), (date.today() - timedelta(days=2)).isoformat()),
    ]

    for t in tasks:
        db.execute("INSERT INTO tasks (title, description, assigned_to, status, due_date, created_at) VALUES (?, ?, ?, ?, ?, ?)", t)
    db.commit()
    print("20 тапсырма қосылды (created_at әртүрлі күндерге таратылды).")


def create_test_moods(db):
    """Соңғы 14 күнге көңіл-күй жазбалары"""
    users = db.execute("SELECT id FROM users WHERE role != 'ADMIN'").fetchall()
    moods = ['HAPPY', 'NEUTRAL', 'SAD']
    notes_list = [
        'Тамаша күн болды!', 'Барлығы жақсы.', 'Аздап шаршадым.',
        'Жақсы ұйықтадым, көңілдімін.', 'Көп жұмыс болды.',
        'Әріптестеріммен жақсы әңгімелестім.', 'Жұмыс өнімді болды.',
        'Ауа райы көңіл-күйге әсер етті.', 'Жаңа жоба қызықты.',
    ]

    for u in users:
        for i in range(14):
            d = date.today() - timedelta(days=i)
            mood = 'HAPPY'
            if i % 4 == 0:
                mood = 'SAD'
            elif i % 3 == 0:
                mood = 'NEUTRAL'
            note = notes_list[i % len(notes_list)]
            db.execute("INSERT INTO mood_logs (user_id, mood, note, log_date) VALUES (?, ?, ?, ?)",
                       (u['id'], mood, note, d.isoformat()))
    db.commit()
    print("Көңіл-күй жазбалары қосылды (9 адам × 14 күн = 126 жазба).")

def create_test_feedbacks(db):
    """8 анонимді пікір"""
    feedbacks = [
        (None, 'SUGGESTION', 'Асханада ыстық тамақ болса жақсы болар еді.'),
        (None, 'COMPLAINT', 'Кеңседегі кондиционер дұрыс салқындатпайды.'),
        (None, 'IDEA', 'Жұма сайын спорт күнін ұйымдастырсақ.'),
        (None, 'SUGGESTION', 'Кеңседе кітап алмасу бұрышын ашсақ.'),
        (None, 'COMPLAINT', 'Принтер жиі істен шығады, ауыстыру керек.'),
        (None, 'IDEA', 'Икемді жұмыс кестесін енгізу мүмкіндігін қарастырсақ.'),
        (None, 'SUGGESTION', 'Корпоративтік оқыту бағдарламасын кеңейтсе.'),
        (None, 'COMPLAINT', 'Автотұрақта орын жеткіліксіз.'),
    ]
    for fb in feedbacks:
        db.execute("INSERT INTO feedbacks (user_id, type, message, created_at, is_read) VALUES (?, ?, ?, ?, ?)",
                   (fb[0], fb[1], fb[2], datetime.now().isoformat(), 0))
    db.commit()
    print("8 анонимді пікір қосылды.")

def create_activity_logs(db):
    """Әрекеттер журналына жазбалар"""
    users = db.execute("SELECT id, full_name FROM users").fetchall()
    actions = [
        (users[0]['id'], 'Жүйеге кірді'),
        (users[1]['id'], 'Тапсырма статусын өзгертті'),
        (users[2]['id'], 'Анонимді пікір қалдырды'),
        (users[3]['id'], 'Көңіл-күй енгізді'),
        (users[0]['id'], 'Жаңа қызметкер қосты'),
        (users[4]['id'], 'Жүйеге кірді'),
        (users[5]['id'], 'Тапсырманы аяқтады'),
        (users[0]['id'], 'HR анықтамасын жасады'),
        (users[6]['id'], 'Жүйеден шықты'),
        (users[7]['id'], 'Көңіл-күй енгізді'),
    ]
    for a in actions:
        db.execute("INSERT INTO activity_logs (user_id, action, timestamp) VALUES (?, ?, ?)",
                   (a[0], a[1], datetime.now().isoformat()))
    db.commit()
    print("10 әрекет журналы қосылды.")

if __name__ == '__main__':
    db = get_db()
    clear_all_data(db)
    create_test_users(db)
    create_test_tasks(db)
    create_test_moods(db)
    create_test_feedbacks(db)
    create_activity_logs(db)
    db.close()
    print("\nБарлығы орындалды! Тестілік деректер толығымен жүктелді.")