# GitHub Exercise Auto-Grading System

A comprehensive multi-agent system for automatically grading student GitHub submissions, generating personalized feedback, and creating draft email responses.

**Pure Python CLI Application** - No config files or batch scripts needed!

![CLI Interface](All%20Agents%20CLI_Main.jpg)

## Overview

This system automates the entire workflow of reviewing student coding exercises:
1. **Agent 1** monitors Gmail for new submissions and extracts GitHub repository URLs
2. **Agent 2** downloads and analyzes Python files from repositories, calculating grades
3. **Agent 3** generates personalized feedback using OpenAI based on performance
4. **Agent 4** creates draft email responses in Gmail with detailed feedback

## Features

- **Pure Python CLI**: Everything runs through a single Python command
- **Multi-Agent Architecture**: Four specialized agents working sequentially
- **Intelligent Grading**: Automatic scoring based on code quality metrics
- **Personalized Feedback**: Grade-appropriate responses (Trump-style praise, professional feedback, or critical review)
- **Multi-threaded Downloads**: Fast parallel processing of repository files
- **Excel Data Tracking**: Each agent maintains its own Excel file for complete audit trail
- **Interactive Menu**: Color-coded CLI with easy navigation
- **Optional GUI**: tkinter-based UI available ([main_ui.py](main_ui.py))
- **System Reset**: One-click cleanup of all generated data

![Optional GUI](All%20Agents%20UI.jpg)

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Credentials
1. Create a `Secrets` folder in the project root
2. Add your Gmail credentials JSON file as `gmail_credentials.json`
3. Add your OpenAI API key file as `openapi_key.txt` (just the key, no prefix)

### 3. Configure Gmail Label
1. Log into Gmail account: **bpk55555@gmail.com**
2. Create a label named **"EX19"**
3. Apply this label to student submission emails

### 4. Run the CLI
```bash
python cli_main.py
```

That's it! No config files or batch scripts needed.

## System Architecture

```
Gmail (EX19 label)
    ↓
Agent 1: Email Extraction
    ↓
Agent 2: Repository Analysis (Multi-threaded)
    ↓
Agent 3: LLM Response Generation (OpenAI API)
    ↓
Agent 4: Gmail Draft Creation
```

## CLI Interface

When you run `python cli_main.py`, you'll see an interactive menu:

```
==========================================
GitHub Exercise Auto-Grading System
Multi-Agent Workflow Control
==========================================

Available Commands:
  1. Run Agent 1: Email Extraction
  2. Run Agent 2: Repository Analysis
  3. Run Agent 3: LLM Feedback Generation
  4. Run Agent 4: Gmail Draft Creation
  5. Run All Agents (1 → 2 → 3 → 4)
  6. RESET - Clear All Data & Downloads
  7. System Status
  8. Validate Setup
  9. Help
  0. Exit
```

### CLI Features:
- **Color-coded output** - Green for success, red for errors, yellow for warnings
- **Interactive menu** - Number-based selection (0-9)
- **System validation** - Checks if setup is complete (option 8)
- **Status display** - Shows current system state (option 7)
- **Built-in help** - Quick help system (option 9)

## Agent Screenshots

### Agent 2: Repository Analysis
Multi-threaded download and analysis of Python files:

![Agent 2 Downloads](Agent%202%20Downloaded_repos_PIC.jpg)

### Agent 3: OpenAI Feedback Generation
Generates personalized feedback with different tones based on grades:

![Agent 3 Fixed](Agent%203%20Error%20Fixed.jpg)
![Agent 3 OpenAI](Agent%203%20corrected%20with%20OpenAI%20API%20Key.jpg)

### Agent 4: Gmail Draft Creation
Creates detailed draft emails with feedback:

![Agent 4 Drafts](Agent%204%20creating%20ALL%20Draft.jpg)
![Agent 4 Detail](Agent%204%20Detailed%20Fedback%20Draft%20Email.jpg)

## Usage Examples

### Run Single Agent
```bash
python cli_main.py
# Then press 1 for Agent 1, 2 for Agent 2, etc.
```

### Run All Agents
```bash
python cli_main.py
# Then press 5 to run full workflow
```

### Check System Status
```bash
python cli_main.py
# Then press 7 to see current status
```

### Reset Everything
```bash
python cli_main.py
# Then press 6 to reset system
```

