#!/usr/bin/env python3
"""
ClickUp Task Automation - Main Entry Point
"""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import and run main from src
from src.start import main

if __name__ == '__main__':
    sys.exit(main())
