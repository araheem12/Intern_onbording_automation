import os
import fitz  # PyMuPDF
from docx import Document
import re

def extract_text_from_pdf(file_path):
    text = ""
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
    return text

def extract_text_from_docx(file_path):
    text = ""
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX {file_path}: {e}")
    return text

def detect_domain(text):
    domain_keywords = {
        "Web Development": ["html", "css", "javascript", "react", "vue", "angular"],
        "MERN Stack": ["mongodb", "express", "react", "node"],
        "Full Stack Development": ["frontend", "backend", "api", "database"],
        "UI/UX Design": ["ui", "ux", "adobe xd", "figma", "sketch"],
        "AI Automation": ["machine learning", "deep learning", "automation", "tensorflow", "pytorch"],
        "Graphic Designing": ["photoshop", "illustrator", "indesign", "graphic design"],
    }
    text_lower = text.lower()
    matched_domains = [domain for domain, keywords in domain_keywords.items() if any(k in text_lower for k in keywords)]

    if len(matched_domains) == 1:
        return matched_domains[0]
    elif len(matched_domains) > 1:
        return matched_domains[0]
    else:
        return None

def ask_user_domain():
    options = [
        "Web Development",
        "MERN Stack",
        "Full Stack Development",
        "UI/UX Design",
        "AI Automation",
        "Graphic Designing"
    ]
    print("⚠️ Domain unclear. Please select the domain applying for:")
    for i, option in enumerate(options, 1):
        print(f"{i}. {option}")
    while True:
        choice = input("Enter number (1-6): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= 6:
            return options[int(choice) - 1]
        print("Invalid input. Try again.")

def extract_phone(text):
    phone_regex = r"(\+?\d{1,4}[-.\s]?)?(\(?\d{3,5}\)?[-.\s]?)?[\d\-.\s]{7,15}"
    phones = re.findall(phone_regex, text)
    for phone_tuple in phones:
        phone_number = ''.join(phone_tuple).strip()
        digits_only = re.sub(r"\D", "", phone_number)
        if len(digits_only) >= 7:
            return phone_number
    return None

def extract_email(text):
    email_regex = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    emails_found = re.findall(email_regex, text)
    if emails_found:
        return emails_found[0]
    return None

def process_resume(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        text = extract_text_from_pdf(file_path)
    elif ext == '.docx':
        text = extract_text_from_docx(file_path)
    else:
        print(f"Unsupported file type: {file_path}")
        return None, None, None, None

    domain = detect_domain(text)
    if not domain:
        domain = ask_user_domain()

    phone = extract_phone(text)
    email = extract_email(text)

    return text, domain, phone, email
