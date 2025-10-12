# Scrum Automation (auto-scrum)

Automate your project backlog by converting structured documents (PRDs, TDDs), spreadsheets, or JSON into ClickUp tasks. Import once, verify completeness, and reconcile any discrepancies—all from the command line.

Note: This project uses a console script (auto-scrum).

## What It Does

- **Import** tasks from CSV, JSON, or Markdown documents (with optional LLM parsing)
- **Verify** that all expected tasks were created correctly
- **Reconcile** by automatically creating any missing tasks
- **Rate limiting** and retry logic built-in for free-tier API compatibility

## Quick Start

**Requirements:** Python 3.9+ (and optionally GNU Make for convenience)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure (interactive setup)
python scripts/configure.py

# 3. Test connection
auto-scrum test

# 4. Import from CSV
auto-scrum import --csv examples/example_tasks.csv

# 5. Run full pipeline (import → verify → reconcile)
auto-scrum pipeline --csv examples/example_tasks.csv
```

## Key Commands

```bash
# Import tasks
auto-scrum import --csv FILE
auto-scrum import --json FILE
auto-scrum import --document FILE  # requires LLM setup

# Verify what was imported
auto-scrum verify --source FILE

# Fix missing tasks
auto-scrum reconcile --report reports/verification_report.csv

# All-in-one workflow
auto-scrum pipeline --csv FILE
```

Use `auto-scrum --help` for all options.

## Local Development

Set up dev tools and run the same checks as CI locally before opening a PR. Prefer using the Makefile targets (works on macOS/Linux/Windows with GNU Make), or run the equivalent Python commands.

With Make:

```bash
make install
make dev
make ci
```

Without Make:

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m black --check .
python -m flake8 .
python -m mypy src
python -m compileall -q src
python -m pytest -q
git fetch origin main; git diff --shortstat origin/main...HEAD
```

See the “Pre-PR: Local CI checklist” section in `CONTRIBUTING.md` for details and expected PASS output.

## Project Structure

```
auto-scrum/
├── Makefile                # Cross-platform dev tasks
├── scripts/                # Setup helpers and docs
├── src/
│   ├── clickup/           # ClickUp API integration
│   ├── llm/               # LLM document parsing (optional)
│   ├── parsers/           # CSV/JSON/Markdown parsers
│   └── utils/             # Config, logging, rate limiting
├── examples/              # Sample input files
├── docs/                  # Detailed documentation
└── reports/               # Verification reports
```

## Documentation

- **[Quick Start Guide](docs/QUICKSTART.md)** — Step-by-step setup walkthrough
- **[Project Structure](docs/PROJECT_STRUCTURE.md)** — Detailed architecture and module documentation
- **[Examples](examples/)** — Sample CSV, JSON, and Markdown files

## Configuration

Configuration is managed via `config.yaml` and `.env` files. Run `python scripts/configure.py` for interactive setup.

**Key settings:**
- ClickUp API token and workspace/space IDs
- Optional LLM provider (OpenAI, Anthropic, or Gemini)
- Rate limiting (default: 60 requests/min for free tier)
- Import behavior (skip duplicates, create missing folders, etc.)

See `docs/QUICKSTART.md` for detailed configuration options.

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

See `CONTRIBUTING.md` for guidelines.

## License

MIT License — see `LICENSE` for details.

## Support

- **Issues:** [GitHub Issues](https://github.com/shrikanthcodes/auto-scrum/issues)
- **Documentation:** See `docs/` directory
- **Examples:** See `examples/` directory

---

**Built for teams who value automation and efficiency.**