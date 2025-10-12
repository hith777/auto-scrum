# ClickUp Task Automation# ClickUp Task Automation# ClickUp Project Automation Toolkit



**Automated task generation from documents and data files to ClickUp**



Transform your PRDs, Technical Design Docs, CSV, or JSON files into organized ClickUp tasks with full verification and reconciliation capabilities. Designed to work within free tier limits.**Automated task generation from documents and data files to ClickUp****🚀 Automated ticket generation from documents or data files to ClickUp (Free Tier Compatible)**



---



## OverviewTransform your PRDs, Technical Design Docs, CSV, or JSON files into organized ClickUp tasks with full verification and reconciliation capabilities. Designed to work within free tier limits.Transform your PRDs, Technical Design Docs, or CSV/JSON files into organized ClickUp tasks with full verification and reconciliation—all within free tier limits.



ClickUp Task Automation is a Python-based toolkit that intelligently converts structured documents and data files into ClickUp tasks, folders, and lists. It supports multiple input formats and includes verification and reconciliation features to ensure accuracy.



### Key Features------



- **Multiple Input Formats**: Import from PRD/TDD markdown documents, CSV, or JSON files

- **AI-Powered Processing**: Optional LLM integration (OpenAI, Anthropic Claude, Google Gemini) for intelligent document parsing

- **Smart Task Extraction**: Automatically detect priorities, dependencies, and acceptance criteria## Overview## 📋 Table of Contents

- **Verification System**: Validate that all tasks were created correctly in ClickUp

