# Product Requirements Document (PRD)
## GitHub Exercise Auto-Grading System

---

## 1. Executive Summary

### 1.1 Product Overview
The GitHub Exercise Auto-Grading System is an automated multi-agent solution designed to streamline the evaluation of student coding submissions. The system monitors the Gmail account bpk55555@gmail.com with the label "EX19", extracts GitHub repository links, analyzes Python file submissions, generates personalized feedback with different tones based on grades, and creates draft email responses in Gmail. The system features a Python-based UI with buttons to control each agent phase individually or run all four agents sequentially with a single button press. A RESET button allows clearing all downloaded files and generated Excel files.

### 1.2 Business Objectives
- **Automate grading workflow**: Reduce manual effort in reviewing student submissions
- **Consistent evaluation**: Apply uniform grading criteria across all submissions
- **Timely feedback**: Generate personalized responses within minutes of submission
- **Scalability**: Handle multiple concurrent submissions efficiently using multi-threading
- **Audit trail**: Maintain comprehensive logs and Excel data tracking
- **User control**: Provide granular control over agent execution and system reset capability

### 1.3 Success Metrics
- Process 100% of submissions within 5 minutes of receipt
- Maintain 99% uptime for the agent system
- Generate contextually relevant feedback for each grade tier with appropriate tone
- Zero data loss in storage and logging systems
- Successful multi-threaded download and processing of Python files

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Gmail "GitHub Exercise"                  │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────┐
│  Agent 1: Email Extraction Service                          │
│  - Gmail API Integration                                    │
│  - Link Parsing & Validation                                │
│  - Excel Backend Storage                                    │
│  - Logging                                                  │
└────────────────┬───────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────┐
│  Agent 2: Repository Analysis Service (Multi-threaded)      │
│  - GitHub Repository Cloning                                │
│  - Python File Detection & Line Counting                    │
│  - Grading Algorithm (0-10 scale)                          │
│  - Excel Backend Storage                                    │
│  - Logging                                                  │
└────────────────┬───────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────┐
│  Agent 3: LLM Response Generation Service                   │
│  - Claude API Integration                                   │
│  - Grade-based Prompt Engineering                           │
│  - 10-Sentence Feedback Generation                          │
│  - Excel Backend Storage                                    │
│  - Logging                                                  │
└────────────────┬───────────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────────┐
│  Agent 4: Gmail Draft Creation Service                      │
│  - Gmail API Draft Creation                                 │
│  - Workflow State Management                                │
│  - Excel Backend Storage                                    │
│  - Logging                                                  │
└────────────────────────────────────────────────────────────┘
```

### 2.2 Agent Communication Flow
- **Sequential Processing**: Each agent completes its task before triggering the next
- **Data Handoff**: Excel backend serves as the shared data layer
- **Error Handling**: Failed stages log errors without blocking subsequent submissions
- **State Tracking**: Workflow service maintains processing status for each submission

---

## 3. Agent Specifications

### 3.1 Agent 1: Email Extraction Service

#### 3.1.1 Responsibilities
- Monitor Gmail account bpk55555@gmail.com with label "EX19" for new unread emails
- Extract GitHub public repository URLs from email body
- Extract email subject line for each submission
- Validate GitHub links (format and accessibility)
- Create its own Excel file with submission metadata
- Store email serial number, sender email, subject, GitHub URL, and status

#### 3.1.2 Technical Components
- **SubmissionService**: Core business logic for email processing
- **Gmail API Client**: JSON key authentication (from Secrets folder) and email retrieval
- **Repository Link Parser**: Regex-based URL extraction and validation
- **Excel Writer**: Openpyxl library for Agent 1's dedicated Excel file

#### 3.1.3 Data Outputs (Agent 1 Excel)
| Field | Type | Description |
|-------|------|-------------|
| email_number | Integer | Serial number of the email |
| student_email | String | Sender email address |
| subject | String | Email subject line |
| github_url | String | Extracted GitHub public repository URL |
| received_timestamp | DateTime | When email was received |
| processed_timestamp | DateTime | When agent processed the email |
| status | String | PENDING, PROCESSING, COMPLETED, FAILED |

#### 3.1.4 Logging Requirements
- Email retrieval attempts (success/failure)
- Number of emails processed per batch
- Invalid/missing GitHub links
- API quota usage and rate limits

---

### 3.2 Agent 2: Repository Analysis Service

#### 3.2.1 Responsibilities
- Download Python files ONLY from GitHub repositories to a subfolder in the project (no Git clone needed, no write access to Git required)
- Use multi-threaded process for downloading Python files (each thread creates its own log)
- Scan for all `.py` files in the repository
- Count lines of code for each Python file
- Calculate average line count across all Python files in the specific repository
- Apply grading algorithm (0-10 scale based on average proximity to 200 lines)
- Create its own Excel file with analysis results
- Maintain downloaded Python files in subfolder (not cleaned until RESET)

#### 3.2.2 Technical Components
- **RepositoryAnalysisService**: Core analysis orchestration
- **GitHub API Client**: Direct Python file download from public repositories (no Git clone)
- **Python File Downloader**: Multi-threaded download manager
- **Python File Scanner**: Recursive file system traversal
- **Line Counter**: File reading and line counting for each Python file
- **Grading Engine**: Average-based grading formula for score calculation
- **Multi-threading Manager**: Thread pool for parallel Python file downloads with individual thread logging

#### 3.2.3 Grading Algorithm

**Formula:**
```
target_lines = 200
average_lines = sum(all_python_file_lines) / count(python_files)
deviation = abs(average_lines - target_lines)

