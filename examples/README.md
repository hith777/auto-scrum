# Example Files

This directory contains example files demonstrating all supported input formats for the ClickUp Task Automation toolkit.

## Available Examples

### 1. Product Requirements Document (PRD)
**File**: `example_prd.md`

A comprehensive example of a PRD for a task management platform. Demonstrates:
- Natural language task descriptions
- Priority indicators [Urgent], [High], [Medium], [Low]
- Hierarchical organization (Folders > Lists > Tasks)
- Dependencies between tasks
- Acceptance criteria checkboxes
- Subtask breakdowns

**Usage:**
```bash
python main.py import --document examples/example_prd.md
```

**Note**: Requires LLM configuration for intelligent parsing.

---

### 2. Technical Design Document (TDD)
**File**: `example_tdd.md`

A detailed technical design document for an authentication service. Shows:
- Technical architecture tasks
- Critical priority tasks
- Detailed implementation requirements
- Database schema tasks
- Testing and deployment tasks
- Comprehensive subtask lists

**Usage:**
```bash
python main.py import --document examples/example_tdd.md
```

**Note**: Requires LLM configuration for intelligent parsing.

---

### 3. CSV Format
**File**: `example_tasks.csv`

Spreadsheet-style format with 30 example tasks across multiple folders. Includes:
- All supported columns (Folder, List, Task Name, Description, etc.)
- Various priority levels
- Multiple assignees
- Task dependencies
- Tags and acceptance criteria
- Different status values

**Columns:**
- `Folder` - ClickUp folder name
- `List` - ClickUp list name  
- `Task Name` - Task title (required)
- `Description` - Task description
- `Priority` - urgent, high, medium, low
- `Status` - not started, in progress, completed
- `Tags` - Comma-separated tags
- `Assignee` - Email address
- `Due Date` - YYYY-MM-DD format
- `Dependencies` - Colon-separated task names
- `Acceptance Criteria` - Comma-separated criteria

**Usage:**
```bash
python main.py import --csv examples/example_tasks.csv
```

**Best for**: Spreadsheet users, bulk imports, data exports from other tools

---

### 4. JSON Format
**File**: `example_tasks.json`

Structured JSON format with nested folders, lists, and tasks. Features:
- Hierarchical structure
- Full task metadata
- Subtask support
- Multiple folders and lists
- Rich task attributes

**Structure:**
```json
{
  "folders": [
    {
      "name": "Folder Name",
      "lists": [
        {
          "name": "List Name",
          "tasks": [
            {
              "name": "Task Name",
              "description": "Description",
              "priority": "high",
              "status": "not started",
              "tags": ["tag1", "tag2"],
              "assignee": "user@example.com",
              "due_date": "2025-11-01",
              "dependencies": ["Other Task"],
              "acceptance_criteria": ["Criterion 1", "Criterion 2"],
              "subtasks": [
                {"name": "Subtask 1", "status": "completed"}
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

**Usage:**
```bash
python main.py import --json examples/example_tasks.json
```

**Best for**: API integrations, programmatic generation, complex hierarchies

---

## Quick Comparison

| Format | Best For | LLM Required | Complexity | Flexibility |
|--------|----------|--------------|------------|-------------|
| CSV | Spreadsheet users, simple imports | No | Low | Medium |
| JSON | Developers, API integration | No | Medium | High |
| PRD/TDD | Natural documents, collaboration | Yes | Low | High |

---

## Creating Your Own Files

### CSV Tips
1. Open in Excel, Google Sheets, or any spreadsheet editor
2. Fill in required columns (Folder, List, Task Name)
3. Add optional columns as needed
4. Export as CSV with UTF-8 encoding

### JSON Tips
1. Follow the hierarchical structure shown in example
2. Validate JSON syntax before importing
3. Use arrays for lists of values (tags, criteria)
4. Date format: YYYY-MM-DD

### Markdown (PRD/TDD) Tips
1. Use headers for organization (##, ###)
2. Add priority in brackets: [High], [Critical]
3. Use bullet points for requirements
4. Use checkboxes for acceptance criteria: - [ ]
5. Specify dependencies: **Depends on:** Task Name

---

## Testing Examples

### Dry Run (Preview)
Preview what would be imported without making changes:

```bash
# CSV dry run
python main.py import --csv examples/example_tasks.csv --dry-run

# JSON dry run  
python main.py import --json examples/example_tasks.json --dry-run

# Document dry run
python main.py import --document examples/example_prd.md --dry-run
```

### Import with Verification
Import and automatically verify:

```bash
python main.py pipeline --csv examples/example_tasks.csv
```

### Filter by Folder
Import only specific folders:

```bash
python main.py import --csv examples/example_tasks.csv --folder Development
```

---

## Example Workflows

### Workflow 1: PRD to ClickUp
```bash
# 1. Create your PRD document
vim my_project.md

# 2. Preview import
python main.py import --document my_project.md --dry-run

# 3. Import tasks
python main.py import --document my_project.md

# 4. Verify tasks
python main.py verify --source my_project.md

# 5. Fix any missing tasks
python main.py reconcile
```

### Workflow 2: CSV to ClickUp
```bash
# 1. Export from your planning tool or create in Excel
# Save as: my_tasks.csv

# 2. Validate format
head my_tasks.csv

# 3. Import
python main.py import --csv my_tasks.csv

# 4. Verify
python main.py verify --source my_tasks.csv
```

### Workflow 3: Complete Pipeline
```bash
# One command for import, verify, and reconcile
python main.py pipeline --json examples/example_tasks.json
```

---

## Customization

### Modifying Examples

Feel free to modify these examples for your use case:

1. **Change folder/list names** to match your ClickUp workspace
2. **Update assignees** to actual team member emails
3. **Adjust priorities** based on your project needs
4. **Add/remove fields** as needed for your workflow

### Using as Templates

These files serve as templates:

1. Copy an example file
2. Modify for your project
3. Run import command
4. Tasks appear in ClickUp organized as specified

---

## Validation

Before importing, validate your files:

### CSV Validation
```bash
# Check for required columns
head -n 1 your_file.csv

# Look for: Folder,List,Task Name (minimum required)
```

### JSON Validation
```bash
# Use jq to validate JSON syntax
cat your_file.json | jq .

# Or use an online validator
```

### Markdown Validation
```bash
# Just ensure it's valid markdown
# Most text editors show markdown preview
```

---

## Troubleshooting

### CSV Issues
- **Error: Missing required columns** - Ensure Folder, List, Task Name columns exist
- **Encoding errors** - Save CSV as UTF-8 encoding
- **Special characters** - Escape quotes in descriptions

### JSON Issues
- **Parse errors** - Validate JSON syntax
- **Missing tasks** - Check "folders" -> "lists" -> "tasks" structure
- **Date format** - Use YYYY-MM-DD format for dates

### Markdown Issues
- **Tasks not detected** - Ensure headers use ### for task titles
- **Priority not recognized** - Use format: [High], [Critical], [Medium], [Low]
- **Dependencies not working** - Use exact task names in "Depends on:" section

---

## Need Help?

- Review [Quick Start Guide](../docs/QUICKSTART.md) for setup help
- Check [Project Structure](../docs/PROJECT_STRUCTURE.md) for architecture details
- Open an issue on GitHub for specific problems

---

**Happy automating! Start with these examples and customize for your workflow.**
