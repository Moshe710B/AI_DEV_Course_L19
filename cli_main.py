"""
CLI Main Application
Pure Python command-line interface for the Auto-Grading System
"""
import os
import sys
import shutil
from pathlib import Path
from datetime import datetime

from agent1_email_extraction import EmailExtractionAgent
from agent2_repository_analysis import RepositoryAnalysisAgent
from agent3_llm_response import LLMResponseAgent
from agent4_draft_creation import DraftCreationAgent
from config_settings import Config


# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header():
    """Print application header"""
    print("\n" + "=" * 70)
    print(Colors.HEADER + Colors.BOLD + "GitHub Exercise Auto-Grading System" + Colors.ENDC)
    print("Multi-Agent Workflow Control")
    print("=" * 70 + "\n")


def print_menu():
    """Print main menu"""
    print(Colors.OKBLUE + "\nAvailable Commands:" + Colors.ENDC)
    print("  1. Run Agent 1: Email Extraction")
    print("  2. Run Agent 2: Repository Analysis")
    print("  3. Run Agent 3: LLM Feedback Generation")
    print("  4. Run Agent 4: Gmail Draft Creation")
    print("  " + Colors.OKGREEN + "5. Run All Agents (1 → 2 → 3 → 4)" + Colors.ENDC)
    print("  " + Colors.WARNING + "6. RESET - Clear All Data & Downloads" + Colors.ENDC)
    print("  7. System Status")
    print("  8. Validate Setup")
    print("  9. Help")
    print("  0. Exit")
    print()


def print_success(message):
    """Print success message"""
    print(Colors.OKGREEN + "✓ " + message + Colors.ENDC)


def print_error(message):
    """Print error message"""
    print(Colors.FAIL + "✗ " + message + Colors.ENDC)


def print_warning(message):
    """Print warning message"""
    print(Colors.WARNING + "⚠ " + message + Colors.ENDC)


def print_info(message):
    """Print info message"""
    print(Colors.OKCYAN + "ℹ " + message + Colors.ENDC)


def validate_setup():
    """Validate system setup"""
    print(Colors.BOLD + "\nValidating System Setup..." + Colors.ENDC)
    print("-" * 50)

    is_valid, missing = Config.validate_setup()

    if is_valid:
        print_success("All required files and directories are present!")
        print_info(f"Gmail credentials: {Config.GMAIL_CREDENTIALS_PATH}")
        print_info(f"Claude API key: {Config.CLAUDE_API_KEY_PATH}")
        print_info(f"Target Gmail: {Config.GMAIL_ACCOUNT}")
        print_info(f"Gmail label: {Config.GMAIL_LABEL}")
        return True
    else:
        print_error("Setup incomplete! Missing items:")
        for item in missing:
            print(f"  - {item}")
        print("\n" + Colors.WARNING + "Please complete setup before running agents." + Colors.ENDC)
        print("See setup_instructions.md for details.")
        return False


def run_agent1():
    """Run Agent 1: Email Extraction"""
    print("\n" + Colors.BOLD + "Running Agent 1: Email Extraction" + Colors.ENDC)
    print("-" * 50)

    try:
        agent = EmailExtractionAgent(
            credentials_path=Config.GMAIL_CREDENTIALS_PATH,
            gmail_label=Config.GMAIL_LABEL
        )

        if agent.run():
            print_success("Agent 1 completed successfully")
            return True
        else:
            print_error("Agent 1 failed")
            return False
    except Exception as e:
        print_error(f"Agent 1 error: {e}")
        return False


def run_agent2():
    """Run Agent 2: Repository Analysis"""
    print("\n" + Colors.BOLD + "Running Agent 2: Repository Analysis" + Colors.ENDC)
    print("-" * 50)

    try:
        agent = RepositoryAnalysisAgent(
            download_dir=Config.DOWNLOAD_DIRECTORY,
            max_threads=Config.MAX_WORKER_THREADS
        )

        if agent.run():
            print_success("Agent 2 completed successfully")
            return True
        else:
            print_error("Agent 2 failed")
            return False
    except Exception as e:
        print_error(f"Agent 2 error: {e}")
        return False


