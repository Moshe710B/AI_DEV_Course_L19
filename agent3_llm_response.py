"""
Agent 3: LLM Response Generation Service
Generates personalized feedback using OpenAI API based on grades
"""
import os
import time
from datetime import datetime
from typing import Dict, List, Optional
from openai import OpenAI

from logger_config import setup_logger, log_success, log_error
from excel_manager import ExcelManager


AGENT3_EXCEL = 'agent3_llm_responses.xlsx'
AGENT3_HEADERS = [
    'email_number',
    'feedback_sentence_1',
    'feedback_sentence_2',
    'feedback_sentence_3',
    'feedback_sentence_4',
    'feedback_sentence_5',
    'feedback_sentence_6',
    'feedback_sentence_7',
    'feedback_sentence_8',
    'feedback_sentence_9',
    'feedback_sentence_10',
    'llm_model',
    'tokens_used',
    'generation_timestamp',
    'generation_duration_seconds',
    'status'
]


class LLMResponseAgent:
    """Agent responsible for generating feedback using LLM"""

    def __init__(self, api_key_path: str = './Secrets/openapi_key.txt',
                 model: str = 'gpt-4o-mini'):
        """
        Initialize LLM Response Agent

        Args:
            api_key_path: Path to OpenAI API key file
            model: OpenAI model to use (gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo)
        """
        self.logger = setup_logger('LLMResponse')
        self.api_key_path = api_key_path
        self.model = model
        self.excel_manager = ExcelManager(AGENT3_EXCEL)
        self.client = None

        # Initialize Excel file
        self.excel_manager.initialize_workbook(AGENT3_HEADERS)

    def load_api_key(self) -> bool:
        """
        Load OpenAI API key from file

        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(self.api_key_path):
                log_error(self.logger, f"API key file not found: {self.api_key_path}")
                return False

            with open(self.api_key_path, 'r') as f:
                api_key = f.read().strip()

            self.client = OpenAI(api_key=api_key)
            log_success(self.logger, "OpenAI API key loaded successfully")
            return True

        except Exception as e:
            log_error(self.logger, f"Failed to load API key: {e}", exc_info=True)
            return False

    def create_prompt(self, grade: float, average_lines: float) -> str:
        """
        Create grade-appropriate prompt for OpenAI

        Args:
            grade: Grade on 0-10 scale
            average_lines: Average lines of code per file

        Returns:
            Prompt string
        """
        target_lines = 200

        if grade >= 9.0:
            # Donald Trump Flavor - Excellent
            prompt = f"""The student submitted a GitHub repository with {average_lines:.1f} average lines of Python code per file and received a grade of {grade}/10. This is TREMENDOUS work, absolutely FANTASTIC!

Provide exactly 10 feedback sentences in the style of Donald Trump that:
1. Uses superlatives like "tremendous," "fantastic," "best," "incredible," "winner"
2. Congratulates them enthusiastically on meeting the line count target
3. Makes them feel like a champion
4. Encourages continued excellence with bold, confident language

Format your response as exactly 10 numbered sentences, one per line."""

        elif grade >= 7.0:
            # Normal Feedback - Good
            prompt = f"""The student submitted {average_lines:.1f} average lines of Python code per file (target: {target_lines} lines) and received a grade of {grade}/10. This is solid work with room for improvement.

Provide exactly 10 feedback sentences with professional constructive feedback that:
1. Acknowledges their strong effort
2. Gently notes the deviation from target
3. Provides specific suggestions for calibration
4. Maintains positive and encouraging tone

Format your response as exactly 10 numbered sentences, one per line."""

        else:
            # Insulting and Very Critical
            prompt = f"""The student submitted {average_lines:.1f} average lines of Python code per file (target: {target_lines} lines) and received a grade of {grade}/10. This submission is unacceptable and shows lack of effort or understanding.

Provide exactly 10 harsh, critical feedback sentences that:
1. Clearly states the disappointment with the submission
2. Points out the significant deviation from requirements
3. Questions the effort and attention to detail
4. Demands substantial improvement and revision
5. Uses critical language to emphasize the poor performance

