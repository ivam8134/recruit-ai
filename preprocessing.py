import re
import string
import nltk
import PyPDF2
import docx
import os

nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

ARABIC_STOPWORDS = set([
    'في', 'من', 'إلى', 'على', 'أن', 'هذا', 'هذه', 'التي', 'الذي',
    'مع', 'كان', 'لقد', 'قد', 'كل', 'أو', 'لا', 'ما', 'عن', 'حتى'
])

ENGLISH_STOPWORDS = set([
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
    'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were',
    'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
    'would', 'could', 'should', 'may', 'might', 'shall', 'can',
    'i', 'you', 'he', 'she', 'we', 'they', 'it', 'this', 'that'
])


def detect_language(text):
    arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
    return 'arabic' if arabic_chars > len(text) * 0.1 else 'english'


def clean_text(text):
    if not isinstance(text, str):
        return ""
    # Remove special chars but keep Arabic and English
    text = re.sub(r'[^\w\s\u0600-\u06FF]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip().lower()
    lang = detect_language(text)
    words = text.split()
    stopwords = ARABIC_STOPWORDS if lang == 'arabic' else ENGLISH_STOPWORDS
    words = [w for w in words if w not in stopwords and len(w) > 1]
    return ' '.join(words)


def extract_text_from_pdf(filepath):
    text = ""
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
    except Exception as e:
        text = f"Error reading PDF: {str(e)}"
    return text


def extract_text_from_docx(filepath):
    try:
        doc = docx.Document(filepath)
        return '\n'.join([p.text for p in doc.paragraphs])
    except Exception as e:
        return f"Error reading DOCX: {str(e)}"


def extract_text_from_txt(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"Error reading TXT: {str(e)}"


def extract_text(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(filepath)
    elif ext == '.docx':
        return extract_text_from_docx(filepath)
    elif ext == '.txt':
        return extract_text_from_txt(filepath)
    else:
        return ""


def preprocess_cv(filepath):
    raw_text = extract_text(filepath)
    cleaned = clean_text(raw_text)
    lang = detect_language(raw_text)
    return {
        'raw_text': raw_text[:2000],  # preview
        'cleaned_text': cleaned,
        'language': lang,
        'word_count': len(raw_text.split())
    }
