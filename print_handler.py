from book_manager import BookManager
import os


class PrintHandler:
    """Handles print functionality and print preview generation"""

    @staticmethod
    def generate_print_html(book_id, page_numbers=None):
        """
        Generate HTML for printing
        Args:
            book_id: Book ID to print
            page_numbers: List of page numbers to print (None = all pages)
        Returns: (success: bool, html: str or error_message: str)
        """
        try:
            # Get book
            book = BookManager.get_book(book_id)
            if not book:
                return False, "Book not found"

            # Get pages
            all_pages = BookManager.get_book_pages(book_id, order_by='page_number')
            if not all_pages:
                return False, "No pages found"

            # Filter pages if specific page numbers requested
            if page_numbers:
                pages = [p for p in all_pages if p.page_number in page_numbers]
            else:
                pages = all_pages

            if not pages:
                return False, "No pages selected for printing"

            # Generate HTML
            html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Print: {book.title}</title>
    <style>
        @media print {{
            @page {{
                margin: 1in;
            }}
            .page-break {{
                page-break-after: always;
            }}
            .no-print {{
                display: none;
            }}
        }}

        body {{
            font-family: 'Georgia', serif;
            font-size: 12pt;
            line-height: 1.6;
            color: #000;
            max-width: 8.5in;
            margin: 0 auto;
            padding: 20px;
        }}

        .book-title {{
            text-align: center;
            font-size: 24pt;
            font-weight: bold;
            margin-bottom: 10px;
        }}

        .book-author {{
            text-align: center;
            font-size: 16pt;
            margin-bottom: 30px;
        }}

        .page {{
            margin-bottom: 40px;
        }}

        .page-number {{
            font-size: 14pt;
            font-weight: bold;
            margin-bottom: 15px;
            padding-bottom: 5px;
            border-bottom: 1px solid #ccc;
        }}

        .page-content {{
            text-align: justify;
            white-space: pre-wrap;
        }}

        .page-image {{
            max-width: 100%;
            margin: 15px 0;
        }}

        .controls {{
            position: fixed;
            top: 10px;
            right: 10px;
            background: white;
            padding: 15px;
            border: 1px solid #ccc;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }}

        .controls button {{
            padding: 10px 20px;
            margin: 5px;
            font-size: 14px;
            cursor: pointer;
        }}

        @media screen {{
            .controls {{
                display: block;
            }}
        }}
    </style>
</head>
<body>
    <div class="controls no-print">
        <button onclick="window.print()">Print</button>
        <button onclick="window.close()">Close</button>
    </div>

    <div class="book-title">{book.title}</div>
"""

            if book.author:
                html += f'    <div class="book-author">by {book.author}</div>\n'

            html += '\n'

            # Add each page
            for i, page in enumerate(pages):
                is_last_page = (i == len(pages) - 1)
                page_break_class = '' if is_last_page else ' page-break'

                html += f'    <div class="page{page_break_class}">\n'
                html += f'        <div class="page-number">Page {page.page_number}</div>\n'

                # Add text content
                text_content = page.edited_text if page.edited_text else page.raw_text
                if text_content:
                    # Escape HTML
                    text_content = text_content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    html += f'        <div class="page-content">{text_content}</div>\n'
                else:
                    html += '        <div class="page-content"><em>[No text extracted for this page]</em></div>\n'

                html += '    </div>\n\n'

            html += """
</body>
</html>
"""

            return True, html

        except Exception as e:
            return False, f"Error generating print HTML: {str(e)}"

    @staticmethod
    def generate_print_preview(book_id, page_numbers=None, include_images=False):
        """
        Generate print preview HTML with images
        Args:
            book_id: Book ID
            page_numbers: List of page numbers (None = all)
            include_images: Whether to include images in preview
        Returns: (success: bool, html: str or error_message: str)
        """
        try:
            # Get book
            book = BookManager.get_book(book_id)
            if not book:
                return False, "Book not found"

            # Get pages
            all_pages = BookManager.get_book_pages(book_id, order_by='page_number')
            if not all_pages:
                return False, "No pages found"

            # Filter pages
            if page_numbers:
                pages = [p for p in all_pages if p.page_number in page_numbers]
            else:
                pages = all_pages

            if not pages:
                return False, "No pages selected"

            # Generate HTML similar to print but with preview styling
            html_parts = []
            html_parts.append(f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Print Preview: {book.title}</title>
    <style>
        body {{
            font-family: 'Georgia', serif;
            font-size: 12pt;
            line-height: 1.6;
            max-width: 8.5in;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}

        .preview-info {{
            background: #fff;
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 5px;
            text-align: center;
        }}

        .page {{
            background: white;
            padding: 1in;
            margin-bottom: 20px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}

        .page-number {{
            font-size: 14pt;
            font-weight: bold;
            margin-bottom: 15px;
            padding-bottom: 5px;
            border-bottom: 1px solid #ccc;
        }}

        .page-content {{
            text-align: justify;
            white-space: pre-wrap;
        }}

        .page-image {{
            max-width: 100%;
            margin: 15px 0;
            border: 1px solid #ddd;
        }}
    </style>
</head>
<body>
    <div class="preview-info">
        <h2>Print Preview: {book.title}</h2>
        <p>Total pages to print: {len(pages)}</p>
    </div>
""")

            for page in pages:
                html_parts.append(f'    <div class="page">\n')
                html_parts.append(f'        <div class="page-number">Page {page.page_number}</div>\n')

                # Add image if requested
                if include_images and page.image_path and os.path.exists(page.image_path):
                    # Use forward slashes for web paths
                    rel_path = os.path.relpath(page.image_path, start=os.getcwd()).replace('\\', '/')
                    html_parts.append(f'        <img src="/{rel_path}" class="page-image" alt="Page {page.page_number}">\n')

                # Add text
                text_content = page.edited_text if page.edited_text else page.raw_text
                if text_content:
                    text_content = text_content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    html_parts.append(f'        <div class="page-content">{text_content}</div>\n')
                else:
                    html_parts.append('        <div class="page-content"><em>[No text extracted]</em></div>\n')

                html_parts.append('    </div>\n')

            html_parts.append('</body>\n</html>')

            return True, ''.join(html_parts)

        except Exception as e:
            return False, f"Error generating preview: {str(e)}"