if deviation == 0:
    grade = 10
elif deviation <= 20:
    grade = 10 - (deviation / 20) * 1.5  # Linear decay
elif deviation <= 50:
    grade = 8.5 - ((deviation - 20) / 30) * 2.5
elif deviation <= 100:
    grade = 6 - ((deviation - 50) / 50) * 3
elif deviation <= 200:
    grade = 3 - ((deviation - 100) / 100) * 2
else:
    grade = 1
```

**Note**: Grading is based on the AVERAGE lines of code across all Python files in the repository, not the total.

**Grade Distribution:**
- 10.0: Exactly 200 average lines
- 9.0-9.9: 180-220 average lines
- 8.0-8.9: 160-240 average lines
- 7.0-7.9: 140-260 average lines
- 6.0-6.9: 120-280 average lines
- 5.0-5.9: 100-300 average lines
- 0-4.9: <100 or >300 average lines

#### 3.2.4 Multi-threading Specification
- **Thread Pool Size**: Configurable (default: 4 threads)
- **Queue Management**: Python files queued for download
- **Thread Safety**: Each thread creates its own log file
- **Error Isolation**: Thread failures don't affect other threads
- **Per-Thread Logging**: Each thread maintains individual log for its downloads

#### 3.2.5 Data Outputs (Agent 2 Excel)
| Field | Type | Description |
|-------|------|-------------|
| email_number | Integer | Links to Agent 1 email number |
| repository_name | String | GitHub repo name |
| repository_url | String | GitHub repository URL |
| python_files_found | Integer | Count of .py files |
| average_lines | Float | Average lines across all Python files |
| grade | Float | 0-10 score |
| analysis_timestamp | DateTime | When analysis completed |
| download_duration_seconds | Float | Time to download Python files |
| analysis_duration_seconds | Float | Time to analyze files |
| status | String | PENDING, PROCESSING, COMPLETED, FAILED |

#### 3.2.6 Logging Requirements
- Python file download success/failure rates per thread
- Per-file line counts
- Thread utilization metrics
- Disk space usage for downloaded Python files
- Grading calculations (audit trail)
- Individual thread logs for each download operation

---

### 3.3 Agent 3: LLM Response Generation Service

#### 3.3.1 Responsibilities
- Retrieve graded submissions from Excel backend
- Generate grade-appropriate prompts for Claude API
- Request 10-sentence personalized feedback
- Store generated responses in Excel backend
- Handle API rate limiting and retries

#### 3.3.2 Technical Components
- **LLMResponseService**: Orchestration and API management
- **Claude API Client**: Anthropic SDK integration
- **Prompt Template Engine**: Grade-tier specific templates
- **Response Validator**: Ensure 10-sentence structure
- **Excel Writer**: Store feedback text

#### 3.3.3 Prompt Engineering Strategy

**System Prompt:**
```
You are an experienced programming instructor providing feedback on student coding exercises. Generate feedback sentences based on the grade provided, with a specific tone matching the performance level.
```

**Grade-Specific Prompt Templates:**

**Grade 9-10 (Donald Trump Flavor - Excellent):**
```
The student submitted a GitHub repository with {average_lines} average lines of Python code per file and received a grade of {grade}/10. This is TREMENDOUS work, absolutely FANTASTIC! Provide feedback sentences in the style of Donald Trump that:
1. Uses superlatives like "tremendous," "fantastic," "best," "incredible," "winner"
2. Congratulates them enthusiastically on meeting the line count target
3. Makes them feel like a champion
4. Encourages continued excellence with bold, confident language
```

**Grade 7-8.9 (Normal Feedback - Good):**
```
The student submitted {average_lines} average lines of Python code per file (target: 200 lines) and received a grade of {grade}/10. This is solid work with room for improvement. Provide professional constructive feedback that:
1. Acknowledges their strong effort
2. Gently notes the deviation from target
3. Provides specific suggestions for calibration
4. Maintains positive and encouraging tone
```

**Grade Below 7 (Insulting and Very Critical):**
```
The student submitted {average_lines} average lines of Python code per file (target: 200 lines) and received a grade of {grade}/10. This submission is unacceptable and shows lack of effort or understanding. Provide harsh, critical feedback that:
1. Clearly states the disappointment with the submission
2. Points out the significant deviation from requirements
3. Questions the effort and attention to detail
4. Demands substantial improvement and revision
5. Uses critical language to emphasize the poor performance
```

#### 3.3.4 Data Outputs (Agent 3 Excel)
| Field | Type | Description |
|-------|------|-------------|
| email_number | Integer | Links to Agent 1 email number |
| feedback_sentence_1 | Text | First feedback sentence |
| feedback_sentence_2 | Text | Second feedback sentence |
| feedback_sentence_3 | Text | Third feedback sentence |
| feedback_sentence_4 | Text | Fourth feedback sentence |
| feedback_sentence_5 | Text | Fifth feedback sentence |
| feedback_sentence_6 | Text | Sixth feedback sentence |
| feedback_sentence_7 | Text | Seventh feedback sentence |
| feedback_sentence_8 | Text | Eighth feedback sentence |
| feedback_sentence_9 | Text | Ninth feedback sentence |
| feedback_sentence_10 | Text | Tenth feedback sentence |
| llm_model | String | Model version (e.g., claude-3-5-sonnet-20241022) |
| tokens_used | Integer | API token consumption |
| generation_timestamp | DateTime | When feedback was generated |
| generation_duration_seconds | Float | API response time |
| status | String | PENDING, PROCESSING, COMPLETED, FAILED |

#### 3.3.5 Logging Requirements
- API call success/failure rates
- Token usage per request and daily totals
- Response validation failures (not 10 sentences)
- Rate limit hits and retry attempts

---

### 3.4 Agent 4: Gmail Draft Creation Service

#### 3.4.1 Responsibilities
- Retrieve completed feedback from Agent 3 Excel
- Create Gmail draft emails in the bpk55555@gmail.com account
- Include email sender, repository URL, and feedback sentences in the draft
- Update workflow state to COMPLETED
- Store draft metadata in its own Excel file

#### 3.4.2 Technical Components
- **WorkflowService**: State management and orchestration
- **Gmail API Client**: Draft creation using JSON key from Secrets folder
- **Email Template Engine**: HTML/plain-text formatting
- **Excel Writer**: Agent 4's dedicated Excel file

#### 3.4.3 Email Draft Template

**To:** {student_email}

**Subject:**
```
Re: {original_subject} - Grade: {grade}/10
```

**Body:**
```
Hello,

