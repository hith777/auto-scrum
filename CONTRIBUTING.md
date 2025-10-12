# Contributing to ClickUp Task Automation

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Prioritize project goals over personal preferences

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git for version control
- ClickUp account for testing
- (Optional) LLM API key for document parsing features

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/your-username/clickup-task-automation.git
cd clickup-task-automation

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest black flake8 mypy

# Configure ClickUp credentials
python scripts/configure.py
```

## Development Workflow

### 1. Create a Branch

```bash
# Create a feature branch
git checkout -b feature/your-feature-name

# Or a bugfix branch
git checkout -b fix/bug-description
```

### 2. Make Changes

Follow these guidelines:

- **Code Style**: Use Black for formatting
- **Type Hints**: Add type hints to all functions
- **Documentation**: Update docstrings and README
- **Tests**: Add tests for new functionality
- **No Emojis**: Keep code professional

### 3. Format and Lint

```bash
# Format code
black src/

# Check linting
flake8 src/

# Type checking
mypy src/
```

### 4. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_parsers.py
```

### 5. Commit Changes

```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: add support for markdown tables in PRD parser"

# Or for bug fixes
git commit -m "fix: handle empty CSV files gracefully"
```

Use conventional commit messages:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Test additions or changes
- `refactor:` - Code refactoring
- `chore:` - Maintenance tasks

### 6. Push and Create Pull Request

```bash
# Push to your fork
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub with:
- Clear description of changes
- Link to any related issues
- Screenshots if UI changes
- Test results

## Code Standards

### Python Style

- Follow PEP 8 guidelines
- Use Black for automatic formatting
- Maximum line length: 100 characters
- Use meaningful variable names

### Type Hints

Always use type hints:

```python
def parse_csv(file_path: str) -> List[Dict[str, Any]]:
    """Parse CSV file and return list of tasks."""
    ...
```

### Docstrings

Use Google-style docstrings:

```python
def create_task(name: str, description: str = "") -> Dict[str, Any]:
    """
    Create a new task in ClickUp.
    
    Args:
        name: Task name (required)
        description: Task description (optional)
        
    Returns:
        Created task data from ClickUp API
        
    Raises:
        ValueError: If name is empty
        APIError: If ClickUp API request fails
    """
    ...
```

### Error Handling

- Always handle exceptions appropriately
- Use specific exception types
- Log errors with context
- Provide helpful error messages

```python
try:
    result = api_call()
except requests.HTTPError as e:
    logger.error(f"API request failed: {e}")
    raise APIError(f"Failed to create task: {e}")
```

### Logging

- Use the project logger
- Appropriate log levels (DEBUG, INFO, WARNING, ERROR)
- Include context in log messages
- No emojis in log messages

```python
from src.utils.logger import get_logger

logger = get_logger(__name__)

logger.info(f"Processing {len(tasks)} tasks")
logger.error(f"Failed to create task '{task_name}': {error}")
```

## Project Structure

### Adding New Features

When adding new features:

1. **Parsers** → `src/parsers/`
2. **ClickUp integration** → `src/clickup/`
3. **LLM features** → `src/llm/`
4. **Utilities** → `src/utils/`

### Adding Tests

- Place tests in `tests/` directory (create if needed)
- Mirror source structure: `src/parsers/csv_parser.py` → `tests/test_parsers/test_csv_parser.py`
- Use pytest fixtures for common setup
- Aim for >80% code coverage

### Adding Documentation

- Update `README.md` for user-facing changes
- Update `docs/QUICKSTART.md` for setup changes
- Add examples to `examples/` if applicable
- Update `docs/PROJECT_STRUCTURE.md` for architecture changes

## Testing Guidelines

### Writing Tests

```python
import pytest
from src.parsers.csv_parser import CSVParser

def test_parse_simple_csv(tmp_path):
    """Test parsing a simple CSV file."""
    # Create test file
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("Folder,List,Task Name\nDev,Backend,Test Task")
    
    # Parse
    parser = CSVParser({})
    tasks = parser.parse(str(csv_file))
    
    # Assert
    assert len(tasks) == 1
    assert tasks[0]['task_name'] == 'Test Task'
```

### Test Coverage

- Unit tests for all new functions
- Integration tests for API interactions
- Mock external API calls in tests
- Test edge cases and error conditions

## Pull Request Process

### Before Submitting

- [ ] Code is formatted with Black
- [ ] All tests pass
- [ ] Type checking passes
- [ ] Documentation is updated
- [ ] Commit messages are clear
- [ ] No emojis in code or commits

### PR Template

Use this template for your PR description:

```markdown
## Description
Brief description of changes

## Motivation
Why is this change needed?

## Changes Made
- List of changes
- Another change

## Testing
How was this tested?

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] Code formatted with Black
- [ ] Type hints added
- [ ] No emojis used
```

### Review Process

1. Automated checks must pass (CI/CD)
2. At least one maintainer review required
3. Address review feedback
4. Maintainer merges approved PR

## Reporting Issues

### Bug Reports

Include:
- Clear description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment (Python version, OS)
- Error messages and logs
- Screenshots if applicable

### Feature Requests

Include:
- Clear description of feature
- Use case and motivation
- Proposed implementation (optional)
- Examples of similar features elsewhere

## Community

### Getting Help

- Check existing documentation first
- Search existing issues
- Ask in discussions section
- Tag maintainers if urgent

### Helping Others

- Answer questions in issues/discussions
- Review pull requests
- Improve documentation
- Create tutorials or examples

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Credited in release notes
- Mentioned in README acknowledgments

## License

By contributing, you agree that your contributions will be licensed under the same MIT License that covers this project.

## Questions?

If you have questions about contributing, please:
- Open a discussion on GitHub
- Check existing issues
- Contact maintainers

---

**Thank you for contributing to ClickUp Task Automation!**
