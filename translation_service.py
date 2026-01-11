import logging

# Suppress googletrans warnings
logging.getLogger('googletrans').setLevel(logging.ERROR)


class TranslationService:
    """Handles text translation (optional feature)"""

    def __init__(self):
        """Initialize translator with error handling for missing dependency"""
        try:
            from googletrans import Translator
            self.translator = Translator()
            self.available = True
        except ImportError:
            print("WARNING: googletrans not installed. Translation features disabled.")
            print("Install with: pip install googletrans==4.0.0rc1")
            self.translator = None
            self.available = False
        except Exception as e:
            print(f"WARNING: Could not initialize translator: {e}")
            self.translator = None
            self.available = False

    def detect_language(self, text):
        """
        Detect language of text
        Returns: (success: bool, language_code: str, confidence: float)
        """
        if not self.available or not self.translator:
            return False, 'unknown', 0.0

        try:
            if not text or not text.strip():
                return False, 'unknown', 0.0

            detection = self.translator.detect(text)
            return True, detection.lang, detection.confidence
        except Exception as e:
            print(f"Error detecting language: {e}")
            return False, 'unknown', 0.0

    def translate_to_english(self, text, source_lang='auto'):
        """
        Translate text to English
        Args:
            text: Text to translate
            source_lang: Source language code ('auto' for auto-detect)
        Returns: (success: bool, translated_text: str, detected_lang: str)
        """
        if not self.available or not self.translator:
            return False, text, "unavailable"

        try:
            if not text or not text.strip():
                return False, "", "unknown"

            result = self.translator.translate(text, src=source_lang, dest='en')

            return True, result.text, result.src
        except Exception as e:
            print(f"Error translating text: {e}")
            return False, text, "error"

    def translate(self, text, source_lang='auto', target_lang='en'):
        """
        Translate text to any language
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
        Returns: (success: bool, translated_text: str)
        """
        if not self.available or not self.translator:
            return False, text

        try:
            if not text or not text.strip():
                return False, ""

            result = self.translator.translate(text, src=source_lang, dest=target_lang)
            return True, result.text
        except Exception as e:
            print(f"Error translating: {e}")
            return False, text

    def is_english(self, text):
        """
        Check if text is in English
        Returns: bool
        """
        success, lang, confidence = self.detect_language(text)
        if success and lang == 'en' and confidence > 0.7:
            return True
        return False

    def batch_translate(self, texts, source_lang='auto', target_lang='en', callback=None):
        """
        Translate multiple texts
        Args:
            texts: List of texts to translate
            source_lang: Source language
            target_lang: Target language
            callback: Optional callback(index, total, result)
        Returns: List of translated texts
        """
        results = []
        total = len(texts)

        for i, text in enumerate(texts):
            success, translated = self.translate(text, source_lang, target_lang)
            results.append(translated if success else text)

            if callback:
                callback(i + 1, total, (success, translated))

        return results
