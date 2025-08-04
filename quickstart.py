import os
import base64
import re
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying scopes, delete token.json
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def gmail_authenticate():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def save_attachment(service, msg_id, part, save_folder):
    filename = part.get("filename")
    if not filename:
        return None
    if not filename.lower().endswith(('.pdf', '.docx')):
        return None

    if 'data' in part['body']:
        data = part['body']['data']
    else:
        att_id = part['body']['attachmentId']
        att = service.users().messages().attachments().get(userId='me', messageId=msg_id, id=att_id).execute()
        data = att['data']

    file_data = base64.urlsafe_b64decode(data.encode('UTF-8'))
    os.makedirs(save_folder, exist_ok=True)
    filepath = os.path.join(save_folder, filename)
    with open(filepath, 'wb') as f:
        f.write(file_data)
    return filepath

def get_sender_info(headers):
    name, email = None, None
    for header in headers:
        if header['name'] == 'From':
            from_value = header['value']
            # Extract email and name using regex
            email_match = re.search(r'<(.+?)>', from_value)
            if email_match:
                email = email_match.group(1)
                name = from_value.replace(email_match.group(0), '').strip().strip('"')
            else:
                email = from_value
                name = None
            break
    return name, email

def fetch_unread_emails_with_attachments(service, save_folder="saved_cvs"):
    results = service.users().messages().list(userId='me', q="is:unread").execute()
    messages = results.get('messages', [])
    print(f"Found {len(messages)} unread emails")

    for msg in messages:
        msg_id = msg['id']
        msg_data = service.users().messages().get(userId='me', id=msg_id).execute()
        payload = msg_data['payload']
        headers = payload['headers']

        sender_name, sender_email = get_sender_info(headers)

        parts = payload.get('parts', [])
        if not parts:
            # single part message, try to process if attachment
            parts = [payload]

        saved_any = False
        for part in parts:
            filepath = save_attachment(service, msg_id, part, save_folder)
            if filepath:
                saved_any = True
                print(f"Saved attachment {filepath} from {sender_email} ({sender_name})")

        if saved_any:
            # Optionally mark message as read or processed here
            pass

if __name__ == "__main__":
    service = gmail_authenticate()
    fetch_unread_emails_with_attachments(service)
