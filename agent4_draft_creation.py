"""
Agent 4: Gmail Draft Creation Service
Creates Gmail draft emails with feedback for students
"""
import os
from datetime import datetime
from typing import Dict, Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64
from email.mime.text import MIMEText

from logger_config import setup_logger, log_success, log_error
from excel_manager import ExcelManager


SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
          'https://www.googleapis.com/auth/gmail.modify',
          'https://www.googleapis.com/auth/gmail.compose']

AGENT4_EXCEL = 'agent4_draft_tracking.xlsx'
AGENT4_HEADERS = [
    'email_number',
    'student_email',
    'github_url',
    'draft_id',
    'draft_created_timestamp',
    'workflow_status',
    'final_email_subject',
    'status'
]


class DraftCreationAgent:
    """Agent responsible for creating Gmail draft responses"""

    def __init__(self, credentials_path: str = './Secrets/gmail_credentials.json'):
        """
        Initialize Draft Creation Agent

        Args:
            credentials_path: Path to Gmail credentials JSON file
        """
        self.logger = setup_logger('DraftCreation')
        self.credentials_path = credentials_path
        self.excel_manager = ExcelManager(AGENT4_EXCEL)
        self.service = None

        # Initialize Excel file
        self.excel_manager.initialize_workbook(AGENT4_HEADERS)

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

    def create_email_body(self, student_email: str, subject: str, github_url: str,
                         python_files_found: int, average_lines: float, grade: float,
                         feedback_sentences: list) -> str:
        """
        Create email body from template

        Args:
            student_email: Student's email address
            subject: Original email subject
            github_url: GitHub repository URL
            python_files_found: Number of Python files
            average_lines: Average lines per file
            grade: Grade on 0-10 scale
            feedback_sentences: List of 10 feedback sentences

        Returns:
            Formatted email body
        """
        body = f"""Hello,

Thank you for submitting your GitHub exercise. Your repository has been automatically reviewed.

SUBMISSION DETAILS:
- Repository: {github_url}
- Python Files: {python_files_found}
- Average Lines per File: {average_lines:.2f}
- Grade: {grade}/10

FEEDBACK:
{feedback_sentences[0]}
{feedback_sentences[1]}
{feedback_sentences[2]}
{feedback_sentences[3]}
{feedback_sentences[4]}
{feedback_sentences[5]}
{feedback_sentences[6]}
{feedback_sentences[7]}
{feedback_sentences[8]}
{feedback_sentences[9]}

This is an automated draft. Your instructor will review and send shortly.

Best regards,
Automated Grading System
"""
        return body

    def create_draft(self, to_email: str, subject: str, body: str) -> Optional[str]:
        """
        Create a Gmail draft

        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body

        Returns:
            Draft ID if successful, None otherwise
        """
        try:
            # Create message
            message = MIMEText(body)
            message['to'] = to_email
            message['subject'] = subject

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Create draft
            draft = self.service.users().drafts().create(
                userId='me',
                body={'message': {'raw': raw_message}}
            ).execute()

            draft_id = draft['id']
            self.logger.info(f"Created draft {draft_id} for {to_email}")
            return draft_id

        except HttpError as error:
            log_error(self.logger, f"Gmail API error creating draft: {error}", exc_info=True)
            return None
        except Exception as e:
            log_error(self.logger, f"Error creating draft: {e}", exc_info=True)
            return None

    def process_submission(self, email_number: int) -> bool:
        """
        Process a single submission and create draft

        Args:
            email_number: Email number from Agent 1

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"Processing submission #{email_number}")

        try:
            # Get data from all agents
            agent1_manager = ExcelManager('agent1_email_extraction.xlsx')
            agent2_manager = ExcelManager('agent2_repository_analysis.xlsx')
            agent3_manager = ExcelManager('agent3_llm_responses.xlsx')

            email_data = agent1_manager.get_row_by_email_number(email_number)
            analysis_data = agent2_manager.get_row_by_email_number(email_number)
            feedback_data = agent3_manager.get_row_by_email_number(email_number)

            if not email_data or not analysis_data or not feedback_data:
                self.logger.error(f"Missing data for email #{email_number}")
                return False

            # Extract feedback sentences
            feedback_sentences = [
                feedback_data.get(f'feedback_sentence_{i}', '') for i in range(1, 11)
            ]

            # Create email body
            body = self.create_email_body(
                student_email=email_data['student_email'],
                subject=email_data['subject'],
                github_url=email_data['github_url'],
                python_files_found=analysis_data['python_files_found'],
                average_lines=float(analysis_data['average_lines']),
                grade=float(analysis_data['grade']),
                feedback_sentences=feedback_sentences
            )

            # Create subject line
            subject = f"Re: {email_data['subject']} - Grade: {analysis_data['grade']}/10"

            # Create draft
            draft_id = self.create_draft(
                to_email=email_data['student_email'],
                subject=subject,
                body=body
            )

            if not draft_id:
                return False

            # Save to Excel
            excel_data = {
                'email_number': email_number,
                'student_email': email_data['student_email'],
                'github_url': email_data['github_url'],
                'draft_id': draft_id,
                'draft_created_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'workflow_status': 'COMPLETED',
                'final_email_subject': subject,
                'status': 'COMPLETED'
            }

            if self.excel_manager.add_row(excel_data, AGENT4_HEADERS):
                log_success(self.logger, f"Draft created for email #{email_number}")
                return True
            else:
                log_error(self.logger, f"Failed to save draft info for email #{email_number}")
                return False

        except Exception as e:
            log_error(self.logger, f"Error processing submission #{email_number}: {e}", exc_info=True)
            return False

    def run(self) -> bool:
        """
        Run the draft creation agent

        Returns:
            True if successful, False otherwise
        """
        self.logger.info("Starting draft creation process")

        if not self.authenticate():
            return False

        try:
            # Read from Agent 3 Excel
            agent3_manager = ExcelManager('agent3_llm_responses.xlsx')
            feedbacks = agent3_manager.get_all_rows()

            if not feedbacks:
                self.logger.info("No feedbacks to create drafts for")
                return True

            # Get already processed email numbers
            processed_rows = self.excel_manager.get_all_rows()
            processed_numbers = {row['email_number'] for row in processed_rows}

            # Process new feedbacks
            processed_count = 0
            for feedback in feedbacks:
                email_number = feedback.get('email_number')

                if email_number in processed_numbers:
                    continue

                if self.process_submission(email_number):
                    processed_count += 1

            log_success(self.logger, f"Draft creation completed. Created {processed_count} drafts")
            return True

        except Exception as e:
            log_error(self.logger, f"Agent execution failed: {e}", exc_info=True)
            return False


def main():
    """Main entry point for Agent 4"""
    agent = DraftCreationAgent()
    agent.run()


if __name__ == '__main__':
    main()