Thank you for submitting your GitHub exercise. Your repository has been automatically reviewed.

SUBMISSION DETAILS:
- Repository: {github_url}
- Python Files: {python_files_found}
- Average Lines per File: {average_lines}
- Grade: {grade}/10

FEEDBACK:
{feedback_sentence_1}
{feedback_sentence_2}
{feedback_sentence_3}
{feedback_sentence_4}
{feedback_sentence_5}
{feedback_sentence_6}
{feedback_sentence_7}
{feedback_sentence_8}
{feedback_sentence_9}
{feedback_sentence_10}

This is an automated draft. Your instructor will review and send shortly.

Best regards,
Automated Grading System
```

#### 3.4.4 Data Outputs (Agent 4 Excel)
| Field | Type | Description |
|-------|------|-------------|
| email_number | Integer | Links to all previous agents |
| student_email | String | Draft recipient |
| github_url | String | Repository URL |
| draft_id | String | Gmail draft identifier |
| draft_created_timestamp | DateTime | When draft was created |
| workflow_status | String | COMPLETED, FAILED |
| final_email_subject | String | Subject line used |
| status | String | PENDING, PROCESSING, COMPLETED, FAILED |

#### 3.4.5 Logging Requirements
- Draft creation success/failure rates
- Gmail API quota usage
- Workflow completion times (end-to-end)
- Draft retrieval/editing operations

---

## 4. Data Storage Specification

### 4.1 Excel Backend Structure

Each agent creates and maintains its own Excel file:

#### Agent 1 Excel File: `agent1_email_extraction.xlsx`
| Column | Type | Description |
|--------|------|-------------|
| email_number | INTEGER | Serial number of the email |
| student_email | TEXT | Sender email address |
| subject | TEXT | Email subject line |
| github_url | TEXT | GitHub repository URL |
| received_timestamp | DATETIME | Email received time |
| processed_timestamp | DATETIME | Processing completion time |
| status | TEXT | PENDING, PROCESSING, COMPLETED, FAILED |

#### Agent 2 Excel File: `agent2_repository_analysis.xlsx`
| Column | Type | Description |
|--------|------|-------------|
| email_number | INTEGER | Links to Agent 1 |
| repository_name | TEXT | Repo name |
| repository_url | TEXT | GitHub repo URL |
| python_files_found | INTEGER | File count |
| average_lines | DECIMAL | Average LOC per file |
| grade | DECIMAL | Score (0-10) |
| analysis_timestamp | DATETIME | Analysis completion |
| download_duration_seconds | DECIMAL | Download time |
| analysis_duration_seconds | DECIMAL | Analysis time |
| status | TEXT | PENDING, PROCESSING, COMPLETED, FAILED |

#### Agent 3 Excel File: `agent3_llm_responses.xlsx`
| Column | Type | Description |
|--------|------|-------------|
| email_number | INTEGER | Links to previous agents |
| feedback_sentence_1 | TEXT | First sentence |
| feedback_sentence_2 | TEXT | Second sentence |
| feedback_sentence_3 | TEXT | Third sentence |
| feedback_sentence_4 | TEXT | Fourth sentence |
| feedback_sentence_5 | TEXT | Fifth sentence |
| feedback_sentence_6 | TEXT | Sixth sentence |
| feedback_sentence_7 | TEXT | Seventh sentence |
| feedback_sentence_8 | TEXT | Eighth sentence |
| feedback_sentence_9 | TEXT | Ninth sentence |
| feedback_sentence_10 | TEXT | Tenth sentence |
| llm_model | TEXT | Model version |
| tokens_used | INTEGER | API tokens |
| generation_timestamp | DATETIME | Response generation time |
| generation_duration_seconds | DECIMAL | API response time |
| status | TEXT | PENDING, PROCESSING, COMPLETED, FAILED |

#### Agent 4 Excel File: `agent4_draft_tracking.xlsx`
| Column | Type | Description |
|--------|------|-------------|
| email_number | INTEGER | Links to all previous agents |
| student_email | TEXT | Draft recipient |
| github_url | TEXT | Repository URL |
| draft_id | TEXT | Gmail draft ID |
| draft_created_timestamp | DATETIME | Creation time |
| workflow_status | TEXT | Final status |
| final_email_subject | TEXT | Subject line |
| status | TEXT | PENDING, PROCESSING, COMPLETED, FAILED |

### 4.2 File Organization
- **Excel Files Location**: Project root directory
- **Downloaded Python Files**: `./downloaded_repos/` subfolder
- **Logs**: `./logs/` subfolder with per-agent and per-thread logs

### 4.3 Concurrency Management
- **File Locking**: Use `openpyxl` with exclusive write locks
- **Read-Write Separation**: Agents read current state, queue writes
- **Atomic Updates**: Each agent commits entire row updates atomically
- **Retry Logic**: 3 retry attempts with exponential backoff on lock failures

---

## 5. Logging Architecture

### 5.1 Log File Structure

Each agent maintains a separate log file:
- `agent1_email_extraction.log`
- `agent2_repository_analysis.log`
- `agent3_llm_response.log`
- `agent4_draft_creation.log`

### 5.2 Log Format

**Standard Format:**
```
[TIMESTAMP] [AGENT_NAME] [LOG_LEVEL] [SUBMISSION_ID] - MESSAGE
```

**Example:**
```
[2025-11-17 14:32:15] [EmailExtraction] [INFO] [a3f2c4d1-...] - Processing email from student@example.com
[2025-11-17 14:32:18] [EmailExtraction] [SUCCESS] [a3f2c4d1-...] - Extracted GitHub URL: https://github.com/student/repo
[2025-11-17 14:33:45] [RepositoryAnalysis] [INFO] [a3f2c4d1-...] - Cloning repository (thread-2)
[2025-11-17 14:33:52] [RepositoryAnalysis] [SUCCESS] [a3f2c4d1-...] - Found 3 Python files, 187 lines total
[2025-11-17 14:33:52] [RepositoryAnalysis] [INFO] [a3f2c4d1-...] - Calculated grade: 9.2/10
```

### 5.3 Log Levels
- **DEBUG**: Detailed technical information (disabled in production)
- **INFO**: Routine operational events
- **SUCCESS**: Successful completion of operations
- **WARNING**: Recoverable issues (e.g., retry attempts)
- **ERROR**: Failures requiring investigation
- **CRITICAL**: System-level failures requiring immediate attention

### 5.4 Log Retention
- **Active Logs**: Last 30 days in text files
- **Archived Logs**: Compressed monthly archives for 1 year
- **Excel Logs**: Permanent (pruning strategy based on disk space)

---

## 6. API Integration Requirements

### 6.1 Gmail API

**Target Account:** bpk55555@gmail.com
**Label:** EX19

**Scopes Required:**
- `https://www.googleapis.com/auth/gmail.readonly` (read emails)
- `https://www.googleapis.com/auth/gmail.modify` (mark as read)
- `https://www.googleapis.com/auth/gmail.compose` (create drafts)

