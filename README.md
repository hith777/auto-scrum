# Scrum Automation

Automate your project backlog by converting structured documents (PRDs, TDDs), spreadsheets, or JSON into ClickUp tasks. Import once, verify completeness, and reconcile any discrepancies—all from the command line.

## What It Does

- **Import** tasks from CSV, JSON, or Markdown documents (with optional LLM parsing)
- **Verify** that all expected tasks were created correctly
- **Reconcile** by automatically creating any missing tasks
- **Rate limiting** and retry logic built-in for free-tier API compatibility

## Quick Start

**Requirements:** Python 3.9+

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure (interactive setup)
python scripts/configure.py

# 3. Test connection
python main.py test

# 4. Import from CSV
python main.py import --csv examples/example_tasks.csv

# 5. Run full pipeline (import → verify → reconcile)
python main.py pipeline --csv examples/example_tasks.csv
```

## Key Commands

```powershell
# Import tasks
python main.py import --csv FILE
python main.py import --json FILE
python main.py import --document FILE  # requires LLM setup

# Verify what was imported
python main.py verify --source FILE

# Fix missing tasks
python main.py reconcile --report reports/verification_report.csv

# All-in-one workflow
python main.py pipeline --csv FILE
```

Use `python main.py --help` for all options.

## Project Structure

```
clickup-task-automation/
├── main.py                 # CLI entry point
├── scripts/                # Setup and auth helpers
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

- **Issues:** [GitHub Issues](https://github.com/shrikanthcodes/scrum-automation/issues)
- **Documentation:** See `docs/` directory
- **Examples:** See `examples/` directory

---

**Built for teams who value automation and efficiency.**