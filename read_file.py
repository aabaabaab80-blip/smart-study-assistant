"""قراءة المحتوى: PDF أو DOCX أو TXT إلى نص."""
import io

MAX_CHARS = 30000  # حد أقصى للنص المرسل للـ AI


def read_content(uploaded_file):
    """تاخد ملف مرفوع من Streamlit وترجّع نصه."""
    name = uploaded_file.name.lower()
    data = uploaded_file.getvalue()

    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
    elif name.endswith(".docx"):
        from docx import Document

        text = "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1256", errors="ignore")

    return clip_text(text)


def clip_text(text):
    """تنضّف النص وتقصّه لو طويل جدًا."""
    text = (text or "").strip()
    return text[:MAX_CHARS]
