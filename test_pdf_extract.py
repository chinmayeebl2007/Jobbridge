import pdfplumber
import re

def clean_pdf_text(text):
    text = re.sub(r'\(cid:\d+\)', '', text)
    text = re.sub(r'\n\s*\n', '\n', text)
    return text.strip()

with pdfplumber.open("C:/Users/admin/OneDrive/Desktop/myfirstresume.pdf") as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()
        if text:
            cleaned = clean_pdf_text(text)
            print(f"Page {i+1} (first 500 chars):")
            print(cleaned[:500])
            print("-" * 50)
        else:
            print(f"Page {i+1}: NO TEXT EXTRACTED")