### Alternative: Graphical UI
If you prefer a GUI:
```bash
python main_ui.py
```

### Running Agents Individually
```bash
python agent1_email_extraction.py
python agent2_repository_analysis.py
python agent3_llm_response.py
python agent4_draft_creation.py
```

## Grading Algorithm

Grades are calculated based on the **average lines of code** per Python file:

- **Target**: 200 lines per file
- **Grade Scale**: 0-10

### Grade Distribution:
- **10.0**: Exactly 200 average lines
- **9.0-9.9**: 180-220 average lines (±20 lines)
- **8.0-8.9**: 160-240 average lines (±40 lines)
- **7.0-7.9**: 140-260 average lines (±60 lines)
- **6.0-6.9**: 120-280 average lines (±80 lines)
- **5.0-5.9**: 100-300 average lines (±100 lines)
- **0-4.9**: <100 or >300 average lines

## Feedback Tones

The system generates feedback in three different tones based on grade:

### Grade 9-10: Trump-Style Praise
- Enthusiastic, superlative language
- "Tremendous," "Fantastic," "Incredible," "Winner"
- Celebrates excellent work

### Grade 7-8.9: Professional Feedback
- Constructive and balanced
- Acknowledges strengths
- Provides specific improvement suggestions

### Grade Below 7: Critical Review
- Direct and harsh
- Emphasizes disappointment
- Demands substantial improvement

## Excel Files Generated

Each agent creates its own Excel file:

1. **agent1_email_extraction.xlsx** - Email metadata and GitHub URLs
2. **agent2_repository_analysis.xlsx** - Repository analysis results and grades
3. **agent3_llm_responses.xlsx** - Generated feedback sentences
4. **agent4_draft_tracking.xlsx** - Draft email information

## Directory Structure

```
L19 - HW - MultiAgent/
│
├── cli_main.py                     # CLI Application (START HERE!)
├── config_settings.py              # Pure Python configuration
│
├── main_ui.py                      # Optional GUI Control Panel
├── agent1_email_extraction.py      # Email Extraction Agent
├── agent2_repository_analysis.py   # Repository Analysis Agent
├── agent3_llm_response.py          # LLM Response Agent
├── agent4_draft_creation.py        # Draft Creation Agent
├── excel_manager.py                # Excel file utilities
├── logger_config.py                # Logging configuration
│
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── setup_instructions.md           # Detailed setup guide
├── QUICKSTART.md                   # Quick start guide
│
├── Secrets/                        # API credentials (create this)
│   ├── gmail_credentials.json
│   ├── openapi_key.txt
│   └── claude_api_key.txt (optional)
│
├── logs/                           # Log files (auto-created)
├── downloaded_repos/               # Downloaded Python files (auto-created)
│
└── *.xlsx                          # Excel data files (auto-created)
```

## Configuration

All configuration is in pure Python. Edit [config_settings.py](config_settings.py) to customize:

```python
class Config:
    # Gmail Configuration
    GMAIL_ACCOUNT = "bpk55555@gmail.com"
    GMAIL_LABEL = "EX19"

    # Threading
    MAX_WORKER_THREADS = 4

    # Grading
    TARGET_LINE_COUNT = 200

    # LLM Settings (OpenAI)
    LLM_MODEL = "gpt-4o-mini"  # Options: gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-3.5-turbo
    LLM_MAX_TOKENS = 1000
    LLM_TEMPERATURE = 0.7

    # ... and more
```

No YAML files needed - everything is Python!

## Installation Steps

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Create Secrets Folder
```bash
mkdir Secrets
```

### Step 3: Add Gmail Credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download and save as `Secrets/gmail_credentials.json`

