import os
import re
import time
import google.generativeai as genai
from dotenv import load_dotenv
import fitz  # PyMuPDF for PDF
from docx import Document
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# Load your Gemini API key from .env file
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

ALLOWED_DOMAINS = [
    "Web Development",
    "MERN Stack",
    "Full Stack Development",
    "UI/UX Design",
    "AI Automation",
    "Graphic Designing"
]

def validate_domain(domain):
    return domain in ALLOWED_DOMAINS

def generate_questions(domain):
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"Generate 3 concise and technical internship-level interview questions for '{domain}' domain. Do not number or label them."
    response = model.generate_content(prompt)
    return [q.strip() for q in response.text.strip().split('\n') if q.strip()]

def evaluate_answers(domain, questions, answers):
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
You're an interviewer for the internship domain '{domain}'.
Evaluate whether each answer is correct or sufficient. Respond only with 'true' or 'false' per answer, one per line.

"""
    for i, (q, a) in enumerate(zip(questions, answers), 1):
        prompt += f"\nQ{i}: {q}\nA{i}: {a}"
    
    response = model.generate_content(prompt)
    print("\n[DEBUG] Raw evaluation response:\n", response.text)

    flags = re.findall(r'\btrue\b|\bfalse\b', response.text.lower())
    
    if len(flags) != len(questions):
        print(f"[WARNING] Expected {len(questions)} true/false flags, but got {len(flags)}. Treating as failure.")
        return False
    
    return all(flag == "true" for flag in flags)

def extract_text_from_pdf(file_path):
    text = ""
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def extract_text_from_docx(file_path):
    text = ""
    try:
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX: {e}")
    return text

def extract_email(text):
    email_regex = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    emails_found = re.findall(email_regex, text)
    if emails_found:
        return emails_found[0]
    return None

def authenticate_cv(cv_path, saved_folder="saved_cvs"):
    if not os.path.exists(cv_path):
        print("❌ CV file does not exist. Please check the path.")
        return False, None
    
    ext = os.path.splitext(cv_path)[1].lower()
    if ext == '.pdf':
        text = extract_text_from_pdf(cv_path)
    elif ext == '.docx':
        text = extract_text_from_docx(cv_path)
    else:
        print("❌ Unsupported CV file format. Only PDF and DOCX allowed.")
        return False, None

    candidate_email = extract_email(text)
    if not candidate_email:
        print("❌ Could not extract email from CV. Authentication failed.")
        return False, None

    # Check if candidate CV exists in saved_cvs by matching filename or email text
    for saved_file in os.listdir(saved_folder):
        saved_path = os.path.join(saved_folder, saved_file)
        saved_text = ""
        if saved_file.lower().endswith('.pdf'):
            saved_text = extract_text_from_pdf(saved_path)
        elif saved_file.lower().endswith('.docx'):
            saved_text = extract_text_from_docx(saved_path)
        if candidate_email.lower() in saved_text.lower():
            print(f"✅ CV authenticated for email: {candidate_email}")
            return True, candidate_email

    print("❌ CV not found in our records. Authentication failed.")
    return False, None

def send_email(to_email, subject, body):
    from_email = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")

    msg = MIMEMultipart()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(from_email, password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        print("📧 Email sent successfully.")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")


def main():
    print("📁 Please upload your CV (enter full file path):")
    cv_path = input().strip()

    authenticated, extracted_email = authenticate_cv(cv_path)
    if not authenticated:
        print("Access denied. Exiting.")
        return

    # Ask user to confirm or enter their email
    print(f"📧 Detected email from CV: {extracted_email}")
    user_email = input("Please confirm or enter the email where you'd like to receive your result: ").strip()
    if not user_email:
        print("❌ No email provided. Exiting.")
        return

    print("🎯 Welcome to the CodeCelix Interview Chatbot\n")
    print("Choose your domain:")
    for i, d in enumerate(ALLOWED_DOMAINS, 1):
        print(f"{i}. {d}")
    
    domain = input("\nEnter your domain: ").strip()
    if not validate_domain(domain):
        print("❌ Sorry, that domain is not in our scope.")
        return

    print(f"\n🧠 Generating 3 interview questions for {domain}...\n")

    questions = generate_questions(domain)

    answers = []
    for i, q in enumerate(questions, 1):
        print(f"Q{i}: {q}")
        ans = input("Your answer: ")
        answers.append(ans.strip())

    print("\n✅ Evaluating your answers...")
    time.sleep(1.5)

    passed = evaluate_answers(domain, questions, answers)

    subject = ""
    body = ""

    if passed:
        subject = "🎉 Congratulations! You are shortlisted for the CodeCelix Internship"
        body = f"""Dear Candidate,

Congratulations! Based on your performance in the {domain} quiz, you have been shortlisted for the CodeCelix Internship.

We will reach out with the next steps soon.

Best regards,
CodeCelix Team"""
    else:
        subject = "Interview Result - CodeCelix Internship"
        body = f"""Dear Candidate,

Thank you for taking the {domain} quiz. Unfortunately, you have not been shortlisted at this time.

Keep learning and feel free to reapply in the future!

Best wishes,
CodeCelix Team"""

    send_email(user_email, subject, body)


if __name__ == "__main__":
    main()
