# Quick Start Guide

Get up and running in 3 minutes!

## Step 1: Install Dependencies (30 seconds)

```bash
pip install -r requirements.txt
```

## Step 2: Set Up Credentials (1 minute)

1. Create `Secrets` folder:
   ```bash
   mkdir Secrets
   ```

2. Add two files to the `Secrets` folder:
   - `gmail_credentials.json` - Your Gmail API credentials
   - `claude_api_key.txt` - Your Claude API key (plain text)

## Step 3: Configure Gmail (1 minute)

1. Log into Gmail: **bpk55555@gmail.com**
2. Create a label: **"EX19"**
3. Apply this label to student submission emails

## Step 4: Run! (10 seconds)

```bash
python cli_main.py
```

## That's It!

You'll see a menu like this:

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

## First Time Use

1. Press **8** to validate your setup
2. Press **5** to run all agents
3. Check your Gmail drafts for results!

## Need Help?

- Press **9** in the CLI for help
- See [README.md](README.md) for full documentation
- See [setup_instructions.md](setup_instructions.md) for detailed setup

---

**That's all you need!** No config files, no batch scripts, just Python! 🐍
