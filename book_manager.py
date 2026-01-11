from models import db, Book, Page
from sqlalchemy.exc import IntegrityError
import os
import shutil


class BookManager:
    """Handles book and page management operations"""

    @staticmethod
    def create_book(title, author=None, isbn=None, publication_date=None, notes=None):
        """
        Create a new book
        Returns: (success: bool, book: Book or error_message: str)
        """
        try:
            book = Book(
                title=title,
                author=author,
                isbn=isbn,
                publication_date=publication_date,
                notes=notes
            )
            db.session.add(book)
            db.session.commit()
            return True, book
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def get_book(book_id):
        """Get book by ID"""
        return Book.query.get(book_id)

    @staticmethod
    def get_all_books():
        """Get all books ordered by creation date (newest first)"""
        return Book.query.order_by(Book.created_date.desc()).all()

    @staticmethod
    def update_book(book_id, **kwargs):
        """
        Update book metadata
        Returns: (success: bool, book: Book or error_message: str)
        """
        try:
            book = Book.query.get(book_id)
            if not book:
                return False, "Book not found"

            for key, value in kwargs.items():
                if hasattr(book, key):
                    setattr(book, key, value)

            db.session.commit()
            return True, book
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def delete_book(book_id, upload_folder):
        """
        Delete book and associated files
        Returns: (success: bool, message: str)
        """
        try:
            book = Book.query.get(book_id)
            if not book:
                return False, "Book not found"

            # Delete associated files
            original_folder = os.path.join(upload_folder, 'original', f'book_{book_id}')
            processed_folder = os.path.join(upload_folder, 'processed', f'book_{book_id}')

            if os.path.exists(original_folder):
                shutil.rmtree(original_folder)
            if os.path.exists(processed_folder):
                shutil.rmtree(processed_folder)

            # Delete from database (cascade will delete pages)
            db.session.delete(book)
            db.session.commit()

            return True, "Book deleted successfully"
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def add_page(book_id, page_number, image_path, original_image_path,
                 upload_order, readability_score):
        """
        Add a page to a book
        Returns: (success: bool, page: Page or error_message: str)
        """
        try:
            page = Page(
                book_id=book_id,
                page_number=page_number,
                image_path=image_path,
                original_image_path=original_image_path,
                upload_order=upload_order,
                readability_score=readability_score,
                status='confirmed'
            )
            db.session.add(page)
            db.session.commit()

            # Update book's total pages
            BookManager._update_total_pages(book_id)

            return True, page
        except IntegrityError:
            db.session.rollback()
            return False, f"Page {page_number} already exists in this book"
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def get_page(page_id):
        """Get page by ID"""
        return Page.query.get(page_id)

    @staticmethod
    def get_book_pages(book_id, order_by='page_number'):
        """
        Get all pages for a book
        Args:
            book_id: Book ID
            order_by: 'page_number' or 'upload_order'
        """
        query = Page.query.filter_by(book_id=book_id)
        if order_by == 'page_number':
            return query.order_by(Page.page_number).all()
        else:
            return query.order_by(Page.upload_order).all()

    @staticmethod
    def update_page_text(page_id, raw_text=None, edited_text=None):
        """
        Update page text content
        Returns: (success: bool, page: Page or error_message: str)
        """
        try:
            page = Page.query.get(page_id)
            if not page:
                return False, "Page not found"

            if raw_text is not None:
                page.raw_text = raw_text
                page.status = 'processed'

            if edited_text is not None:
                page.edited_text = edited_text
                page.status = 'edited'

            db.session.commit()
            return True, page
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def delete_page(page_id):
        """
        Delete a page
        Returns: (success: bool, message: str)
        """
        try:
            page = Page.query.get(page_id)
            if not page:
                return False, "Page not found"

            book_id = page.book_id

            # Delete image files
            if os.path.exists(page.image_path):
                os.remove(page.image_path)
            if page.original_image_path and os.path.exists(page.original_image_path):
                os.remove(page.original_image_path)

            db.session.delete(page)
            db.session.commit()

            # Update book's total pages
            BookManager._update_total_pages(book_id)

            return True, "Page deleted successfully"
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def reorder_page(page_id, new_page_number):
        """
        Change a page's page number
        Returns: (success: bool, message: str)
        """
        try:
            page = Page.query.get(page_id)
            if not page:
                return False, "Page not found"

            page.page_number = new_page_number
            db.session.commit()
            return True, "Page reordered successfully"
        except IntegrityError:
            db.session.rollback()
            return False, f"Page number {new_page_number} already exists"
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def _update_total_pages(book_id):
        """Update book's total page count"""
        try:
            book = Book.query.get(book_id)
            if book:
                book.total_pages = Page.query.filter_by(book_id=book_id).count()
                db.session.commit()
        except Exception as e:
            print(f"Error updating total pages: {e}")
            db.session.rollback()

    @staticmethod
    def get_page_by_number(book_id, page_number):
        """Get a specific page by its number"""
        return Page.query.filter_by(book_id=book_id, page_number=page_number).first()

    @staticmethod
    def search_books(query):
        """
        Search books by title or author
        Returns: List of matching books
        """
        search = f"%{query}%"
        return Book.query.filter(
            db.or_(
                Book.title.like(search),
                Book.author.like(search)
            )
        ).order_by(Book.created_date.desc()).all()
