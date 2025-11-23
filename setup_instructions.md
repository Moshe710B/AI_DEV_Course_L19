# Setup Instructions

Follow these steps to get the GitHub Exercise Auto-Grading System up and running.

## Prerequisites

- Python 3.10 or higher installed
- Gmail account (bpk55555@gmail.com) with access
- Claude API account (from Anthropic)
- Git (optional, for cloning)

## Step-by-Step Setup

### 1. Install Python Dependencies

Open a terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

### 2. Create Secrets Folder

Create a folder named `Secrets` in the project root directory:

```bash
mkdir Secrets
```

### 3. Set Up Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Download the JSON file
   - Rename it to `gmail_credentials.json`
   - Move it to the `Secrets/` folder

### 4. Set Up Claude API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key
6. Create a file named `claude_api_key.txt` in the `Secrets/` folder
7. Paste the API key into this file (plain text, no quotes)

Example `claude_api_key.txt`:
```
sk-ant-api03-your-actual-key-here
```

### 5. Set Up Gmail Label

1. Log into Gmail: bpk55555@gmail.com
2. Create a new label named **"EX19"**
   - Click the gear icon > "See all settings"
   - Go to "Labels" tab
   - Click "Create new label"
   - Name it "EX19"
3. Apply this label to student submission emails

### 6. Test the Setup

Run a quick test to verify everything is configured:

```bash
python main_ui.py
```

The UI should open without errors.

### 7. First Run - Authentication

When you run Agent 1 for the first time:

1. A browser window will open
2. Log in with your Gmail account (bpk55555@gmail.com)
3. Grant the requested permissions
4. The system will save a `token.json` file for future use

## Folder Structure After Setup

```
L19 - HW - MultiAgent/
│
├── Secrets/                        ✓ You created this
│   ├── gmail_credentials.json      ✓ Gmail OAuth credentials
│   └── claude_api_key.txt          ✓ Claude API key
│
├── main_ui.py                      ✓ Already exists
├── agent1_email_extraction.py      ✓ Already exists
├── agent2_repository_analysis.py   ✓ Already exists
├── agent3_llm_response.py          ✓ Already exists
├── agent4_draft_creation.py        ✓ Already exists
├── config.yaml                     ✓ Already exists
└── requirements.txt                ✓ Already exists
```

## Testing the System

### Test Email Format

Student emails should contain:
- Subject: Any subject line
- Body: GitHub repository URL (e.g., https://github.com/username/repo)
- Label: "EX19" applied

### Test Repository

The GitHub repository should:
- Be public
- Contain at least one `.py` file
- Be accessible without authentication

### Run Test Workflow

1. Open the UI: `python main_ui.py`
2. Click "Run Agent 1: Email Extraction"
3. Check terminal output for success
4. Click "Run Agent 2: Repository Analysis"
5. Click "Run Agent 3: LLM Feedback Generation"
6. Click "Run Agent 4: Gmail Draft Creation"
7. Check Gmail drafts for the generated email

## Common Issues

### Issue: "Credentials file not found"
**Solution**: Ensure `gmail_credentials.json` is in the `Secrets/` folder

### Issue: "API key file not found"
**Solution**: Ensure `claude_api_key.txt` is in the `Secrets/` folder

### Issue: "No emails found"
**Solution**:
- Verify emails have the "EX19" label
- Check that emails are unread
- Ensure you're logged into the correct Gmail account

### Issue: "Failed to download repository"
**Solution**:
- Verify the GitHub URL is correct
- Ensure the repository is public
- Check your internet connection

### Issue: "Claude API error"
**Solution**:
- Verify API key is correct
- Check you have credits in your Anthropic account
- Review rate limits

## Configuration Options

Edit `config.yaml` to customize:

```yaml
threading:
  max_worker_threads: 4  # Adjust based on your CPU

grading:
  target_lines: 200      # Change target line count

llm_response:
  model: claude-3-5-sonnet-20241022  # Change model
```

## Next Steps

Once setup is complete:

1. Test with a sample email and repository
2. Review the generated Excel files
3. Check the draft email in Gmail
4. Adjust configuration as needed
5. Run the full workflow with real submissions

## Support

If you encounter issues:
1. Check the log files in `logs/` directory
2. Review error messages in the UI terminal
3. Verify all credentials are correct
4. Ensure all dependencies are installed

## Security Reminders

- Never commit the `Secrets/` folder to Git
- Keep API keys confidential
- Regularly rotate API keys
- Use least-privilege permissions for Gmail API

---

**Setup Complete!** You're ready to start grading submissions automatically.
