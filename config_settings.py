"""
Configuration Settings
All system configuration in pure Python
"""
import os


class Config:
    """System configuration settings"""

    # Gmail Configuration
    GMAIL_ACCOUNT = "bpk55555@gmail.com"
    GMAIL_LABEL = "EX19"
    GMAIL_CREDENTIALS_PATH = "./Secrets/gmail_credentials.json"

    # API Keys
    OPENAI_API_KEY_PATH = "./Secrets/openapi_key.txt"
    CLAUDE_API_KEY_PATH = "./Secrets/claude_api_key.txt"  # Alternative

    # Directories
    LOG_DIRECTORY = "./logs"
    DOWNLOAD_DIRECTORY = "./downloaded_repos"
    SECRETS_DIRECTORY = "./Secrets"

    # Excel Files
    AGENT1_EXCEL = "agent1_email_extraction.xlsx"
    AGENT2_EXCEL = "agent2_repository_analysis.xlsx"
    AGENT3_EXCEL = "agent3_llm_responses.xlsx"
    AGENT4_EXCEL = "agent4_draft_tracking.xlsx"

    # Threading
    MAX_WORKER_THREADS = 4

    # Grading
    TARGET_LINE_COUNT = 200
    GRADING_ALGORITHM_VERSION = "v1"

    # LLM Settings (OpenAI)
    LLM_MODEL = "gpt-4o-mini"  # Options: gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo
    LLM_MAX_TOKENS = 1000
    LLM_TEMPERATURE = 0.7

    # Retry Configuration
    MAX_RETRIES = 3
    RETRY_DELAY_SECONDS = 5

    # Logging
    LOG_LEVEL = "INFO"
    LOG_RETENTION_DAYS = 30

    # Agent Settings
    EMAIL_POLL_INTERVAL_SECONDS = 300
    EMAIL_BATCH_SIZE = 10
    CLONE_TIMEOUT_SECONDS = 120
    MAX_REPO_SIZE_MB = 500
    DRAFT_MODE = True  # True for draft, False to send immediately

    @classmethod
    def get_all_excel_files(cls):
        """Get list of all Excel files"""
        return [
            cls.AGENT1_EXCEL,
            cls.AGENT2_EXCEL,
            cls.AGENT3_EXCEL,
            cls.AGENT4_EXCEL
        ]

    @classmethod
    def validate_setup(cls):
        """
        Validate that all required directories and files exist

        Returns:
            Tuple of (is_valid, list_of_missing_items)
        """
        missing = []

        # Check directories
        if not os.path.exists(cls.SECRETS_DIRECTORY):
            missing.append(f"Directory: {cls.SECRETS_DIRECTORY}")

        # Check credential files
        if not os.path.exists(cls.GMAIL_CREDENTIALS_PATH):
            missing.append(f"File: {cls.GMAIL_CREDENTIALS_PATH}")

        if not os.path.exists(cls.OPENAI_API_KEY_PATH):
            missing.append(f"File: {cls.OPENAI_API_KEY_PATH}")

        return (len(missing) == 0, missing)
