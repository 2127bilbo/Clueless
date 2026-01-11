import os
import secrets

class Config:
    """Application configuration for cloud deployment"""

    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    # Database - Use PostgreSQL on Render, SQLite for local dev
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL:
        # Render provides PostgreSQL URL, but SQLAlchemy needs postgresql:// not postgres://
        if DATABASE_URL.startswith('postgres://'):
            DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        # Fallback to SQLite for local development
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "database", "bookdigitizer.db")}'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload settings
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    ORIGINAL_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, 'original')
    PROCESSED_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, 'processed')
    EXPORT_FOLDER = os.path.join(BASE_DIR, 'exports')

    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

    # OCR settings
    # Tesseract will be installed via apt buildpack on Render
    TESSERACT_CMD = os.environ.get('TESSERACT_CMD', 'tesseract')  # Use system tesseract
    OCR_LANGUAGE = os.environ.get('OCR_LANGUAGE', 'eng')

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        SECRET_KEY = secrets.token_hex(32)
        print("WARNING: No SECRET_KEY environment variable set. Using a randomly generated key.")
        print("Set SECRET_KEY environment variable for production use.")

    # Server settings
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
