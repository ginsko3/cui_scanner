import json
import os

PATTERNS_FILE = "patterns.json"

# Logging Config
LOG_FILE = "cui_scanner_audit.log"
LOG_FORMAT = "%(asctime)s [%(levelname)s] [%(user)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def load_patterns():
    """Loads patterns from JSON file."""
    if not os.path.exists(PATTERNS_FILE):
        return []
    with open(PATTERNS_FILE, 'r') as f:
        return json.load(f)

def save_patterns(patterns):
    """Saves patterns to JSON file."""
    with open(PATTERNS_FILE, 'w') as f:
        json.dump(patterns, f, indent=4)
