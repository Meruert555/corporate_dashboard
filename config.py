import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'supersecretkey123!'
    DATABASE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'database', 'corp.db')
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024 

    SQLITE_ARGS = {'check_same_thread': False}