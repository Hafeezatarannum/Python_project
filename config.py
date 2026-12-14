import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dna_automata_toc_capstone_key_2026'
    DATABASE = os.path.join(BASE_DIR, 'dna_capstone.db')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    SAMPLE_DIR = os.path.join(BASE_DIR, 'sample_data')

os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.SAMPLE_DIR, exist_ok=True)