- **Reconciliation Engine**: Automatically create any missing tasks detected during verification- [Features](#features)

- **Rate Limiting**: Built-in rate limiting for ClickUp free tier compatibility

- **Audit Trail**: Comprehensive logging of all operationsClickUp Task Automation is a Python-based toolkit that intelligently converts structured documents and data files into ClickUp tasks, folders, and lists. It supports multiple input formats and includes verification and reconciliation features to ensure accuracy.- [Quick Start](#quick-start)

- **Idempotent Operations**: Safe to re-run without creating duplicates

- [Project Structure](#project-structure)

---

### Key Features- [Setup Instructions](#setup-instructions)

## Quick Start

- [Usage Workflows](#usage-workflows)

### Prerequisites

- **Multiple Input Formats**: Import from PRD/TDD markdown documents, CSV, or JSON files- [Configuration](#configuration)

- Python 3.9 or higher

- ClickUp API token or OAuth credentials- **AI-Powered Processing**: Optional LLM integration (OpenAI, Anthropic Claude, Google Gemini) for intelligent document parsing- [Troubleshooting](#troubleshooting)

- (Optional) LLM API key for document parsing

- **Smart Task Extraction**: Automatically detect priorities, dependencies, and acceptance criteria- [Rate Limiting & Free Tier](#rate-limiting--free-tier)

### Installation

- **Verification System**: Validate that all tasks were created correctly in ClickUp

```bash

# Clone the repository- **Reconciliation Engine**: Automatically create any missing tasks detected during verification---

git clone https://github.com/your-username/clickup-task-automation.git

cd clickup-task-automation- **Rate Limiting**: Built-in rate limiting for ClickUp free tier compatibility



# Install dependencies- **Audit Trail**: Comprehensive logging of all operations## ✨ Features

pip install -r requirements.txt

```- **Idempotent Operations**: Safe to re-run without creating duplicates



### Configuration- **🤖 AI-Powered Processing**: Intelligent document analysis with OpenAI, Anthropic Claude, or Google Gemini



```bash---- **📄 Document-to-Tickets**: Parse PRD/FRD/Technical Design documents and auto-generate tasks

# Option 1: Use API token (simpler)

# Get token from: https://app.clickup.com/settings/apps- **🎯 Smart Task Extraction**: AI automatically detects tasks, priorities, dependencies, and acceptance criteria

python scripts/configure.py

## Quick Start- **📊 Direct Import**: Import from CSV or JSON with structured task data

# Option 2: OAuth authorization (for apps)

python scripts/setup_auth.py --client-id YOUR_ID --client-secret YOUR_SECRET- **✅ Verification**: Automatically verify all tasks were created correctly



# Test your connection### Prerequisites- **🔧 True-Up**: Reconcile and create any missing tasks

python main.py test

```- **⚡ Rate-Limited**: Built-in rate limiting for free tier compatibility



### Basic Usage- Python 3.9 or higher- **📝 Audit Trail**: Complete logging of all operations



```bash- ClickUp API token or OAuth credentials- **🔄 Idempotent**: Safe to re-run without creating duplicates

# Import from CSV

python main.py import --csv examples/example_tasks.csv- (Optional) LLM API key for document parsing



# Import from JSON---

python main.py import --json examples/example_tasks.json

### Installation

# Import from PRD/TDD document (requires LLM)

python main.py import --document examples/example_prd.md## 🚀 Quick Start



# Verify all tasks were created```bash

python main.py verify

# Clone the repository### Prerequisites

# Fix any missing tasks

python main.py reconcilegit clone https://github.com/your-username/clickup-task-automation.git```bash

```

cd clickup-task-automation# 1. Python 3.9+

---

python --version

## Project Structure

# Install dependencies

```

clickup-task-automation/pip install -r requirements.txt# 2. Install dependencies

├── main.py                 # Main CLI entry point

├── requirements.txt        # Python dependencies```pip install -r requirements.txt

├── config.yaml            # ClickUp workspace configuration

├── .env                   # API tokens (gitignored)

│

├── src/                   # Source code### Configuration# 3. Install ngrok (for OAuth setup only)

│   ├── clickup/          # ClickUp API integration

│   ├── llm/              # LLM integration (optional)# Download from: https://ngrok.com/download

│   ├── parsers/          # CSV, JSON, Markdown parsers

│   └── utils/            # Utilities (config, logging, rate limiting)```bashngrok config add-authtoken YOUR_NGROK_TOKEN

│

├── scripts/               # Setup and configuration scripts# Configure ClickUp credentials```

│   ├── configure.py      # Interactive configuration

│   └── setup_auth.py     # OAuth authorization helperpython scripts/configure.py

│

├── examples/              # Example input files### 5-Minute Setup

│   ├── README.md         # Examples documentation

│   ├── example_prd.md    # Example PRD document# Test your connection```bash

│   ├── example_tdd.md    # Example TDD document

│   ├── example_tasks.csv # Example CSV formatpython main.py test# 1. Clone/download this project

│   └── example_tasks.json # Example JSON format

│```cd clickup-automation

├── docs/                  # Documentation

│   ├── QUICKSTART.md     # Quick start guide

│   └── PROJECT_STRUCTURE.md # Detailed project structure

│### Basic Usage# 2. Get ClickUp credentials (one-time)

├── logs/                  # Application logs

└── reports/              # Verification reportspython setup_auth.py --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET

```

```bash

---

# Import from CSV# 3. Configure your workspace (one-time)

## Supported Input Formats

python main.py import --csv examples/example_tasks.csvpython configure.py

### 1. CSV Format



Simple spreadsheet format with the following columns:

# Import from JSON# 4. Import tasks from CSV

- `Folder` - ClickUp folder name

- `List` - ClickUp list namepython main.py import --json examples/example_tasks.jsonpython clickup_automation.py import --csv my_tasks.csv

- `Task Name` - Task title (required)

- `Description` - Task description

- `Priority` - urgent, high, medium, low

- `Status` - not started, in progress, completed# Import from PRD/TDD document (requires LLM)# 5. Verify everything imported

- `Tags` - Comma-separated tags

- `Assignee` - Email addresspython main.py import --document examples/example_prd.mdpython clickup_automation.py verify

- `Due Date` - YYYY-MM-DD format

- `Dependencies` - Colon-separated task names

- `Acceptance Criteria` - Comma-separated criteria

# Verify all tasks were created# 6. Fix any missing tasks

See `examples/example_tasks.csv` for a complete example.

python main.py verifypython clickup_automation.py trueup

### 2. JSON Format

```

Structured JSON with nested folders, lists, and tasks:

# Fix any missing tasks

```json

{python main.py reconcile---

  "folders": [

    {```

      "name": "Development",

      "lists": [## 📁 Project Structure

        {

          "name": "Backend",---

          "tasks": [

            {```

              "name": "User Authentication API",

              "description": "Implement JWT-based authentication",## Project Structureclickup-automation/

              "priority": "urgent",

              "status": "not started",├── clickup_automation.py      # Main entry point (all commands)

              "tags": ["backend", "security"],

              "assignee": "dev@example.com",```├── setup_auth.py               # OAuth authorization helper

              "due_date": "2025-11-01",

              "dependencies": [],clickup-task-automation/├── configure.py                # Interactive configuration setup

              "acceptance_criteria": ["JWT tokens working", "Tests passing"]

            }├── main.py                 # Main CLI entry point├── requirements.txt            # Python dependencies

          ]

        }├── requirements.txt        # Python dependencies├── config.yaml                 # Your workspace configuration

      ]

    }├── config.yaml            # ClickUp workspace configuration├── .env                        # API tokens (auto-generated)

  ]

}├── .env                   # API tokens (gitignored)│

```

│├── modules/

See `examples/example_tasks.json` for a complete example.

├── src/                   # Source code│   ├── document_parser.py      # PRD/FRD/TDD → tasks

### 3. Markdown Documents (PRD/TDD)

│   ├── clickup/          # ClickUp API integration│   ├── importer.py            # ClickUp API import logic

Natural language documents parsed with optional LLM support:

│   ├── llm/              # LLM integration (optional)│   ├── verifier.py            # Import verification

```markdown

## Features│   ├── parsers/          # CSV, JSON, Markdown parsers│   ├── trueup.py              # Reconciliation engine



### User Authentication [High]│   └── utils/            # Utilities (config, logging, rate limiting)│   └── rate_limiter.py        # Free tier rate limiting



Implement secure user authentication system.││



**Requirements:**├── scripts/               # Setup and configuration scripts├── templates/

- Email/password login

- OAuth2 support│   └── configure.py      # Interactive configuration│   ├── prd_template.md        # Example PRD format

- JWT token management

││   ├── tasks_template.csv     # Example CSV format

**Acceptance Criteria:**

- [ ] Login endpoint functional├── examples/              # Example input files│   └── tasks_template.json    # Example JSON format

- [ ] OAuth providers integrated

- [ ] Tests passing│   ├── example_prd.md    # Example PRD document│



**Depends on:** Database Setup│   ├── example_tdd.md    # Example TDD document├── logs/

```

│   ├── example_tasks.csv # Example CSV format│   └── automation.log         # Operation logs

See `examples/example_prd.md` and `examples/example_tdd.md` for complete examples.

│   └── example_tasks.json # Example JSON format│

---

│└── reports/

## Commands

├── docs/                  # Documentation    └── verification_report.csv # Import verification results

### Core Commands

│   ├── QUICKSTART.md     # Quick start guide```

- `python main.py import` - Import tasks from file

  - `--csv FILE` - Import from CSV file│   └── PROJECT_STRUCTURE.md # Detailed project structure

  - `--json FILE` - Import from JSON file

  - `--document FILE` - Import from markdown document│---

  - `--dry-run` - Preview without creating tasks

├── logs/                  # Application logs

- `python main.py verify` - Verify tasks were created correctly

  - `--source FILE` - Source file to verify against└── reports/              # Verification reports## 🔧 Setup Instructions



- `python main.py reconcile` - Create missing tasks```

  - `--report FILE` - Use existing verification report

### Step 1: Create ClickUp App (One-Time)

- `python main.py pipeline` - Run complete workflow (import + verify + reconcile)

---

- `python main.py test` - Test ClickUp connection

1. Go to ClickUp Settings → Apps

### Additional Commands

## Supported Input Formats2. Click **Create an App**

- `python main.py export` - Export ClickUp tasks to CSV

- `python main.py compare` - Compare two CSV files3. Fill in:



See `docs/QUICKSTART.md` for detailed command usage.### 1. CSV Format   - **App Name**: "Project Automation"



---   - **Redirect URL**: `https://YOUR_NGROK_URL` (you'll get this when running setup)



## ConfigurationSimple spreadsheet format with the following columns:4. Copy your **Client ID** and **Client Secret**



### ClickUp Configuration



Edit `config.yaml`:- `Folder` - ClickUp folder name### Step 2: Authorize & Configure



```yaml- `List` - ClickUp list name

clickup:

  api_token: ${CLICKUP_API_TOKEN}  # From .env file- `Task Name` - Task title (required)```bash

  space_id: "your_space_id"

  space_name: "Your Space Name"- `Description` - Task description# Run the authorization helper (opens browser)

  

  # Default folders to use- `Priority` - urgent, high, medium, lowpython setup_auth.py --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET

  default_folders:

    - Development- `Status` - not started, in progress, completed

    - Design

    - Testing- `Tags` - Comma-separated tags# This will:

```

- `Assignee` - Email address# - Start ngrok tunnel

### LLM Configuration (Optional)

- `Due Date` - YYYY-MM-DD format# - Open ClickUp OAuth page

Add to `.env` file:

- `Dependencies` - Colon-separated task names# - Save token to .env automatically

```bash

# For OpenAI- `Acceptance Criteria` - Comma-separated criteria

LLM_PROVIDER=openai

OPENAI_API_KEY=sk-...# Then configure your workspace



# For Anthropic ClaudeSee `examples/example_tasks.csv` for a complete example.python configure.py

LLM_PROVIDER=anthropic

ANTHROPIC_API_KEY=sk-ant-...



# For Google Gemini### 2. JSON Format# This will ask:

LLM_PROVIDER=gemini

GEMINI_API_KEY=...# - Workspace (Team) ID

```

Structured JSON with nested folders, lists, and tasks:# - Space ID for projects

### Rate Limiting

# - Default folders to create

Configured for ClickUp free tier (100 requests/minute):

```json# - Rate limit preferences

```yaml

rate_limiting:{```

  requests_per_minute: 100

  requests_per_hour: 1000  "folders": [

  retry_after_limit: true

  max_retries: 3    {### Step 3: Verify Setup

```

      "name": "Development",

---

      "lists": [```bash

## Documentation

        {# Test your connection

- **[Quick Start Guide](docs/QUICKSTART.md)** - Step-by-step setup and usage

- **[Project Structure](docs/PROJECT_STRUCTURE.md)** - Detailed codebase documentation          "name": "Backend",python clickup_automation.py test

- **[Examples](examples/)** - Sample input files for all supported formats

- **[Contributing](CONTRIBUTING.md)** - Contribution guidelines          "tasks": [



---            {# Expected output:



## Development              "name": "User Authentication API",# ✅ API Token valid



### Setup Development Environment              "description": "Implement JWT-based authentication",# ✅ Workspace accessible



```bash              "priority": "urgent",# ✅ Space found: "Trusty"

# Install development dependencies

pip install -r requirements-dev.txt              "status": "not started",# ✅ Ready to import!



# Run tests              "tags": ["backend", "security"],```

pytest

              "assignee": "dev@example.com",

# Run linting

pylint src/              "due_date": "2025-11-01",---



# Format code              "dependencies": [],

black src/

```              "acceptance_criteria": ["JWT tokens working", "Tests passing"]## 📖 Usage Workflows



### Project Guidelines            }



- Python 3.9+ with type hints          ]### Workflow 1: Import from Document

- Black for code formatting

- Pytest for testing        }

- Comprehensive logging

- Error handling for all API calls      ]```bash



---    }# Parse a PRD/Technical Doc and import



## Troubleshooting  ]python clickup_automation.py import --document path/to/prd.md



### Common Issues}



**401 Unauthorized Error**```# What it does:

- Check your API token in `.env`

- Verify token has not expired# 1. Extracts tasks/stories from document structure

- Ensure token has correct permissions

See `examples/example_tasks.json` for a complete example.# 2. Organizes into folders/lists based on headers

**429 Rate Limited Error**

- Built-in rate limiting will retry automatically# 3. Creates parent-child relationships

- Consider reducing concurrent operations

- Check ClickUp plan limits### 3. Markdown Documents (PRD/TDD)# 4. Imports to ClickUp with rate limiting



**Tasks Not Found in ClickUp**# 5. Generates verification report

- Verify workspace and space IDs in `config.yaml`

- Check folder and list names match exactlyNatural language documents parsed with optional LLM support:```

- Run verification command to see detailed report



See `docs/QUICKSTART.md` for more troubleshooting tips.

```markdown**Document Format Requirements:**

---

## Features- Use H1/H2 headers for organization

## Contributing

- Tasks start with `[ ]` or `-` or numbered lists

Contributions are welcome! Please:

### User Authentication [High]- Can include priority: `[High]` or `[P1]`

1. Fork the repository

2. Create a feature branch- Subtasks indented under parent tasks

3. Add tests for new functionality

4. Ensure all tests passImplement secure user authentication system.

5. Submit a pull request

See `templates/prd_template.md` for examples.

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

**Requirements:**

---

- Email/password login### Workflow 2: Import from CSV

## License

- OAuth2 support

This project is licensed under the MIT License. See LICENSE file for details.

- JWT token management```bash

---

# Direct import from structured CSV

## Support

**Acceptance Criteria:**python clickup_automation.py import --csv tasks.csv

- Issues: [GitHub Issues](https://github.com/your-username/clickup-task-automation/issues)

- Documentation: See `docs/` directory- [ ] Login endpoint functional

- Examples: See `examples/` directory

- [ ] OAuth providers integrated# CSV Format (see templates/tasks_template.csv):

---

- [ ] Tests passing# Folder,List,Task Name,Description,Status,Priority,Tags,Parent Task

**Built for project managers, engineers, and teams who value automation and efficiency.**

```

**Depends on:** Database Setup

```### Workflow 3: Import from JSON



See `examples/example_prd.md` and `examples/example_tdd.md` for complete examples.```bash

# Import from JSON structure

---python clickup_automation.py import --json tasks.json



## Commands# JSON Format (see templates/tasks_template.json):

{

### Core Commands  "folders": [

    {

- `python main.py import` - Import tasks from file      "name": "Development",

  - `--csv FILE` - Import from CSV file      "lists": [

  - `--json FILE` - Import from JSON file        {

  - `--document FILE` - Import from markdown document          "name": "Sprint 1",

  - `--dry-run` - Preview without creating tasks          "tasks": [...]

        }

- `python main.py verify` - Verify tasks were created correctly      ]

  - `--source FILE` - Source file to verify against    }

  ]

- `python main.py reconcile` - Create missing tasks}

  - `--report FILE` - Use existing verification report```



- `python main.py pipeline` - Run complete workflow (import + verify + reconcile)### Workflow 4: Complete Automation Pipeline



- `python main.py test` - Test ClickUp connection```bash

# Full workflow with verification and reconciliation

### Additional Commandspython clickup_automation.py pipeline --csv tasks.csv



- `python main.py export` - Export ClickUp tasks to CSV# This runs:

- `python main.py compare` - Compare two CSV files# 1. Import all tasks

# 2. Verify import

See `docs/QUICKSTART.md` for detailed command usage.# 3. Auto-fix any missing tasks

# 4. Generate final report

---```



## Configuration### Workflow 5: Verification & True-Up



### ClickUp Configuration```bash

# Verify what was imported

Edit `config.yaml`:python clickup_automation.py verify --csv tasks.csv



```yaml# Creates: reports/verification_report.csv

clickup:# Shows: ✅ Match, ⚠️ Missing, ❌ Unexpected

  api_token: ${CLICKUP_API_TOKEN}  # From .env file

  space_id: "your_space_id"# Fix missing tasks only

  space_name: "Your Space Name"python clickup_automation.py trueup

  

  # Default folders to use# Fix specific task

  default_folders:python clickup_automation.py trueup --task "Set up CI/CD pipeline"

    - Development```

    - Design

    - Testing---

```

## ⚙️ Configuration

### LLM Configuration (Optional)

### config.yaml

Add to `.env` file:```yaml

clickup:

```bash  team_id: "9012345678"

# For OpenAI  space_id: "90123456"

LLM_PROVIDER=openai  

OPENAI_API_KEY=sk-...  # Default folder structure

  folders:

# For Anthropic Claude    - Architecture

LLM_PROVIDER=anthropic    - Development

ANTHROPIC_API_KEY=sk-ant-...    - Business

  

# For Google Gemini  # Rate limiting (free tier friendly)

LLM_PROVIDER=gemini  rate_limits:

GEMINI_API_KEY=...    requests_per_minute: 60

```    requests_per_hour: 300

    delay_between_calls: 0.3

### Rate Limiting  

  # Import behavior

Configured for ClickUp free tier (100 requests/minute):  import:

    skip_duplicates: true

```yaml    create_missing_folders: true

rate_limiting:    create_missing_lists: true

  requests_per_minute: 100    default_status: "to do"

  requests_per_hour: 1000    default_priority: "Medium"

  retry_after_limit: true

  max_retries: 3# Document parsing

```parsing:

  # Map document headers to ClickUp structure

---  header_mapping:

    h1: folder      # Top-level headers → Folders

## Documentation    h2: list        # Second-level → Lists

    h3: task        # Third-level → Tasks

- **[Quick Start Guide](docs/QUICKSTART.md)** - Step-by-step setup and usage    h4: subtask     # Fourth-level → Subtasks

- **[Project Structure](docs/PROJECT_STRUCTURE.md)** - Detailed codebase documentation  

- **[Examples](examples/)** - Sample input files for all supported formats  # Detect priority from text

  priority_keywords:

---    urgent: ["urgent", "critical", "p0"]

    high: ["high priority", "p1", "important"]

## Development    medium: ["medium", "p2", "normal"]

    low: ["low priority", "p3", "nice to have"]

### Setup Development Environment

# Logging

```bashlogging:

# Install development dependencies  level: INFO

pip install -r requirements-dev.txt  file: logs/automation.log

  console: true

# Run tests```

pytest

### Environment Variables (.env)

# Run linting```bash

pylint src/# Auto-generated by setup_auth.py

CLICKUP_API_TOKEN=pk_xxxxx...

# Format code

black src/# Optional: Override config.yaml

```TEAM_ID=9012345678

SPACE_ID=90123456

### Project Guidelines```



- Python 3.9+ with type hints---

- Black for code formatting

- Pytest for testing## 🐛 Troubleshooting

- Comprehensive logging

- Error handling for all API calls### Common Issues



---**❌ 401 Unauthorized**

```bash

## Troubleshooting# Token expired or invalid

python setup_auth.py --client-id XXX --client-secret YYY

### Common Issues```



**401 Unauthorized Error****❌ 404 Not Found**

- Check your API token in `.env````bash

- Verify token has not expired# Wrong Space ID or permissions

- Ensure token has correct permissionspython configure.py  # Reconfigure with correct IDs

```

**429 Rate Limited Error**

- Built-in rate limiting will retry automatically**❌ 429 Rate Limited**

- Consider reducing concurrent operations```bash

- Check ClickUp plan limits# Hitting free tier limits

# Automatic backoff is built-in, just wait 1-2 minutes

**Tasks Not Found in ClickUp**# Or adjust rate_limits in config.yaml to be more conservative

- Verify workspace and space IDs in `config.yaml````

- Check folder and list names match exactly

- Run verification command to see detailed report**❌ 500 Internal Server Error**

```bash

See `docs/QUICKSTART.md` for more troubleshooting tips.# ClickUp API issue or malformed task name

# Check logs/automation.log for details

---# Try with --task flag to isolate problematic task

```

## Contributing

**❌ Duplicate Tasks**

Contributions are welcome! Please:```bash

# Tasks created multiple times

1. Fork the repository# The scripts dedupe by name within each list

2. Create a feature branch# If you see duplicates, they're in different lists or slightly different names

3. Add tests for new functionality```

4. Ensure all tests pass

5. Submit a pull request### Debug Mode

```bash

---# Run with verbose logging

python clickup_automation.py import --csv tasks.csv --debug

## License

# Check detailed logs

This project is licensed under the MIT License. See LICENSE file for details.tail -f logs/automation.log

```

---

---

## Support

## ⚡ Rate Limiting & Free Tier

- Issues: [GitHub Issues](https://github.com/your-username/clickup-task-automation/issues)

- Documentation: See `docs/` directory### ClickUp Free Tier Limits

- Examples: See `examples/` directory- **100 requests per minute**

- **300 requests per hour** (conservative estimate)

---

### How This Toolkit Handles It

**Built for project managers, engineers, and teams who value automation and efficiency.**

**Built-in Rate Limiting:**
```python
# Automatic delays between API calls
rate_limiter:
  delay_between_calls: 0.3s        # ~200 req/min max
  exponential_backoff: true         # On 429 errors
  max_retries: 3                    # Retry failed requests
```

**Batch Operations:**
- Verifies existing tasks before creating (reduces duplicates)
- Caches folder/list IDs (reduces lookups)
- Groups operations by folder/list

**Safe Defaults:**
- 250ms delay between calls = ~240 requests/hour
- Leaves buffer for other ClickUp usage
- Auto-pauses on rate limit errors

**Tips for Large Imports:**
```bash
# For >100 tasks, use --batch-size
python clickup_automation.py import --csv large_tasks.csv --batch-size 50

# Takes breaks every 50 tasks to stay within limits

# Or split into multiple runs
python clickup_automation.py import --csv tasks.csv --folder "Development"
# Wait 15 minutes
python clickup_automation.py import --csv tasks.csv --folder "Architecture"
```

---

## 📚 Advanced Usage

### Custom Document Parsing
```bash
# Use custom parsing rules
python clickup_automation.py import \
  --document prd.md \
  --parser-config custom_parser.yaml

# custom_parser.yaml:
# task_markers: ["TODO:", "TASK:", "[ ]"]
# priority_regex: "\\[P[0-3]\\]"
```

### Selective Import
```bash
# Import only specific folders
python clickup_automation.py import --csv tasks.csv --folder "Development"

# Import only specific lists
python clickup_automation.py import --csv tasks.csv --list "Sprint 1"

# Dry run (preview without importing)
python clickup_automation.py import --csv tasks.csv --dry-run
```

### Export & Backup
```bash
# Export current ClickUp state to CSV
python clickup_automation.py export --output backup.csv

# Compare two CSVs
python clickup_automation.py diff --csv1 before.csv --csv2 after.csv
```

---

## 🤝 Contributing

Found a bug? Want a feature? Open an issue or submit a PR!

### Development Setup
```bash
pip install -r requirements-dev.txt
pytest tests/
```

---

## 📄 License

MIT License - use freely for personal and commercial projects.

---

## 🙏 Support

- 📖 [ClickUp API Docs](https://clickup.com/api)
- 💬 Questions? Check `docs/FAQ.md`
- 🐛 Issues? Open a GitHub issue

---

**Built with ❤️ for project managers who automate.**