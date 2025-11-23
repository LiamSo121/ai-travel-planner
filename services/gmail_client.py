import os.path
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

class GmailClient:
    def __init__(self):
        self.creds = None
        self.service = None

    def authenticate(self):
        """Shows basic usage of the Gmail API.
        Lists the user's Gmail labels.
        """
        if os.path.exists('token.json'):
            self.creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    print("credentials.json not found.")
                    return False
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(self.creds.to_json())

        try:
            self.service = build('gmail', 'v1', credentials=self.creds)
            return True
        except HttpError as error:
            print(f'An error occurred: {error}')
            return False

    def send_email(self, to_email, subject, body_html, attachment_path=None):
        """
        Sends an email using the Gmail API.
        Supports HTML body and optional PDF attachment.
        """
        if not self.creds:
            print("Error: Not authenticated.")
            return False

        try:
            service = build('gmail', 'v1', credentials=self.creds)
            
            message = MIMEMultipart()
            message['to'] = to_email
            message['subject'] = subject
            
            # Attach HTML Body
            msg = MIMEText(body_html, 'html')
            message.attach(msg)
            
            # Attach PDF if provided
            if attachment_path and os.path.exists(attachment_path):
                with open(attachment_path, "rb") as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
                part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
                message.attach(part)

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            message = service.users().messages().send(userId="me", body={'raw': raw_message}).execute()
            print(f"Email sent! Message ID: {message['id']}")
            return True
        except HttpError as error:
            print(f"An error occurred: {error}")
            return False
