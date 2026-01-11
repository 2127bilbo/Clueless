from flask import Flask, render_template, request, jsonify, send_file, url_for, redirect, flash
from werkzeug.utils import secure_filename
import os
import socket
from datetime import datetime

from config import Config
from models import db, Book, Page
from book_manager import BookManager
from image_processor import ImageProcessor
from ocr_engine import OCREngine
from export_handler import ExportHandler
from print_handler import PrintHandler
from translation_service import TranslationService

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize services
ocr_engine = OCREngine(
    tesseract_cmd=app.config.get('TESSERACT_CMD'),
    language=app.config.get('OCR_LANGUAGE', 'eng')
)
translation_service = TranslationService()


def get_local_ip():
    """Get local IP address for network access"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def ensure_directories():
    """Ensure required directories exist"""
    directories = [
        os.path.join(app.config['BASE_DIR'], 'database'),
        app.config['UPLOAD_FOLDER'],
        app.config['ORIGINAL_UPLOAD_FOLDER'],
        app.config['PROCESSED_UPLOAD_FOLDER'],
        app.config['EXPORT_FOLDER']
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


# Routes

@app.route('/')
def index():
    """Library view - show all books"""
    books = BookManager.get_all_books()
    return render_template('index.html', books=books)


@app.route('/create-book', methods=['GET', 'POST'])
def create_book():
    """Create new book"""
    if request.method == 'POST':
        data = request.form
        title = data.get('title', '').strip()

        # Validate required fields
        if not title:
            return jsonify({'success': False, 'error': 'Title is required'}), 400

        # Limit title length
        if len(title) > 500:
            return jsonify({'success': False, 'error': 'Title too long (max 500 characters)'}), 400

        success, result = BookManager.create_book(
            title=title,
            author=data.get('author', '').strip() or None,
            isbn=data.get('isbn', '').strip() or None,
            publication_date=data.get('publication_date', '').strip() or None,
            notes=data.get('notes', '').strip() or None
        )

        if success:
            return jsonify({'success': True, 'book_id': result.id})
        else:
            return jsonify({'success': False, 'error': result}), 400

    return render_template('create_book.html')


@app.route('/book/<int:book_id>')
def view_book(book_id):
    """View book details"""
    book = BookManager.get_book(book_id)
    if not book:
        flash('Book not found', 'error')
        return redirect(url_for('index'))

    pages = BookManager.get_book_pages(book_id, order_by='page_number')
    return render_template('view_book.html', book=book, pages=pages)


@app.route('/book/<int:book_id>/upload', methods=['GET', 'POST'])
def upload_photos(book_id):
    """Upload photos for a book"""
    book = BookManager.get_book(book_id)
    if not book:
        return jsonify({'success': False, 'error': 'Book not found'}), 404

    if request.method == 'POST':
        if 'files[]' not in request.files:
            return jsonify({'success': False, 'error': 'No files uploaded'}), 400

        files = request.files.getlist('files[]')
        uploaded_files = []

        # Create book-specific directories
        original_dir = os.path.join(app.config['ORIGINAL_UPLOAD_FOLDER'], f'book_{book_id}')
        processed_dir = os.path.join(app.config['PROCESSED_UPLOAD_FOLDER'], f'book_{book_id}')
        os.makedirs(original_dir, exist_ok=True)
        os.makedirs(processed_dir, exist_ok=True)

        for i, file in enumerate(files):
            if file and allowed_file(file.filename):
                # Save original file
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                unique_filename = f"{timestamp}_{i}_{filename}"
                original_path = os.path.join(original_dir, unique_filename)
                file.save(original_path)

                # Process image
                processed_filename = f"processed_{unique_filename}"
                processed_path = os.path.join(processed_dir, processed_filename)
                success, readability_score = ImageProcessor.process_image(original_path, processed_path)

                if success:
                    uploaded_files.append({
                        'original_path': original_path,
                        'processed_path': processed_path,
                        'filename': filename,
                        'upload_order': i,
                        'readability_score': readability_score,
                        'readability_level': ImageProcessor.get_readability_level(readability_score)
                    })

        # Store uploaded files in session (in production, use database temp table)
        # For now, return file info to client
        return jsonify({'success': True, 'files': uploaded_files})

    return render_template('upload_photos.html', book=book)


@app.route('/book/<int:book_id>/confirm-pages', methods=['GET', 'POST'])
def confirm_pages(book_id):
    """Confirm uploaded pages with readability check"""
    book = BookManager.get_book(book_id)
    if not book:
        return jsonify({'success': False, 'error': 'Book not found'}), 404

    if request.method == 'POST':
        # Receive confirmed pages data
        data = request.json
        confirmed_pages = data.get('pages', [])

        added_pages = []
        errors = []

        for page_data in confirmed_pages:
            success, result = BookManager.add_page(
                book_id=book_id,
                page_number=page_data['page_number'],
                image_path=page_data['processed_path'],
                original_image_path=page_data['original_path'],
                upload_order=page_data['upload_order'],
                readability_score=page_data['readability_score']
            )

            if success:
                added_pages.append(result.id)
            else:
                errors.append({'page_number': page_data['page_number'], 'error': result})

        if errors:
            return jsonify({'success': False, 'errors': errors}), 400

        return jsonify({'success': True, 'page_ids': added_pages})

    return render_template('confirm_pages.html', book=book)


@app.route('/book/<int:book_id>/process-ocr', methods=['POST'])
def process_ocr(book_id):
    """Process OCR for book pages"""
    book = BookManager.get_book(book_id)
    if not book:
        return jsonify({'success': False, 'error': 'Book not found'}), 404

    # Get pages that need OCR processing (status = 'confirmed')
    pages = Page.query.filter_by(book_id=book_id, status='confirmed').all()

    if not pages:
        return jsonify({'success': False, 'error': 'No pages to process'}), 400

    processed_pages = []
    errors = []

    for page in pages:
        # Extract text using OCR
        success, text, confidence = ocr_engine.extract_text(page.image_path)

        if success:
            # Update page with extracted text
            update_success, result = BookManager.update_page_text(page.id, raw_text=text)
            if update_success:
                processed_pages.append({
                    'page_id': page.id,
                    'page_number': page.page_number,
                    'confidence': confidence
                })
            else:
                errors.append({'page_id': page.id, 'error': result})
        else:
            errors.append({'page_id': page.id, 'error': 'OCR failed'})

    return jsonify({
        'success': True,
        'processed': len(processed_pages),
        'errors': errors,
        'pages': processed_pages
    })


@app.route('/book/<int:book_id>/edit')
def edit_book(book_id):
    """Edit book and pages"""
    book = BookManager.get_book(book_id)
    if not book:
        flash('Book not found', 'error')
        return redirect(url_for('index'))

    pages = BookManager.get_book_pages(book_id, order_by='page_number')
    return render_template('edit_book.html', book=book, pages=pages)


@app.route('/page/<int:page_id>/update-text', methods=['POST'])
def update_page_text(page_id):
    """Update page text"""
    data = request.json
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400

    edited_text = data.get('text')
    if edited_text is None:
        return jsonify({'success': False, 'error': 'Text field is required'}), 400

    success, result = BookManager.update_page_text(page_id, edited_text=edited_text)

    if success:
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'error': result}), 400


@app.route('/page/<int:page_id>/delete', methods=['POST'])
def delete_page(page_id):
    """Delete a page"""
    success, message = BookManager.delete_page(page_id)

    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'success': False, 'error': message}), 400


@app.route('/book/<int:book_id>/export', methods=['GET', 'POST'])
def export_book(book_id):
    """Export book to Word"""
    book = BookManager.get_book(book_id)
    if not book:
        return jsonify({'success': False, 'error': 'Book not found'}), 404

    if request.method == 'POST':
        data = request.json
        include_images = data.get('include_images', False)
        font_size = data.get('font_size', 12)

        # Generate filename
        safe_title = "".join(c for c in book.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = f"{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        output_path = os.path.join(app.config['EXPORT_FOLDER'], filename)

        # Export
        success, message = ExportHandler.export_to_word(
            book_id=book_id,
            output_path=output_path,
            include_images=include_images,
            font_size=font_size
        )

        if success:
            return jsonify({'success': True, 'filename': filename})
        else:
            return jsonify({'success': False, 'error': message}), 400

    return render_template('export.html', book=book)


@app.route('/download/<filename>')
def download_file(filename):
    """Download exported file"""
    # Prevent path traversal attacks
    filename = os.path.basename(filename)
    file_path = os.path.join(app.config['EXPORT_FOLDER'], filename)

    # Ensure the resolved path is within the export folder
    export_folder = os.path.abspath(app.config['EXPORT_FOLDER'])
    requested_path = os.path.abspath(file_path)

    if not requested_path.startswith(export_folder):
        return "Access denied", 403

    if os.path.exists(requested_path):
        return send_file(requested_path, as_attachment=True)
    else:
        return "File not found", 404


@app.route('/book/<int:book_id>/print')
def print_book(book_id):
    """Print book or selected pages"""
    book = BookManager.get_book(book_id)
    if not book:
        flash('Book not found', 'error')
        return redirect(url_for('index'))

    pages = BookManager.get_book_pages(book_id, order_by='page_number')
    return render_template('print.html', book=book, pages=pages)


@app.route('/book/<int:book_id>/print-preview', methods=['POST'])
def print_preview(book_id):
    """Generate print preview"""
    data = request.json
    page_numbers = data.get('page_numbers')  # None = all pages

    success, html = PrintHandler.generate_print_html(book_id, page_numbers)

    if success:
        return html
    else:
        return jsonify({'success': False, 'error': html}), 400


@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    """Delete a book"""
    success, message = BookManager.delete_book(book_id, app.config['UPLOAD_FOLDER'])

    if success:
        return jsonify({'success': True, 'message': message})
    else:
        return jsonify({'success': False, 'error': message}), 400


@app.route('/search')
def search():
    """Search books"""
    query = request.args.get('q', '')
    if query:
        books = BookManager.search_books(query)
    else:
        books = []

    return render_template('search_results.html', books=books, query=query)


@app.route('/settings')
def settings():
    """Application settings"""
    # Check Tesseract installation
    installed, version = ocr_engine.check_tesseract_installed()
    languages = ocr_engine.get_available_languages() if installed else []

    return render_template('settings.html',
                         tesseract_installed=installed,
                         tesseract_version=version,
                         available_languages=languages)


@app.route('/api/page/<int:page_id>')
def get_page_data(page_id):
    """Get page data as JSON"""
    page = BookManager.get_page(page_id)
    if page:
        return jsonify(page.to_dict())
    else:
        return jsonify({'error': 'Page not found'}), 404


@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """Serve uploaded files"""
    # Prevent path traversal attacks
    filename = os.path.basename(filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    # Ensure the resolved path is within the upload folder
    upload_folder = os.path.abspath(app.config['UPLOAD_FOLDER'])
    requested_path = os.path.abspath(file_path)

    if not requested_path.startswith(upload_folder):
        return "Access denied", 403

    if os.path.exists(requested_path):
        return send_file(requested_path)
    else:
        return "File not found", 404


# Initialize app
def init_app():
    """Initialize application"""
    with app.app_context():
        ensure_directories()
        db.create_all()


if __name__ == '__main__':
    init_app()

    # Display access information
    local_ip = get_local_ip()
    print("\n" + "="*60)
    print("BookDigitizer Server Started")
    print("="*60)
    print(f"\nAccess from this computer:")
    print(f"  http://localhost:{app.config['PORT']}")
    print(f"\nAccess from your phone (same network):")
    print(f"  http://{local_ip}:{app.config['PORT']}")
    print("\n" + "="*60 + "\n")

    # Run server
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
