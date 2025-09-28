
from PIL import Image
import pytesseract
from fastapi import UploadFile

def extract_text_from_image(image_file: UploadFile) -> str:
    """
    Extracts text from an uploaded image file using Tesseract-OCR.
    """
    try:
        # Open the image from the uploaded file's byte stream
        image = Image.open(image_file.file)
        
        # Use pytesseract to extract text
        text = pytesseract.image_to_string(image)
        
        return text
    except Exception as e:
        # Handle exceptions for corrupted images, non-image files, etc.
        print(f"Error during OCR processing: {e}")
        return ""