### Step 4: Add OpenAI API Key
1. Get API key from [OpenAI Platform](https://platform.openai.com/)
2. Create a file `Secrets/openapi_key.txt`
3. Paste ONLY the API key (no prefix like `OPENAI_API_KEY=`)

Example `openapi_key.txt`:
```
sk-proj-abc123...xyz
```

### Step 5: Configure Gmail
1. Log into Gmail: **bpk55555@gmail.com**
2. Create a label: **"EX19"**
3. Apply this label to student submission emails

### Step 6: Run
```bash
python cli_main.py
```

## Logging

Each agent maintains separate log files in the `logs/` directory:

- `emailextraction.log`
- `repositoryanalysis.log`
- `llmresponse.log`
- `draftcreation.log`

Multi-threaded downloads create individual thread logs for debugging.

## API Requirements

### Gmail API
**Target Account:** bpk55555@gmail.com
**Label:** EX19

**Scopes Required:**
- `https://www.googleapis.com/auth/gmail.readonly` (read emails)
- `https://www.googleapis.com/auth/gmail.modify` (mark as read)
- `https://www.googleapis.com/auth/gmail.compose` (create drafts)

**Authentication:**
- OAuth 2.0 credentials
- JSON key file in `./Secrets/gmail_credentials.json`

### GitHub API
- Public repository access only
- No authentication required for public repos
- Direct file download (no Git clone needed)

### OpenAI API
**Model:** `gpt-4o-mini` (recommended) or `gpt-4o`, `gpt-4-turbo`, `gpt-3.5-turbo`

**API Key:**
- Stored in `./Secrets/openapi_key.txt`
- Plain text, no prefix

## Troubleshooting

### "Credentials file not found"
Create `Secrets/` folder and add `gmail_credentials.json`

### "API key file not found"
Add `openapi_key.txt` to `Secrets/` folder with just the key

### "No emails found"
- Check emails have "EX19" label
- Verify Gmail account is correct
- Emails can be read or unread (agent processes all)

### "No GitHub URL found"
- Ensure URL is in email subject or body
- Supported format: `https://github.com/username/repo`
- Also works with `.git` extension

### Colors not showing in Windows
Run in Windows Terminal or PowerShell for best color support

### Agent 3 OpenAI errors
- Verify API key has no prefix or comments
- File should contain ONLY the API key
- Check you have credits in your OpenAI account

### Agent 4 authentication errors
- Delete `token.json` and re-authenticate
- Ensure all three Gmail scopes are granted

## Advanced Configuration

Edit `config_settings.py` to customize:

```python
# Change target line count
TARGET_LINE_COUNT = 250

# Adjust threading
MAX_WORKER_THREADS = 8

# Switch OpenAI model
LLM_MODEL = "gpt-4o"  # More capable but more expensive

# Change Gmail label
GMAIL_LABEL = "HOMEWORK"
```

## Technical Stack

### Programming Language
- **Python 3.10+**

### Key Libraries
- **Gmail API**: `google-auth`, `google-auth-oauthlib`, `google-api-python-client`
- **Excel**: `openpyxl`
- **OpenAI API**: `openai`
- **HTTP Requests**: `requests`
- **Threading**: `concurrent.futures.ThreadPoolExecutor` (built-in)
- **Logging**: `logging` (built-in)

### Development Environment
- **Version Control**: Git
- **Dependency Management**: `pip` with `requirements.txt`
- **Configuration**: Pure Python (no external config files)
- **Interface**: CLI with color-coded output (cross-platform)

## Benefits of Pure Python CLI

✅ **No external config files** - All settings in Python code
✅ **No batch scripts** - Single command to run
✅ **Cross-platform** - Works on Windows, Mac, Linux
✅ **Easy to debug** - All code in one language
✅ **Version control friendly** - No binary or complex config files
✅ **Interactive** - Menu-driven interface
✅ **Color-coded output** - Easy to see status at a glance

## Future Enhancements

- Code quality analysis (PEP 8 compliance)
- Plagiarism detection
- Multi-language support (JavaScript, Java, C++)
- Student web portal
- Instructor override capabilities
- Analytics dashboard

## Support

For issues or questions:
1. Run `python cli_main.py` and select option 8 (Validate Setup)
2. Check log files in `logs/` directory
3. Review terminal output (color-coded for easy debugging)
4. Verify all credentials are configured correctly
5. Ensure all dependencies are installed

## Security Notes

- **Never commit** the `Secrets/` folder to version control
- Add `Secrets/` to `.gitignore`
- Store API keys securely
- Use least-privilege Gmail permissions
- OpenAI API keys should be plain text, no comments or prefixes

## License

This project is for educational purposes. Use in accordance with your institution's policies.

## Credits

Developed for AI Development Course - L19 Homework
Multi-Agent Auto-Grading System

---

**Quick Start**: `python cli_main.py`
**Version**: 2.0 (Pure Python CLI with OpenAI)
**Last Updated**: November 2024
