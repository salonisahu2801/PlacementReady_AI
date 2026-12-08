import fitz

def extract_pdf_text(path):
    document = fitz.open(path)
    text = "\n".join(page.get_text() for page in document)
    document.close()
    if not text.strip():
        raise ValueError("No readable text found. Please upload a text-based PDF.")
    return text
