from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Book(db.Model):
    """Book model - represents a digitized book"""
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    author = db.Column(db.String(200))
    isbn = db.Column(db.String(20))
    publication_date = db.Column(db.String(50))
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    total_pages = db.Column(db.Integer, default=0)

    # Relationship
    pages = db.relationship('Page', backref='book', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        """Convert book to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'isbn': self.isbn,
            'publication_date': self.publication_date,
            'created_date': self.created_date.isoformat() if self.created_date else None,
            'notes': self.notes,
            'total_pages': self.total_pages
        }


class Page(db.Model):
    """Page model - represents a single page in a book"""
    __tablename__ = 'pages'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    page_number = db.Column(db.Integer, nullable=False)
    upload_order = db.Column(db.Integer)
    image_path = db.Column(db.String(500), nullable=False)
    original_image_path = db.Column(db.String(500))
    raw_text = db.Column(db.Text)
    edited_text = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, processed, edited
    readability_score = db.Column(db.Float)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Ensure unique page numbers per book
    __table_args__ = (db.UniqueConstraint('book_id', 'page_number', name='_book_page_uc'),)

    def to_dict(self):
        """Convert page to dictionary"""
        return {
            'id': self.id,
            'book_id': self.book_id,
            'page_number': self.page_number,
            'upload_order': self.upload_order,
            'image_path': self.image_path,
            'original_image_path': self.original_image_path,
            'raw_text': self.raw_text,
            'edited_text': self.edited_text,
            'status': self.status,
            'readability_score': self.readability_score,
            'created_date': self.created_date.isoformat() if self.created_date else None
        }


class AppSettings(db.Model):
    """Application settings storage"""
    __tablename__ = 'app_settings'

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.Text)

    @staticmethod
    def get_setting(key, default=None):
        """Get a setting value"""
        setting = AppSettings.query.filter_by(setting_key=key).first()
        return setting.setting_value if setting else default

    @staticmethod
    def set_setting(key, value):
        """Set a setting value"""
        try:
            setting = AppSettings.query.filter_by(setting_key=key).first()
            if setting:
                setting.setting_value = value
            else:
                setting = AppSettings(setting_key=key, setting_value=value)
                db.session.add(setting)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            print(f"Error setting value: {e}")
            return False