**Rate Limits:**
- 250 quota units per user per second
- Batch requests to stay under limits

**Authentication:**
- JSON key file stored in `./Secrets/` folder
- Service account or OAuth 2.0 credentials
- Credential file loaded at runtime

### 6.2 GitHub API

**Requirements:**
- Public repository access only
- Direct file download via GitHub API (no Git clone)
- Download Python files (.py) only
- No write access to GitHub needed

**Rate Limits:**
- 60 requests/hour for unauthenticated
- 5000 requests/hour with authentication (optional)

### 6.3 Claude API (Anthropic)

**Model:**
- `claude-3-5-sonnet-20241022` (recommended)
- Fallback: `claude-3-haiku-20240307` (cost optimization)

**Parameters:**
- `max_tokens`: 1000 (for feedback sentences)
- `temperature`: 0.7 (balanced creativity)

**Rate Limits:**
- Monitor account-specific tier limits
- Implement exponential backoff on 429 errors

**Authentication:**
- API key stored in `./Secrets/` folder
- Load Claude API key at runtime

### 6.4 OpenAI API (Alternative)

**Model:**
- `gpt-4` or `gpt-3.5-turbo`

**Authentication:**
- API key stored in `./Secrets/` folder
- Load OpenAI API key at runtime

---

## 7. UI Control Panel

