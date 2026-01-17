from pypdf import PdfReader
import os


def read_pdf(file_path):
    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF not found: {file_path}")
        
        reader = PdfReader(file_path)
        if not reader.pages:
            raise ValueError("PDF has no pages")
        
        pages = []
        for i, page in enumerate(reader.pages):
            try:
                text = page.extract_text()
                if text.strip():  # Skip blank pages
                    pages.append(text)
            except Exception as e:
                print(f"Warning: Could not extract page {i}: {e}")
        
        return pages
    except Exception as e:
        print(f"Error reading PDF: {e}")
        raise