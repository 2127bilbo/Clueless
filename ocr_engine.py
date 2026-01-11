import pytesseract
from PIL import Image
import os
import sys


class OCREngine:
    """Handles OCR text extraction using Tesseract"""

    def __init__(self, tesseract_cmd=None, language='eng'):
        """
        Initialize OCR engine
        Args:
            tesseract_cmd: Path to tesseract executable (None for auto-detect)
            language: OCR language code (default: 'eng')
        """
        self.language = language

        # Set Tesseract command path
        if tesseract_cmd:
            # If tesseract_cmd is just 'tesseract', let pytesseract use system PATH
            if tesseract_cmd != 'tesseract':
                pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        else:
            # Try to auto-detect on Windows only
            if sys.platform == 'win32':
                possible_paths = [
                    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                ]
                for path in possible_paths:
                    if os.path.exists(path):
                        pytesseract.pytesseract.tesseract_cmd = path
                        break
            # On Linux/Mac, pytesseract will use 'tesseract' from system PATH

    def extract_text(self, image_path):
        """
        Extract text from image
        Returns: (success: bool, text: str, confidence: float)
        """
        try:
            # Validate image path
            if not os.path.exists(image_path):
                print(f"Image file not found: {image_path}")
                return False, "", 0.0

            # Open image
            img = Image.open(image_path)

            # Configure Tesseract for best accuracy
            custom_config = r'--oem 3 --psm 3'

            # Extract text
            text = pytesseract.image_to_string(img, lang=self.language, config=custom_config)

            # Get confidence data
            data = pytesseract.image_to_data(img, lang=self.language, config=custom_config, output_type=pytesseract.Output.DICT)

            # Calculate average confidence
            confidences = [float(conf) for conf in data['conf'] if conf != '-1']
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0

            # Clean text
            text = text.strip()

            return True, text, round(avg_confidence, 2)

        except pytesseract.TesseractNotFoundError:
            print("Error: Tesseract is not installed or not found in PATH")
            print("Please install Tesseract OCR and configure TESSERACT_CMD in config.py")
            return False, "", 0.0
        except Exception as e:
            print(f"Error during OCR: {e}")
            return False, "", 0.0

    def extract_text_with_layout(self, image_path):
        """
        Extract text preserving layout information
        Returns: (success: bool, text: str, layout_data: dict)
        """
        try:
            img = Image.open(image_path)

            # Use PSM 6 for uniform block of text
            custom_config = r'--oem 3 --psm 6'

            # Get detailed data
            data = pytesseract.image_to_data(img, lang=self.language, config=custom_config, output_type=pytesseract.Output.DICT)

            # Extract text
            text = pytesseract.image_to_string(img, lang=self.language, config=custom_config)

            layout_data = {
                'blocks': data.get('block_num', []),
                'paragraphs': data.get('par_num', []),
                'lines': data.get('line_num', []),
                'words': data.get('text', []),
                'confidences': data.get('conf', [])
            }

            return True, text.strip(), layout_data

        except Exception as e:
            print(f"Error during layout OCR: {e}")
            return False, "", {}

    def batch_extract(self, image_paths, callback=None):
        """
        Extract text from multiple images
        Args:
            image_paths: List of image file paths
            callback: Optional callback function(index, total, result)
        Returns: List of (success, text, confidence) tuples
        """
        results = []
        total = len(image_paths)

        for i, image_path in enumerate(image_paths):
            result = self.extract_text(image_path)
            results.append(result)

            if callback:
                callback(i + 1, total, result)

        return results

    def check_tesseract_installed(self):
        """
        Check if Tesseract is properly installed
        Returns: (installed: bool, version: str)
        """
        try:
            version = pytesseract.get_tesseract_version()
            return True, str(version)
        except Exception as e:
            return False, str(e)

    def get_available_languages(self):
        """Get list of available OCR languages"""
        try:
            langs = pytesseract.get_languages()
            return langs
        except Exception as e:
            print(f"Error getting languages: {e}")
            return ['eng']