### 7.1 Overview
The system features a Python-based terminal-like UI with buttons to control each agent phase individually or run all four agents sequentially with a single button press.

### 7.2 UI Components

**Main Control Panel:**
```
┌─────────────────────────────────────────────────────┐
│     GitHub Exercise Auto-Grading System             │
│                 Control Panel                        │
├─────────────────────────────────────────────────────┤
│                                                      │
│  [Run Agent 1: Email Extraction]                    │
│                                                      │
│  [Run Agent 2: Repository Analysis]                 │
│                                                      │
│  [Run Agent 3: LLM Feedback Generation]             │
│                                                      │
│  [Run Agent 4: Gmail Draft Creation]                │
│                                                      │
│  ═════════════════════════════════════════          │
│                                                      │
│  [Run All Agents (1 → 2 → 3 → 4)]                  │
│                                                      │
│  ═════════════════════════════════════════          │
│                                                      │
│  [RESET - Clear All Data & Downloads]               │
│                                                      │
├─────────────────────────────────────────────────────┤
│  Terminal Output:                                   │
│  ┌─────────────────────────────────────────────┐   │
│  │ [Agent logs and status messages appear here]│   │
│  │                                              │   │
│  │                                              │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

### 7.3 Button Functionality

#### Individual Agent Buttons
- **Agent 1 Button**: Runs email extraction only
- **Agent 2 Button**: Runs repository analysis only (requires Agent 1 data)
- **Agent 3 Button**: Runs LLM feedback generation only (requires Agent 2 data)
- **Agent 4 Button**: Runs Gmail draft creation only (requires Agent 3 data)

#### Run All Agents Button
- Executes all 4 agents sequentially in order: 1 → 2 → 3 → 4
- Displays progress for each phase
- Shows completion status after all agents finish

#### RESET Button
- **Function**: Clears all generated data and downloaded files
- **Actions:**
  1. Deletes all Excel files (agent1_email_extraction.xlsx, agent2_repository_analysis.xlsx, agent3_llm_responses.xlsx, agent4_draft_tracking.xlsx)
  2. Deletes all downloaded Python files in `./downloaded_repos/` folder
  3. Optionally clears log files
  4. Displays confirmation message

### 7.4 Terminal Output Area
- Real-time display of agent execution logs
- Color-coded messages:
  - Green: Success messages
  - Yellow: Warnings
  - Red: Errors
  - White: Informational messages
- Scrollable text area
- Auto-scroll to latest messages

### 7.5 Technical Implementation
- **UI Framework**: `tkinter` (Python standard library) or `PyQt5` for more advanced UI
- **Button Handlers**: Each button triggers corresponding agent module
- **Threading**: UI runs in main thread, agents run in background threads to prevent UI freezing
- **Status Updates**: Real-time log streaming to terminal output area

---

## 8. Workflow State Machine

### 8.1 States
1. **NEW**: Email received, not yet processed
2. **EXTRACTING**: Agent 1 processing
3. **EXTRACTED**: GitHub URL obtained
4. **ANALYZING**: Agent 2 cloning/analyzing
5. **ANALYZED**: Grade calculated
6. **GENERATING_FEEDBACK**: Agent 3 calling LLM
7. **FEEDBACK_GENERATED**: LLM response received
8. **CREATING_DRAFT**: Agent 4 creating Gmail draft
9. **COMPLETED**: Draft created successfully
10. **FAILED**: Error occurred (with error message)

### 8.2 State Transitions

```
NEW → EXTRACTING → EXTRACTED → ANALYZING → ANALYZED →
GENERATING_FEEDBACK → FEEDBACK_GENERATED → CREATING_DRAFT → COMPLETED
                ↓               ↓                ↓                ↓
              FAILED          FAILED           FAILED          FAILED
