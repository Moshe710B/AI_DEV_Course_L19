"""
Agent 2: Repository Analysis Service
Downloads Python files from GitHub, analyzes them, and calculates grades
"""
import os
import re
import requests
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import time

from logger_config import setup_logger, log_success, log_error
from excel_manager import ExcelManager


AGENT2_EXCEL = 'agent2_repository_analysis.xlsx'
AGENT2_HEADERS = [
    'email_number',
    'repository_name',
    'repository_url',
    'python_files_found',
    'average_lines',
    'grade',
    'analysis_timestamp',
    'download_duration_seconds',
    'analysis_duration_seconds',
    'status'
]


class RepositoryAnalysisAgent:
    """Agent responsible for analyzing GitHub repositories"""

    def __init__(self, download_dir: str = './downloaded_repos', max_threads: int = 4):
        """
        Initialize Repository Analysis Agent

        Args:
            download_dir: Directory to download Python files
            max_threads: Maximum number of download threads
        """
        self.logger = setup_logger('RepositoryAnalysis')
        self.download_dir = download_dir
        self.max_threads = max_threads
        self.excel_manager = ExcelManager(AGENT2_EXCEL)
        self.thread_local = threading.local()

        # Initialize Excel file
        self.excel_manager.initialize_workbook(AGENT2_HEADERS)

        # Create download directory
        Path(self.download_dir).mkdir(parents=True, exist_ok=True)

    def get_thread_logger(self, thread_id: int) -> object:
        """
        Get or create a logger for the current thread

        Args:
            thread_id: Thread identifier

        Returns:
            Thread-specific logger
        """
        if not hasattr(self.thread_local, 'logger'):
            self.thread_local.logger = setup_logger(f'RepositoryAnalysis-Thread-{thread_id}')
        return self.thread_local.logger

    def parse_github_url(self, url: str) -> Optional[Tuple[str, str]]:
        """
        Parse GitHub URL to extract owner and repo name

        Args:
            url: GitHub repository URL

        Returns:
            Tuple of (owner, repo) or None if invalid
        """
        pattern = r'github\.com/([^/]+)/([^/]+)'
        match = re.search(pattern, url)

        if match:
            owner = match.group(1)
            repo = match.group(2).replace('.git', '')
            return owner, repo
        return None

    def get_python_files_from_github(self, owner: str, repo: str) -> List[Dict]:
        """
        Get list of Python files from GitHub repository using API

        Args:
            owner: Repository owner
            repo: Repository name

        Returns:
            List of Python file information dictionaries
        """
        python_files = []

        try:
            # Use GitHub API to get repository contents recursively
            api_url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1'

            # Try 'main' branch first, then 'master'
            response = requests.get(api_url, timeout=30)

            if response.status_code == 404:
                api_url = f'https://api.github.com/repos/{owner}/{repo}/git/trees/master?recursive=1'
                response = requests.get(api_url, timeout=30)

            if response.status_code == 200:
                data = response.json()
                tree = data.get('tree', [])

                for item in tree:
                    if item['type'] == 'blob' and item['path'].endswith('.py'):
                        python_files.append({
                            'path': item['path'],
                            'url': item['url'],
                            'sha': item['sha']
                        })

                self.logger.info(f"Found {len(python_files)} Python files in {owner}/{repo}")
            else:
                self.logger.error(f"Failed to fetch repository tree: {response.status_code}")

        except Exception as e:
            log_error(self.logger, f"Error fetching Python files from GitHub: {e}", exc_info=True)

        return python_files

    def download_python_file(self, owner: str, repo: str, file_info: Dict,
                            repo_dir: str, thread_id: int) -> Optional[str]:
        """
        Download a single Python file

        Args:
            owner: Repository owner
            repo: Repository name
            file_info: File information dictionary
            repo_dir: Local directory to save file
            thread_id: Thread identifier

        Returns:
            Local file path if successful, None otherwise
        """
        thread_logger = self.get_thread_logger(thread_id)

        try:
            file_path = file_info['path']
            raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/main/{file_path}"

            # Try main branch first
            response = requests.get(raw_url, timeout=30)

            if response.status_code == 404:
                # Try master branch
                raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/master/{file_path}"
                response = requests.get(raw_url, timeout=30)

            if response.status_code == 200:
                # Create local path
                local_path = os.path.join(repo_dir, file_path)
                os.makedirs(os.path.dirname(local_path), exist_ok=True)

                # Write file
                with open(local_path, 'wb') as f:
                    f.write(response.content)

                thread_logger.info(f"Downloaded: {file_path}")
                return local_path
            else:
                thread_logger.error(f"Failed to download {file_path}: {response.status_code}")
                return None

        except Exception as e:
            thread_logger.error(f"Error downloading {file_info['path']}: {e}")
            return None

    def count_lines_in_file(self, file_path: str) -> int:
        """
        Count lines of code in a Python file

        Args:
            file_path: Path to Python file

        Returns:
            Number of lines
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                return len(lines)
        except Exception as e:
            self.logger.error(f"Error counting lines in {file_path}: {e}")
            return 0

    def calculate_grade(self, average_lines: float, target_lines: int = 200) -> float:
        """
        Calculate grade based on average line count

        Args:
            average_lines: Average lines of code per file
            target_lines: Target line count (default: 200)

        Returns:
            Grade on 0-10 scale
        """
        deviation = abs(average_lines - target_lines)

        if deviation == 0:
            grade = 10.0
        elif deviation <= 20:
            grade = 10.0 - (deviation / 20) * 1.5
        elif deviation <= 50:
            grade = 8.5 - ((deviation - 20) / 30) * 2.5
        elif deviation <= 100:
            grade = 6.0 - ((deviation - 50) / 50) * 3.0
        elif deviation <= 200:
            grade = 3.0 - ((deviation - 100) / 100) * 2.0
        else:
            grade = 1.0

        return round(grade, 2)

    def analyze_repository(self, email_number: int, github_url: str) -> bool:
        """
        Analyze a GitHub repository

        Args:
            email_number: Email number from Agent 1
            github_url: GitHub repository URL

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"Analyzing repository for email #{email_number}: {github_url}")

        start_time = time.time()

        # Parse GitHub URL
        parsed = self.parse_github_url(github_url)
        if not parsed:
            log_error(self.logger, f"Invalid GitHub URL: {github_url}")
            return False

        owner, repo = parsed
        repo_name = f"{owner}/{repo}"

        # Create repository directory
        repo_dir = os.path.join(self.download_dir, f"{owner}_{repo}")
        Path(repo_dir).mkdir(parents=True, exist_ok=True)

        # Get Python files list
        python_files = self.get_python_files_from_github(owner, repo)

        if not python_files:
            self.logger.warning(f"No Python files found in {repo_name}")
            return False

        # Download Python files using multi-threading
        download_start = time.time()
        downloaded_files = []

        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {
                executor.submit(
                    self.download_python_file,
                    owner, repo, file_info, repo_dir, i
                ): file_info
                for i, file_info in enumerate(python_files)
            }

            for future in as_completed(futures):
                result = future.result()
                if result:
                    downloaded_files.append(result)

        download_duration = time.time() - download_start

        if not downloaded_files:
            log_error(self.logger, f"Failed to download any Python files from {repo_name}")
            return False

        # Count lines in each file
        analysis_start = time.time()
        line_counts = []

        for file_path in downloaded_files:
            lines = self.count_lines_in_file(file_path)
            line_counts.append(lines)
            self.logger.debug(f"{os.path.basename(file_path)}: {lines} lines")

        # Calculate average
        total_lines = sum(line_counts)
        average_lines = total_lines / len(line_counts) if line_counts else 0

        # Calculate grade
        grade = self.calculate_grade(average_lines)

        analysis_duration = time.time() - analysis_start
        total_duration = time.time() - start_time

        # Save to Excel
        excel_data = {
            'email_number': email_number,
            'repository_name': repo_name,
            'repository_url': github_url,
            'python_files_found': len(downloaded_files),
            'average_lines': round(average_lines, 2),
            'grade': grade,
            'analysis_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'download_duration_seconds': round(download_duration, 2),
            'analysis_duration_seconds': round(analysis_duration, 2),
            'status': 'COMPLETED'
        }

        if self.excel_manager.add_row(excel_data, AGENT2_HEADERS):
            log_success(
                self.logger,
                f"Analysis completed for email #{email_number}: "
                f"{len(downloaded_files)} files, {average_lines:.2f} avg lines, grade: {grade}/10"
            )
            return True
        else:
            log_error(self.logger, f"Failed to save analysis results for email #{email_number}")
            return False

    def run(self) -> bool:
        """
        Run the repository analysis agent

        Returns:
            True if successful, False otherwise
        """
        self.logger.info("Starting repository analysis process")

        try:
            # Read from Agent 1 Excel
            agent1_manager = ExcelManager('agent1_email_extraction.xlsx')
            submissions = agent1_manager.get_all_rows()

            if not submissions:
                self.logger.info("No submissions to analyze")
                return True

            # Get already processed email numbers
            processed_rows = self.excel_manager.get_all_rows()
            processed_numbers = {row['email_number'] for row in processed_rows}

            # Process new submissions
            processed_count = 0
            for submission in submissions:
                email_number = submission.get('email_number')
                github_url = submission.get('github_url')

                if email_number in processed_numbers:
                    continue

                if github_url:
                    if self.analyze_repository(email_number, github_url):
                        processed_count += 1

            log_success(self.logger, f"Repository analysis completed. Processed {processed_count} repositories")
            return True

        except Exception as e:
            log_error(self.logger, f"Agent execution failed: {e}", exc_info=True)
            return False


def main():
    """Main entry point for Agent 2"""
    agent = RepositoryAnalysisAgent()
    agent.run()


if __name__ == '__main__':
    main()
