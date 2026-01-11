from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
from book_manager import BookManager


class ExportHandler:
    """Handles export functionality to Word documents"""

    @staticmethod
    def export_to_word(book_id, output_path, include_images=False,
                       font_size=12, include_page_numbers=True):
        """
        Export book to Word document
        Args:
            book_id: Book ID to export
            output_path: Path to save .docx file
            include_images: Whether to include original images
            font_size: Base font size for text
            include_page_numbers: Whether to include page number headers
        Returns: (success: bool, message: str)
        """
        try:
            # Get book and pages
            book = BookManager.get_book(book_id)
            if not book:
                return False, "Book not found"

            pages = BookManager.get_book_pages(book_id, order_by='page_number')
            if not pages:
                return False, "No pages found in book"

            # Create document
            doc = Document()

            # Set document properties
            core_properties = doc.core_properties
            core_properties.title = book.title
            core_properties.author = book.author or "Unknown"
            if book.notes:
                core_properties.comments = book.notes

            # Add title page
            title = doc.add_heading(book.title, 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER

            if book.author:
                author = doc.add_paragraph(f"by {book.author}")
                author.alignment = WD_ALIGN_PARAGRAPH.CENTER
                author_format = author.runs[0]
                author_format.font.size = Pt(14)

            doc.add_paragraph()  # Spacing

            if book.publication_date:
                pub_date = doc.add_paragraph(f"Published: {book.publication_date}")
                pub_date.alignment = WD_ALIGN_PARAGRAPH.CENTER

            if book.isbn:
                isbn = doc.add_paragraph(f"ISBN: {book.isbn}")
                isbn.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Add page break after title page
            doc.add_page_break()

            # Add each page
            for page in pages:
                # Add page number header if requested
                if include_page_numbers:
                    page_header = doc.add_heading(f"Page {page.page_number}", level=2)

                # Add image if requested and exists
                if include_images and page.original_image_path:
                    if os.path.exists(page.original_image_path):
                        try:
                            doc.add_picture(page.original_image_path, width=Inches(6))
                        except Exception as e:
                            print(f"Could not add image for page {page.page_number}: {e}")

                # Add text (prefer edited text over raw text)
                text_content = page.edited_text if page.edited_text else page.raw_text

                if text_content:
                    # Split into paragraphs
                    paragraphs = text_content.split('\n\n')
                    for para_text in paragraphs:
                        if para_text.strip():
                            p = doc.add_paragraph(para_text.strip())
                            # Set font size
                            for run in p.runs:
                                run.font.size = Pt(font_size)
                else:
                    # No text available
                    p = doc.add_paragraph("[No text extracted for this page]")
                    p.runs[0].italic = True

                # Add page break after each page (except last)
                if page != pages[-1]:
                    doc.add_page_break()

            # Save document
            doc.save(output_path)

            return True, f"Exported successfully to {output_path}"

        except Exception as e:
            return False, f"Error exporting to Word: {str(e)}"

    @staticmethod
    def export_pages_to_word(page_ids, output_path, include_images=False, font_size=12):
        """
        Export selected pages to Word document
        Args:
            page_ids: List of page IDs to export
            output_path: Path to save .docx file
            include_images: Whether to include original images
            font_size: Base font size for text
        Returns: (success: bool, message: str)
        """
        try:
            if not page_ids:
                return False, "No pages selected"

            # Create document
            doc = Document()

            # Get pages
            pages = [BookManager.get_page(pid) for pid in page_ids]
            pages = [p for p in pages if p]  # Filter out None values

            if not pages:
                return False, "No valid pages found"

            # Sort by page number
            pages.sort(key=lambda p: p.page_number)

            # Get book info from first page
            book = BookManager.get_book(pages[0].book_id)
            if book:
                doc.core_properties.title = f"{book.title} - Selected Pages"
                doc.core_properties.author = book.author or "Unknown"

            # Add each page
            for page in pages:
                # Add page number header
                page_header = doc.add_heading(f"Page {page.page_number}", level=2)

                # Add image if requested
                if include_images and page.original_image_path:
                    if os.path.exists(page.original_image_path):
                        try:
                            doc.add_picture(page.original_image_path, width=Inches(6))
                        except Exception as e:
                            print(f"Could not add image for page {page.page_number}: {e}")

                # Add text
                text_content = page.edited_text if page.edited_text else page.raw_text

                if text_content:
                    paragraphs = text_content.split('\n\n')
                    for para_text in paragraphs:
                        if para_text.strip():
                            p = doc.add_paragraph(para_text.strip())
                            for run in p.runs:
                                run.font.size = Pt(font_size)
                else:
                    p = doc.add_paragraph("[No text extracted for this page]")
                    p.runs[0].italic = True

                # Add page break after each page (except last)
                if page != pages[-1]:
                    doc.add_page_break()

            # Save document
            doc.save(output_path)

            return True, f"Exported {len(pages)} pages successfully"

        except Exception as e:
            return False, f"Error exporting pages: {str(e)}"
