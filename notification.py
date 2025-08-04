import os
from parser import process_resume
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email(sender_email, sender_password, receiver_email, subject, body):
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print(f"✅ Email sent to {receiver_email}")
    except Exception as e:
        print(f"❌ Failed to send email to {receiver_email}: {e}")

company_intro_msg = """
Hello! This is CodeCelix, an Italy-based tech company.
We're building a team in Pakistan and you're being considered for an internship.
This is an unpaid internship but top interns may become paid team members later.
Let's start a quick interview.

Q1: Which domain are you applying for? (Web Development, MERN Stack, Full Stack Development, UI/UX Design, AI Automation, Graphic Designing)
Q2: Do you have any prior experience or portfolio? (Brief)
"""

if __name__ == "__main__":
    folder = "saved_cvs"  # folder where resumes are stored

    sender_email = "abdulraheem120602@gmail.com"  # Your Gmail address here
    MAIL_APP_PASSWORD = "wzddxkavkpjtwdgu"       # Your Gmail app password here

    for filename in os.listdir(folder):
        file_path = os.path.join(folder, filename)
        print(f"\nProcessing file: {filename}")
        text, domain, phone, candidate_email = process_resume(file_path)
        if text:
            print(f"Detected domain: {domain}")
            print(f"Extracted phone: {phone}")
            print(f"Extracted email: {candidate_email}")
            print(f"Resume text preview:\n{text[:300]}...\n")

            if candidate_email:
                subject = "CodeCelix Internship Application - Next Steps"
                send_email(sender_email, MAIL_APP_PASSWORD, candidate_email, subject, company_intro_msg)
            else:
                print("❌ No email found in resume, skipping email send.")

            input("Press Enter after reviewing before processing next resume...")
        else:
            print(f"Failed to process {filename}")
