#  Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Install Dependencies (1 minute)

```bash
# Clone or navigate to the project
cd clickup-task-automation

# Install required packages
pip install -r requirements.txt

# Optional: Install LLM support (choose one or more)
pip install openai anthropic google-generativeai
```

## Step 2: Configure (2 minutes)

Run the interactive setup wizard:

```bash
python scripts/configure.py
```

**What you'll need:**
- ClickUp API Token ([Get it here](https://app.clickup.com/settings/apps))
- Your ClickUp Workspace and Space IDs (wizard helps you find these)
- Optional: OpenAI, Anthropic, or Gemini API key for LLM features

**Or manually:**

```bash
cp .env.example .env
# Edit .env with your credentials
```

## Step 3: Test Connection (30 seconds)

```bash
python main.py test
```

You should see:
```
 API Token valid
 Workspace accessible  
 Space: Your Space Name
 Ready to import!
```

## Step 4: Import Your First Tasks (1 minute)

### Option A: From a Document (PRD/FRD/TDD)

Create a simple markdown file `test.md`:

```markdown
# Development

## Backend
### User Authentication [High]
Implement OAuth2 with JWT tokens

- [ ] Set up OAuth2 flow
- [ ] Implement JWT
- [ ] Add refresh tokens

### Database Setup [High]
Design and implement database schema
```

Import it:
```bash
python main.py import --document test.md
```

### Option B: From CSV

Create `tasks.csv`:

```csv
Folder,List,Task Name,Description,Status,Priority,Tags,Parent Task
Development,Backend,User Auth,Implement OAuth2,to do,High,backend,
Development,Backend,Database,Setup PostgreSQL,to do,High,database,
```

Import it:
```bash
python main.py import --csv tasks.csv
```

### Option C: Run Full Pipeline

```bash
python main.py pipeline --document test.md
```

This will:
1.  Import tasks
2.  Verify all imported correctly
3.  Fix any missing tasks

## Step 5: Check ClickUp

Open your ClickUp workspace and you'll see:
-  **Development** folder
-  **Backend** list
-  All your tasks!

---

##  Common Commands

```bash
# Test connection
python main.py test

# Import from document (with LLM)
python main.py import --document prd.md

# Import from CSV
python main.py import --csv tasks.csv

# Preview before importing
python main.py import --document prd.md --dry-run

# Verify import
python main.py verify --document prd.md

# Fix missing tasks
python main.py trueup

# Run complete pipeline
python main.py pipeline --document prd.md

# Export current ClickUp state
python main.py export --output backup.csv
```

---

##  Enable LLM Features

LLM features provide intelligent document processing:

### 1. Get API Key

**OpenAI:**
1. Go to https://platform.openai.com/api-keys
2. Create new API key
3. Copy it

**Anthropic:**
1. Go to https://console.anthropic.com/
2. Create API key
3. Copy it

**Google Gemini:**
1. Go to https://makersuite.google.com/app/apikey
2. Create API key
3. Copy it

### 2. Add to .env

```bash
# For OpenAI
OPENAI_API_KEY=sk-...
LLM_PROVIDER=openai
LLM_MODEL=gpt-4

# For Anthropic
ANTHROPIC_API_KEY=sk-ant-...
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-sonnet-20240229

# For Google Gemini
GEMINI_API_KEY=AIza...
LLM_PROVIDER=gemini
LLM_MODEL=gemini-1.5-pro

# Enable LLM
LLM_ENABLED=true
```

### 3. Use It

```bash
python main.py import --document your_prd.md
```

The LLM will:
-  Extract tasks intelligently
-  Detect priorities automatically
-  Identify dependencies
-  Enrich task descriptions
-  Organize hierarchically

---

##  Example Documents

### PRD Example

```markdown
# E-Commerce Platform

## Phase 1: Foundation

### Database Architecture [Urgent]
Design scalable database schema for products, users, and orders.

**Acceptance Criteria:**
- ER diagram completed
- Indexes defined for performance
- Migration scripts ready
- Reviewed by senior engineer

**Dependencies:** None

### API Design [High]
RESTful API design for all core operations.

**Dependencies:** Database Architecture
```

### TDD Example

```markdown
# Technical Design: Authentication Service

## System Components

### OAuth2 Implementation [High]
auto-scrum test

- [ ] Set up OAuth2 library
- [ ] Configure Google provider
- [ ] Configure GitHub provider
- [ ] Add rate limiting
- [ ] Write integration tests

auto-scrum import --document test.md
Implement JWT token generation and validation.

**Technical Notes:**
- Use RS256 algorithm
- 15-minute access token lifetime
- 7-day refresh token lifetime
auto-scrum import --csv tasks.csv
```

---

##  Troubleshooting
auto-scrum pipeline --document test.md
### "Config file not found"

```bash
python scripts/configure.py
```
1. Check your token in .env
3. Update .env with new token

### "Module not found"

Make sure you're in the project root:
auto-scrum test
cd clickup-task-automation
python main.py test
auto-scrum import --document prd.md

### LLM not working
auto-scrum import --csv tasks.csv
```bash
# Check .env has correct keys
auto-scrum import --document prd.md --dry-run

# Make sure provider is installed
auto-scrum verify --document prd.md

# Test with fallback disabled to see errors
auto-scrum trueup
```

auto-scrum pipeline --document prd.md

##  You're Ready!
auto-scrum export --output backup.csv
You now have a working ClickUp automation system. 

**Next Steps:**
1.  Create your PRD/FRD/TDD documents
2.  Run `python main.py pipeline --document your_doc.md`
3.  Watch tasks appear in ClickUp automatically!

**Need Help?**
- Check README.md for detailed documentation
- Review PROJECT_STRUCTURE.md for architecture details
- Look at example files in docs/ folder

