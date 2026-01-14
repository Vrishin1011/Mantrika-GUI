import pdfplumber


def pdf_print(a):
    with pdfplumber.open(a) as pdf:
        text = "\n".join(page.extract_text() for page in pdf.pages)
        meta = pdf.metadata
        ch = pdf.chars 
        return text