def run_agent3():
    """Run Agent 3: LLM Response Generation"""
    print("\n" + Colors.BOLD + "Running Agent 3: LLM Response Generation" + Colors.ENDC)
    print("-" * 50)

    try:
        agent = LLMResponseAgent(
            api_key_path=Config.OPENAI_API_KEY_PATH,
            model=Config.LLM_MODEL
        )

        if agent.run():
            print_success("Agent 3 completed successfully")
            return True
        else:
            print_error("Agent 3 failed")
            return False
    except Exception as e:
        print_error(f"Agent 3 error: {e}")
        return False


def run_agent4():
    """Run Agent 4: Gmail Draft Creation"""
    print("\n" + Colors.BOLD + "Running Agent 4: Gmail Draft Creation" + Colors.ENDC)
    print("-" * 50)

    try:
        agent = DraftCreationAgent(
            credentials_path=Config.GMAIL_CREDENTIALS_PATH
        )

        if agent.run():
            print_success("Agent 4 completed successfully")
            return True
        else:
            print_error("Agent 4 failed")
            return False
    except Exception as e:
        print_error(f"Agent 4 error: {e}")
        return False


def run_all_agents():
    """Run all agents sequentially"""
    print("\n" + Colors.BOLD + Colors.OKGREEN + "Running Full Workflow: All Agents (1 → 2 → 3 → 4)" + Colors.ENDC)
    print("=" * 70)

    start_time = datetime.now()

    # Agent 1
    print_info("Step 1/4: Email Extraction")
    if not run_agent1():
        print_error("Workflow stopped due to Agent 1 failure")
        return

    # Agent 2
    print_info("\nStep 2/4: Repository Analysis")
    if not run_agent2():
        print_error("Workflow stopped due to Agent 2 failure")
        return

    # Agent 3
    print_info("\nStep 3/4: LLM Response Generation")
    if not run_agent3():
        print_error("Workflow stopped due to Agent 3 failure")
        return

    # Agent 4
    print_info("\nStep 4/4: Gmail Draft Creation")
    if not run_agent4():
        print_error("Workflow stopped due to Agent 4 failure")
        return

    # Success
    duration = (datetime.now() - start_time).total_seconds()
    print("\n" + "=" * 70)
    print_success(f"Full workflow completed successfully in {duration:.2f} seconds!")
    print("=" * 70)


def reset_system():
    """Reset the system by deleting all data"""
    print("\n" + Colors.WARNING + Colors.BOLD + "SYSTEM RESET" + Colors.ENDC)
    print("-" * 50)
    print(Colors.WARNING + "This will delete:" + Colors.ENDC)
    print("  - All Excel files")
    print("  - All downloaded repositories")
    print("  - All log files")
    print()

    confirm = input(Colors.FAIL + "Are you sure? (yes/no): " + Colors.ENDC).strip().lower()

    if confirm != 'yes':
        print_info("Reset cancelled")
        return

    print("\nResetting system...")

    # Delete Excel files
    for excel_file in Config.get_all_excel_files():
        if os.path.exists(excel_file):
            try:
                os.remove(excel_file)
                print_success(f"Deleted: {excel_file}")
            except Exception as e:
                print_error(f"Failed to delete {excel_file}: {e}")

    # Delete downloaded repos
    if os.path.exists(Config.DOWNLOAD_DIRECTORY):
        try:
            shutil.rmtree(Config.DOWNLOAD_DIRECTORY)
            print_success(f"Deleted: {Config.DOWNLOAD_DIRECTORY}/")
        except Exception as e:
            print_error(f"Failed to delete downloads: {e}")

    # Clear logs
    if os.path.exists(Config.LOG_DIRECTORY):
        try:
            for log_file in Path(Config.LOG_DIRECTORY).glob('*.log'):
                os.remove(log_file)
            print_success(f"Cleared log files in {Config.LOG_DIRECTORY}/")
        except Exception as e:
            print_error(f"Failed to clear logs: {e}")

    print_success("\nSystem reset completed!")


