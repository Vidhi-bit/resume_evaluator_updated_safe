import pytesseract
import cv2
from PyPDF2 import PdfReader

def extract_text_from_file(filepath):
    if filepath.lower().endswith('.pdf'):
        reader = PdfReader(filepath)
        text = "\n".join(page.extract_text() or '' for page in reader.pages)
        return text
    else:
        image = cv2.imread(filepath)
        return pytesseract.image_to_string(image)