```

### 8.3 Error Recovery
- **Transient Failures**: Auto-retry up to 3 times with exponential backoff
- **Permanent Failures**: Mark as FAILED, log error, send admin notification
- **Manual Intervention**: Admin can reset state to retry from specific agent

---

## 8. Non-Functional Requirements

### 8.1 Performance
- **End-to-end Processing**: <5 minutes per submission
- **Concurrent Submissions**: Handle 10+ simultaneous submissions
- **API Response Time**: <30 seconds for LLM generation
- **Draft Creation**: <10 seconds

### 8.2 Reliability
- **Uptime**: 99% availability during operating hours
- **Data Durability**: Zero data loss in Excel backend
- **Error Recovery**: 95% of transient errors auto-resolved

### 8.3 Scalability
- **Daily Volume**: Support 100+ submissions per day
- **Thread Scaling**: Configurable thread pool (2-10 threads)
- **Storage Growth**: Excel file <100MB for 1000 submissions

### 8.4 Security
- **Credentials**: All API keys in environment variables (never hardcoded)
- **OAuth Tokens**: Encrypted at rest
- **Student Data**: Email addresses not shared outside system
- **Repository Access**: Read-only cloning, temporary storage deleted after processing

### 8.5 Maintainability
- **Modular Design**: Each agent as independent Python module
- **Configuration**: Centralized config file (YAML/JSON)
- **Monitoring**: Health check endpoints for each agent
- **Documentation**: Inline code comments and README

---

## 9. Technical Stack

### 9.1 Programming Language
- **Python 3.10+**

### 9.2 Key Libraries
- **Gmail API**: `google-auth`, `google-auth-oauthlib`, `google-api-python-client`
- **Excel**: `openpyxl`
- **GitHub**: `GitPython` or `subprocess` for git CLI
- **Claude API**: `anthropic`
- **Threading**: `concurrent.futures.ThreadPoolExecutor`
- **Logging**: `logging` (standard library)
- **Environment Variables**: `python-dotenv`
- **HTTP Requests**: `requests`

### 9.3 Development Environment
- **Version Control**: Git
- **Dependency Management**: `pip` with `requirements.txt`
- **Configuration**: `.env` file for secrets
- **Testing**: `pytest` for unit tests

---

## 10. Configuration Management

### 10.1 Secrets Folder Configuration

**Folder Location:** `./Secrets/`

**Required Files:**
1. **Gmail JSON Key**: `gmail_credentials.json`
   - Service account or OAuth 2.0 credentials for bpk55555@gmail.com
   - Required scopes: gmail.readonly, gmail.modify, gmail.compose

2. **OpenAI API Key**: `openai_api_key.txt`
   - Plain text file containing OpenAI API key
   - Format: `sk-...`

3. **Claude API Key**: `claude_api_key.txt`
   - Plain text file containing Anthropic Claude API key
   - Format: `sk-ant-...`

### 10.2 Environment Variables (Optional)

```bash
# Gmail Configuration
GMAIL_ACCOUNT=bpk55555@gmail.com
GMAIL_LABEL=EX19