def show_system_status():
    """Show system status"""
    print("\n" + Colors.BOLD + "System Status" + Colors.ENDC)
    print("-" * 50)

    # Check Excel files
    print(Colors.BOLD + "\nExcel Files:" + Colors.ENDC)
    for excel_file in Config.get_all_excel_files():
        if os.path.exists(excel_file):
            size = os.path.getsize(excel_file)
            print_success(f"{excel_file} ({size} bytes)")
        else:
            print_info(f"{excel_file} (not created yet)")

    # Check directories
    print(Colors.BOLD + "\nDirectories:" + Colors.ENDC)
    if os.path.exists(Config.DOWNLOAD_DIRECTORY):
        num_repos = len(list(Path(Config.DOWNLOAD_DIRECTORY).iterdir()))
        print_success(f"{Config.DOWNLOAD_DIRECTORY}/ ({num_repos} repositories)")
    else:
        print_info(f"{Config.DOWNLOAD_DIRECTORY}/ (not created yet)")

    if os.path.exists(Config.LOG_DIRECTORY):
        num_logs = len(list(Path(Config.LOG_DIRECTORY).glob('*.log')))
        print_success(f"{Config.LOG_DIRECTORY}/ ({num_logs} log files)")
    else:
        print_info(f"{Config.LOG_DIRECTORY}/ (not created yet)")

    # Configuration
    print(Colors.BOLD + "\nConfiguration:" + Colors.ENDC)
    print(f"  Gmail Account: {Config.GMAIL_ACCOUNT}")
    print(f"  Gmail Label: {Config.GMAIL_LABEL}")
    print(f"  LLM Model: {Config.LLM_MODEL}")
    print(f"  Target Lines: {Config.TARGET_LINE_COUNT}")
    print(f"  Max Threads: {Config.MAX_WORKER_THREADS}")


def show_help():
    """Show help information"""
    print("\n" + Colors.BOLD + "Help & Information" + Colors.ENDC)
    print("-" * 50)
    print("""
This system automates the grading of GitHub submissions:

1. Agent 1 monitors Gmail for submissions with the 'EX19' label
2. Agent 2 downloads and analyzes Python files from repositories
3. Agent 3 generates personalized feedback using Claude AI
4. Agent 4 creates draft email responses in Gmail

You can run agents individually or all at once.

For setup instructions, see: setup_instructions.md
For detailed documentation, see: README.md

Configuration can be modified in: config_settings.py
""")


def main():
    """Main CLI application"""
    print_header()

    # Validate setup on start
    if not validate_setup():
        print("\n" + Colors.FAIL + "Please complete setup before using the system." + Colors.ENDC)
        print("Run option 8 (Validate Setup) for details.")
        print()

    while True:
        print_menu()

        try:
            choice = input(Colors.BOLD + "Enter command (0-9): " + Colors.ENDC).strip()

            if choice == '1':
                run_agent1()

            elif choice == '2':
                run_agent2()

            elif choice == '3':
                run_agent3()

            elif choice == '4':
                run_agent4()

            elif choice == '5':
                run_all_agents()

            elif choice == '6':
                reset_system()

            elif choice == '7':
                show_system_status()

            elif choice == '8':
                validate_setup()

            elif choice == '9':
                show_help()

            elif choice == '0':
                print(Colors.OKGREEN + "\nGoodbye!" + Colors.ENDC)
                sys.exit(0)

            else:
                print_warning("Invalid choice. Please enter a number between 0-9.")

        except KeyboardInterrupt:
            print("\n" + Colors.OKGREEN + "\nGoodbye!" + Colors.ENDC)
            sys.exit(0)

        except Exception as e:
            print_error(f"Unexpected error: {e}")


if __name__ == '__main__':
    main()
