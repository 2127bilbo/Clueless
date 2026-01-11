import cv2
import numpy as np
from PIL import Image
import os


class ImageProcessor:
    """Handles image preprocessing for OCR optimization"""

    @staticmethod
    def calculate_readability_score(image_path):
        """
        Calculate readability score based on image quality metrics
        Returns: float between 0-100
        """
        try:
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return 0.0

            # Calculate sharpness using Laplacian variance
            laplacian = cv2.Laplacian(img, cv2.CV_64F)
            sharpness = laplacian.var()

            # Calculate contrast using standard deviation
            contrast = img.std()

            # Normalize scores (these thresholds are empirical)
            sharpness_score = min(100, (sharpness / 500) * 100)
            contrast_score = min(100, (contrast / 50) * 100)

            # Weighted average
            readability = (sharpness_score * 0.6) + (contrast_score * 0.4)

            return round(readability, 2)
        except Exception as e:
            print(f"Error calculating readability score: {e}")
            return 0.0

    @staticmethod
    def process_image(input_path, output_path):
        """
        Apply full preprocessing pipeline to image
        Returns: (success: bool, readability_score: float)
        """
        try:
            # Read image
            img = cv2.imread(input_path)
            if img is None:
                return False, 0.0

            # Step 1: Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Step 2: Deskew (perspective correction)
            deskewed = ImageProcessor._deskew(gray)

            # Step 3: Enhance contrast using CLAHE
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(deskewed)

            # Step 4: Denoise using bilateral filter
            denoised = cv2.bilateralFilter(enhanced, 9, 75, 75)

            # Step 5: Sharpen
            sharpened = ImageProcessor._sharpen(denoised)

            # Step 6: Adaptive thresholding for binarization
            binary = cv2.adaptiveThreshold(
                sharpened, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )

            # Save processed image
            cv2.imwrite(output_path, binary)

            # Calculate readability score on processed image
            score = ImageProcessor.calculate_readability_score(output_path)

            return True, score

        except Exception as e:
            print(f"Error processing image: {e}")
            return False, 0.0

    @staticmethod
    def _deskew(image):
        """Deskew image by detecting edges and rotating"""
        try:
            # Detect edges
            edges = cv2.Canny(image, 50, 150, apertureSize=3)

            # Detect lines using Hough transform
            lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)

            if lines is not None:
                # Calculate average angle
                angles = []
                for rho, theta in lines[:, 0]:
                    angle = np.rad2deg(theta) - 90
                    angles.append(angle)

                median_angle = np.median(angles)

                # Only rotate if angle is significant (> 0.5 degrees)
                if abs(median_angle) > 0.5:
                    # Rotate image
                    (h, w) = image.shape
                    center = (w // 2, h // 2)
                    M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    rotated = cv2.warpAffine(image, M, (w, h),
                                            flags=cv2.INTER_CUBIC,
                                            borderMode=cv2.BORDER_REPLICATE)
                    return rotated

            return image
        except Exception as e:
            print(f"Error deskewing: {e}")
            return image

    @staticmethod
    def _sharpen(image):
        """Sharpen image using unsharp mask"""
        try:
            gaussian = cv2.GaussianBlur(image, (0, 0), 2.0)
            sharpened = cv2.addWeighted(image, 1.5, gaussian, -0.5, 0)
            return sharpened
        except Exception as e:
            print(f"Error sharpening: {e}")
            return image

    @staticmethod
    def create_thumbnail(input_path, output_path, max_size=(300, 300)):
        """Create thumbnail for preview"""
        try:
            img = Image.open(input_path)
            # Handle RGBA images by converting to RGB
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background

            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(output_path, quality=85)
            return True
        except AttributeError:
            # Fallback for older Pillow versions without Resampling
            try:
                img = Image.open(input_path)
                img.thumbnail(max_size, Image.LANCZOS)
                img.save(output_path, quality=85)
                return True
            except Exception as e:
                print(f"Error creating thumbnail: {e}")
                return False
        except Exception as e:
            print(f"Error creating thumbnail: {e}")
            return False

    @staticmethod
    def get_readability_level(score):
        """Convert score to readable level"""
        if score >= 70:
            return 'good'
        elif score >= 40:
            return 'fair'
        else:
            return 'poor'
