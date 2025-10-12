Scripts overview (cross-platform)

- Use the Makefile targets to run common tasks on macOS/Linux/Windows (with GNU Make).
- If Make is unavailable on Windows, you can run the equivalent Python module commands directly.

Common tasks

- Install runtime: make install
- Install dev tools: make dev
- Format: make format
- Lint: make lint
- Type check: make typecheck
- Compile: make compile
- Test: make test
- CI bundle: make ci
- Clean: make clean

Without Make

- pip install -r requirements.txt
- python -m black --check .
- python -m flake8 .
- python -m mypy src
- python -m compileall -q src
- python -m pytest -q
