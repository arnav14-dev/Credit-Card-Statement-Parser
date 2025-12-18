from pathlib import Path

import pdfplumber
from pypdf import PdfReader

# OCR stuff - optional
try:
    import pytesseract
    from pdf2image import convert_from_path
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    pytesseract = None
    convert_from_path = None

MIN_TEXT_LENGTH = 50


def extract_text(pdf_path: str) -> str:
    # Try pdfplumber first, it's usually better
    pdf_path_obj = Path(pdf_path)
    
    if not pdf_path_obj.exists():
        return ""
    
    try:
        text_parts = []
        with pdfplumber.open(str(pdf_path_obj)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        extracted_text = "\n".join(text_parts)
        if len(extracted_text.strip()) >= MIN_TEXT_LENGTH:
            return extracted_text
    except Exception:
        pass
    
    # Fallback to pypdf
    try:
        text_parts = []
        reader = PdfReader(str(pdf_path_obj))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        
        extracted_text = "\n".join(text_parts)
        if len(extracted_text.strip()) >= MIN_TEXT_LENGTH:
            return extracted_text
    except Exception:
        pass
    
    # Last resort: OCR for scanned PDFs
    if OCR_AVAILABLE:
        try:
            ocr_text = extract_text_with_ocr(str(pdf_path_obj))
            if ocr_text and len(ocr_text.strip()) >= MIN_TEXT_LENGTH:
                return ocr_text
        except Exception:
            pass
    
    return ""


def extract_text_with_ocr(pdf_path: str) -> str:
    if not OCR_AVAILABLE:
        return ""
    
    try:
        images = convert_from_path(pdf_path, dpi=300)
        text_parts = []
        for image in images:
            page_text = pytesseract.image_to_string(image)
            if page_text:
                text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception:
        return ""


def extract_text_from_pdf(pdf_path: str) -> str:
    return extract_text(pdf_path)
