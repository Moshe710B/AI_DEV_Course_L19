"""
Agent 1: Email Extraction Service
Monitors Gmail for new submissions and extracts GitHub repository URLs
"""
import os
import re
from datetime import datetime
from typing import List, Dict, Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64

from logger_config import setup_logger, log_success, log_error
from excel_manager import ExcelManager


SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.modify',
          'https://www.googleapis.com/auth/gmail.compose']

AGENT1_EXCEL = 'agent1_email_extraction.xlsx'
AGENT1_HEADERS = [
    'email_number',
    'student_email',
    'subject',
    'github_url',
    'received_timestamp',
    'processed_timestamp',
    'status'
]


class EmailExtractionAgent:
    """Agent responsible for extracting GitHub URLs from Gmail"""

    def __init__(self, credentials_path: str = './Secrets/gmail_credentials.json',
                 gmail_label: str = 'EX19'):
        """
        Initialize Email Extraction Agent

        Args:
            credentials_path: Path to Gmail credentials JSON file
            gmail_label: Gmail label to monitor
        """
        self.logger = setup_logger('EmailExtraction')
        self.credentials_path = credentials_path
        self.gmail_label = gmail_label
        self.excel_manager = ExcelManager(AGENT1_EXCEL)
        self.service = None
        self.email_counter = 0

        # Initialize Excel file
        self.excel_manager.initialize_workbook(AGENT1_HEADERS)

    def authenticate(self) -> bool:
        """
        Authenticate with Gmail API

        Returns:
            True if successful, False otherwise
        """
        try:
            creds = None
            token_path = 'token.json'

            # Load existing credentials
            if os.path.exists(token_path):
                creds = Credentials.from_authorized_user_file(token_path, SCOPES)

            # If no valid credentials, authenticate
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_path):
                        log_error(self.logger, f"Credentials file not found: {self.credentials_path}")
                        return False

                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES)
                    creds = flow.run_local_server(port=0)

                # Save credentials
                with open(token_path, 'w') as token:
                    token.write(creds.to_json())

            # Build service
            self.service = build('gmail', 'v1', credentials=creds)
            log_success(self.logger, "Gmail API authentication successful")
            return True

        except Exception as e:
            log_error(self.logger, f"Gmail authentication failed: {e}", exc_info=True)
            return False

    def extract_github_url(self, text: str) -> Optional[str]:
        """
        Extract GitHub URL from text using regex

        Args:
            text: Text to search for GitHub URL

        Returns:
            GitHub URL if found, None otherwise
        """
        # Regex pattern for GitHub URLs (supports underscores, hyphens, dots, and .git extension)
        # Matches: https://github.com/username/repo-name_with.chars.git
        pattern = r'https?://github\.com/[\w\-\.]+/[\w\-\.]+(?:\.git)?'
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            url = match.group(0)
            # Remove .git extension for consistency
            if url.endswith('.git'):
                url = url[:-4]
            self.logger.debug(f"Found GitHub URL: {url}")
            return url
        return None

    def get_emails_with_label(self) -> List[Dict]:
        """
        Retrieve ALL emails with the specified label (both read and unread)

        Returns:
            List of email data dictionaries
        """
        try:
            if not self.service:
                self.logger.error("Gmail service not initialized")
                return []

            # Get label ID
            labels = self.service.users().labels().list(userId='me').execute()
            label_id = None
            for label in labels.get('labels', []):
                if label['name'] == self.gmail_label:
                    label_id = label['id']
                    break

            if not label_id:
                self.logger.warning(f"Label '{self.gmail_label}' not found")
                self.logger.info(f"Available labels: {[l['name'] for l in labels.get('labels', [])]}")
                return []

            # Query for ALL emails with label (not just unread)
            query = f'label:{self.gmail_label}'
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=50  # Increased from 10 to 50
            ).execute()

            messages = results.get('messages', [])
            self.logger.info(f"Found {len(messages)} emails with label '{self.gmail_label}'")

            email_data_list = []

            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='full'
                ).execute()

                # Extract headers
                headers = msg['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')

                # Extract email from sender string
                email_match = re.search(r'[\w\.-]+@[\w\.-]+', sender)
                student_email = email_match.group(0) if email_match else sender

                # Extract body
                body = self._get_message_body(msg)

                # Extract GitHub URL from both subject and body
                github_url = self.extract_github_url(subject)
                if not github_url:
                    github_url = self.extract_github_url(body)

                if github_url:
                    email_data = {
                        'message_id': message['id'],
                        'student_email': student_email,
                        'subject': subject,
                        'github_url': github_url,
                        'received_timestamp': datetime.fromtimestamp(int(msg['internalDate']) / 1000)
                    }
                    email_data_list.append(email_data)
                    self.logger.info(f"Extracted GitHub URL from {student_email}: {github_url}")
                else:
                    self.logger.warning(f"No GitHub URL found in email from {student_email}")
                    self.logger.debug(f"Subject: {subject[:100]}")
                    self.logger.debug(f"Body preview: {body[:200]}")

            return email_data_list

        except HttpError as error:
            log_error(self.logger, f"Gmail API error: {error}", exc_info=True)
            return []
        except Exception as e:
            log_error(self.logger, f"Error retrieving emails: {e}", exc_info=True)
            return []

    def _get_message_body(self, message: Dict) -> str:
        """
        Extract message body from Gmail message (handles multipart and HTML emails)

        Args:
            message: Gmail message object

        Returns:
            Message body as string
        """
        def get_body_from_parts(parts):
            """Recursively extract body from message parts"""
            body_text = ''
            for part in parts:
                mime_type = part.get('mimeType', '')

                # If this part has nested parts, recurse
                if 'parts' in part:
                    body_text += get_body_from_parts(part['parts'])

                # Extract text/plain or text/html
                elif mime_type in ['text/plain', 'text/html']:
                    data = part.get('body', {}).get('data', '')
                    if data:
                        try:
                            decoded = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                            body_text += decoded + '\n'
                        except Exception as e:
                            self.logger.debug(f"Error decoding part: {e}")

            return body_text

        try:
            payload = message.get('payload', {})
            body_text = ''

            # Case 1: Multipart message (has 'parts')
            if 'parts' in payload:
                body_text = get_body_from_parts(payload['parts'])

            # Case 2: Simple message (body directly in payload)
            else:
                data = payload.get('body', {}).get('data', '')
                if data:
                    body_text = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')

            # Clean up HTML tags if present (basic cleanup)
            if '<html' in body_text.lower() or '<div' in body_text.lower():
                # Remove common HTML tags
                import re
                body_text = re.sub(r'<[^>]+>', ' ', body_text)
                body_text = re.sub(r'\s+', ' ', body_text)

            return body_text.strip()

        except Exception as e:
            self.logger.error(f"Error extracting message body: {e}", exc_info=True)
            return ''

    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark an email as read

        Args:
            message_id: Gmail message ID

        Returns:
            True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except Exception as e:
            log_error(self.logger, f"Error marking email as read: {e}")
            return False

    def process_emails(self) -> int:
        """
        Main processing function to extract emails and save to Excel

        Returns:
            Number of emails processed
        """
        self.logger.info(f"Starting email extraction process for label '{self.gmail_label}'")

        # Get existing rows to determine starting email number and already processed URLs
        existing_rows = self.excel_manager.get_all_rows()
        self.email_counter = len(existing_rows)

        # Track already processed GitHub URLs to avoid duplicates
        processed_urls = {row.get('github_url') for row in existing_rows if row.get('github_url')}
        self.logger.info(f"Already processed {len(processed_urls)} unique GitHub URLs")

        # Get ALL emails with the label (both read and unread)
        emails = self.get_emails_with_label()

        if not emails:
            self.logger.info("No emails found with the specified label")
            return 0

        processed_count = 0
        skipped_count = 0

        for email_data in emails:
            github_url = email_data['github_url']

            # Skip if we've already processed this GitHub URL
            if github_url in processed_urls:
                skipped_count += 1
                self.logger.debug(f"Skipping already processed URL: {github_url}")
                continue

            self.email_counter += 1

            # Prepare data for Excel
            excel_data = {
                'email_number': self.email_counter,
                'student_email': email_data['student_email'],
                'subject': email_data['subject'],
                'github_url': github_url,
                'received_timestamp': email_data['received_timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                'processed_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'COMPLETED'
            }

            # Save to Excel
            if self.excel_manager.add_row(excel_data, AGENT1_HEADERS):
                log_success(self.logger, f"Processed email #{self.email_counter} from {email_data['student_email']}")
                processed_urls.add(github_url)  # Add to processed set
                processed_count += 1
            else:
                log_error(self.logger, f"Failed to save email #{self.email_counter} to Excel")

        log_success(self.logger, f"Email extraction completed. Processed {processed_count} new emails, skipped {skipped_count} duplicates")
        return processed_count

    def run(self) -> bool:
        """
        Run the email extraction agent

        Returns:
            True if successful, False otherwise
        """
        if not self.authenticate():
            return False

        try:
            self.process_emails()
            return True
        except Exception as e:
            log_error(self.logger, f"Agent execution failed: {e}", exc_info=True)
            return False


def main():
    """Main entry point for Agent 1"""
    agent = EmailExtractionAgent()
    agent.run()


if __name__ == '__main__':
    main()