# System Configuration
LOG_DIRECTORY=./logs
DOWNLOAD_DIRECTORY=./downloaded_repos

# Threading
MAX_WORKER_THREADS=4

# Grading
TARGET_LINE_COUNT=200

# Retry Configuration
MAX_RETRIES=3
RETRY_DELAY_SECONDS=5
```

### 10.3 Configuration File (`config.yaml`)

```yaml
agents:
  email_extraction:
    enabled: true
    poll_interval_seconds: 300
    batch_size: 10

  repository_analysis:
    enabled: true
    max_threads: 4
    clone_timeout_seconds: 120
    max_repo_size_mb: 500

  llm_response:
    enabled: true
    model: claude-3-5-sonnet-20241022
    max_tokens: 1000
    temperature: 0.7

  draft_creation:
    enabled: true
    draft_mode: true  # false to send immediately

logging:
  level: INFO
  rotation: daily
  retention_days: 30

grading:
  target_lines: 200
  algorithm_version: v1
```

---

## 11. Monitoring and Alerting

### 11.1 Key Metrics to Monitor
- Submissions processed per hour
- Average end-to-end processing time
- Error rate per agent
- API quota usage (Gmail, Claude/OpenAI)
- Excel file size growth
- Thread utilization rates

### 11.2 Alert Conditions
- **Critical**: Any agent failure
- **Warning**: Error rate >10% in any agent
- **Info**: Daily processing summary

### 11.3 Dashboard Display in UI
- Real-time agent status display in terminal output
- Submission count per agent
- Recent errors with details
- API usage statistics

---

## 12. Future Enhancements

### 12.1 Phase 2 Features
- **Code Quality Analysis**: Check PEP 8 compliance, cyclomatic complexity
- **Plagiarism Detection**: Compare submissions against each other
- **Student Portal**: Web interface for students to view feedback
- **Instructor Override**: Manual grade adjustments

### 12.2 Phase 3 Features
- **Multi-language Support**: JavaScript, Java, C++ grading
- **Custom Rubrics**: Configurable grading criteria per assignment
- **Webhook Integration**: Notify students via Slack/Discord
- **Analytics Dashboard**: Aggregate statistics on submission quality

---

## 13. Risks and Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Gmail API quota exceeded | High | Medium | Implement request batching, monitor quota usage |
| GitHub download failures | Medium | Medium | Retry logic, handle API errors gracefully |
| Claude/OpenAI API cost overruns | High | Low | Set monthly budget alerts, use cheaper model for low grades |
| Excel file corruption | High | Low | Implement file locking, validate before write |
| Student submits private repo | Low | Medium | Handle download errors gracefully, request public URL |
| Downloaded malicious code | Low | Low | Never execute downloaded Python files, only analyze |

---

## 14. Success Criteria

### 14.1 Launch Criteria
- ✅ All 4 agents successfully process test submission end-to-end
- ✅ UI control panel functional with all buttons working
- ✅ RESET button successfully clears all data and downloads
- ✅ Zero data loss in 100 test submissions
- ✅ Error rate <5% in pilot group (20 students)
- ✅ Average processing time <5 minutes
- ✅ Multi-threading works correctly with individual thread logs

### 14.2 Post-Launch Metrics (First Month)
- 95%+ of submissions processed without errors
- Instructor satisfaction score >4/5
- Student feedback review time reduced by 70%
- Zero security incidents
- UI provides clear, real-time status updates

---

## 15. Appendix

### 15.1 Glossary
- **LOC**: Lines of Code
- **LLM**: Large Language Model
- **OAuth**: Open Authorization protocol
- **PRD**: Product Requirements Document
- **UI**: User Interface
- **API**: Application Programming Interface

### 15.2 References
- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [Anthropic Claude API Documentation](https://docs.anthropic.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [GitHub API Documentation](https://docs.github.com/en/rest)
- [Openpyxl Documentation](https://openpyxl.readthedocs.io/)
- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)

### 15.3 Document History
| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-11-17 | System | Initial PRD creation |
| 2.0 | 2025-11-21 | System | Updated specifications: separate Excel files per agent, multi-threaded downloads, grade-based feedback tones (Trump/Normal/Critical), UI control panel with RESET button, Secrets folder for API keys, Gmail label EX19, removed deployment section |

---

**Document Status**: Updated for Development
**Target Account**: bpk55555@gmail.com
**Gmail Label**: EX19
