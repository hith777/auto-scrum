# Contributing to Auto Scrum

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

Note: This project uses a console script (auto-scrum).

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
git clone https://github.com/your-username/auto-scrum.git
cd auto-scrum

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest black flake8 mypy

# Configure ClickUp credentials
python scripts/configure.py
```

## Development Workflow

All work must be done in a branch; direct pushes to `main` are disabled.

### 1. Branching

Branch names must start with a keyword:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `test`: Adding or refactoring tests
- `chore`: Build/tool changes
- `refactor`: Code restructuring
- `style`: Code style changes

```bash
# Feature branch
git checkout -b feat/your-feature-name

# Bugfix branch
git checkout -b fix/your-bug-fix
```

### 2. Committing

Commit messages must follow the [Conventional Commits](https://www.conventionalcommits.org/) standard.

```bash
# Stage and commit changes
git add .
git commit -m "feat: add support for markdown tables"
```

### 3. Code Quality

Before pushing, ensure your code is formatted and passes all checks.

```bash
# Format, lint, and type-check
black src/
flake8 src/
mypy src/
```

### 4. Testing

All changes must be tested.

```bash
# Run all tests
pytest
```

### 5. Create a Pull Request

Push your branch and open a pull request. Keep pull requests small and focused on a single issue. Break larger features into smaller, incremental PRs for easier review.

```bash
# Push your branch
git push origin feat/your-feature-name
```

Fill out the pull request template on GitHub, providing a clear description of your changes.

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

Use Google-style docstrings for public functions and classes.

### Pre-PR: Local CI checklist (run before opening a PR)

Run the same checks as CI locally. Prefer using the Makefile targets; or run the manual commands.

Option A — with Make (recommended):

```bash
make install
make dev
make ci
```

Option B — manual commands (OS agnostic):

```bash
# Ensure dependencies and dev tools
pip install -r requirements.txt

# Format check (no changes written)
python -m black --check .

# Lint
python -m flake8 .

# Type check
python -m mypy src

# Byte-compile sources
python -m compileall -q src

# Tests (treat "no tests" as pass)
python -m pytest -q || rc=$?; if [ "$rc" = "5" ]; then echo "No tests collected; treating as pass."; exit 0; elif [ -n "$rc" ] && [ "$rc" != "0" ]; then exit $rc; fi

# Optional: secret scan (if gitleaks installed)
# gitleaks detect --redact --no-banner

# PR size check vs base (ensure small, focused PRs)
git fetch origin main
git diff --shortstat origin/main...HEAD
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
- [ ] Local CI checks ran clean (make ci or manual commands)
- [ ] PR size reasonable vs base (avoid massive diffs)
- [ ] Secret scan shows no leaks (optional locally; required in CI)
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
