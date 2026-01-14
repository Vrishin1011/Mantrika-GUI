from docx import Document


def doc_print(a): 
    doc = Document(a)
    text = "\n".join(p.text for p in doc.paragraphs)
    return text