Format your response as exactly 10 numbered sentences, one per line."""

        return prompt

    def parse_sentences(self, response_text: str) -> List[str]:
        """
        Parse response text into exactly 10 sentences

        Args:
            response_text: LLM response text

        Returns:
            List of 10 sentences
        """
        # Split by lines and filter out empty lines
        lines = [line.strip() for line in response_text.split('\n') if line.strip()]

        # Remove numbering if present (1., 2., etc.)
        sentences = []
        for line in lines:
            # Remove leading numbers and periods
            if line and line[0].isdigit():
                # Find the first non-digit, non-period, non-space character
                start_idx = 0
                for i, char in enumerate(line):
                    if not (char.isdigit() or char in '.):' or char.isspace()):
                        start_idx = i
                        break
                line = line[start_idx:].strip()

            if line:
                sentences.append(line)

        # Ensure we have exactly 10 sentences
        if len(sentences) < 10:
            # Pad with empty strings
            sentences.extend([''] * (10 - len(sentences)))
        elif len(sentences) > 10:
            # Truncate to 10
            sentences = sentences[:10]

        return sentences

    def generate_feedback(self, email_number: int, grade: float, average_lines: float) -> bool:
        """
        Generate feedback for a submission

        Args:
            email_number: Email number from Agent 1
            grade: Grade from Agent 2
            average_lines: Average lines from Agent 2

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"Generating feedback for email #{email_number}, grade: {grade}/10")

        start_time = time.time()

        try:
            # Create prompt
            prompt = self.create_prompt(grade, average_lines)

            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an experienced programming instructor providing feedback on student coding exercises."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )

            duration = time.time() - start_time

            # Extract response text
            response_text = response.choices[0].message.content

            # Parse into sentences
            sentences = self.parse_sentences(response_text)

            # Get token usage
            tokens_used = response.usage.total_tokens

            # Prepare Excel data
            excel_data = {
                'email_number': email_number,
                'feedback_sentence_1': sentences[0],
                'feedback_sentence_2': sentences[1],
                'feedback_sentence_3': sentences[2],
                'feedback_sentence_4': sentences[3],
                'feedback_sentence_5': sentences[4],
                'feedback_sentence_6': sentences[5],
                'feedback_sentence_7': sentences[6],
                'feedback_sentence_8': sentences[7],
                'feedback_sentence_9': sentences[8],
                'feedback_sentence_10': sentences[9],
                'llm_model': self.model,
                'tokens_used': tokens_used,
                'generation_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'generation_duration_seconds': round(duration, 2),
                'status': 'COMPLETED'
            }

            # Save to Excel
            if self.excel_manager.add_row(excel_data, AGENT3_HEADERS):
                log_success(
                    self.logger,
                    f"Feedback generated for email #{email_number}: {tokens_used} tokens, {duration:.2f}s"
                )
                return True
            else:
                log_error(self.logger, f"Failed to save feedback for email #{email_number}")
                return False

        except Exception as e:
            log_error(self.logger, f"Error generating feedback for email #{email_number}: {e}", exc_info=True)
            return False

    def run(self) -> bool:
        """
        Run the LLM response generation agent

        Returns:
            True if successful, False otherwise
        """
        self.logger.info("Starting LLM response generation process")

        if not self.load_api_key():
            return False

        try:
            # Read from Agent 2 Excel
            agent2_manager = ExcelManager('agent2_repository_analysis.xlsx')
            analyses = agent2_manager.get_all_rows()

            if not analyses:
                self.logger.info("No analyses to generate feedback for")
                return True

            # Get already processed email numbers
            processed_rows = self.excel_manager.get_all_rows()
            processed_numbers = {row['email_number'] for row in processed_rows}

            # Process new analyses
            processed_count = 0
            for analysis in analyses:
                email_number = analysis.get('email_number')
                grade = analysis.get('grade')
                average_lines = analysis.get('average_lines')

                if email_number in processed_numbers:
                    continue

                if grade is not None and average_lines is not None:
                    if self.generate_feedback(email_number, float(grade), float(average_lines)):
                        processed_count += 1

                    # Add small delay to respect API rate limits
                    time.sleep(1)

            log_success(self.logger, f"LLM response generation completed. Generated {processed_count} feedbacks")
            return True

        except Exception as e:
            log_error(self.logger, f"Agent execution failed: {e}", exc_info=True)
            return False


def main():
    """Main entry point for Agent 3"""
    agent = LLMResponseAgent()
    agent.run()


if __name__ == '__main__':
    main()
