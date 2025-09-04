#!/usr/bin/env python3
"""
Central configuration management for Claude Code Prescriptive Success project.
Handles all file paths, dataset names, and environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Determine project root (3 levels up from this file)
PROJECT_ROOT = Path(__file__).parent.parent.parent.absolute()

# Load environment variables from config directory
ENV_FILE = PROJECT_ROOT / "config" / ".env"
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)

# Directory structure
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
RESULTS_DIR = DATA_DIR / "results"
SESSIONS_DIR = RAW_DATA_DIR / "sessions"
LANGFUSE_DATASETS_DIR = PROCESSED_DATA_DIR / "langfuse_datasets"

SRC_DIR = PROJECT_ROOT / "src"
CONFIG_DIR = PROJECT_ROOT / "config"
REPORTS_DIR = PROJECT_ROOT / "reports"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
TESTS_DIR = PROJECT_ROOT / "tests"

# Dataset configuration
DATASET_NAME = os.getenv("LANGFUSE_DATASET_NAME", "claude-code-baseline-prescriptive")

# Key data files (with flexible naming for different runs)
EVALUATORS_FILE = PROCESSED_DATA_DIR / "diagnostic_evaluators.json"

def get_latest_diagnostic_results():
    """Get the most recent diagnostic results file"""
    results_files = list(RESULTS_DIR.glob("diagnostic_results_*.json"))
    if results_files:
        return max(results_files, key=lambda p: p.stat().st_mtime)
    return RESULTS_DIR / "diagnostic_results_diagnostic_eval_20250904_040323.json"

def get_latest_recommendations():
    """Get the most recent prescriptive recommendations file"""
    rec_files = list(RESULTS_DIR.glob("prescriptive_recommendations_*.json"))
    if rec_files:
        return max(rec_files, key=lambda p: p.stat().st_mtime)
    return RESULTS_DIR / "prescriptive_recommendations_20250904_042137.json"

# Langfuse configuration
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY")
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY")
LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "http://langfuse.local")

# OpenAI configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Evaluation configuration
EVALUATION_MODEL = os.getenv("EVALUATION_MODEL", "gpt-4o")
EVALUATION_TEMPERATURE = float(os.getenv("EVALUATION_TEMPERATURE", "0"))
RATE_LIMIT_DELAY = float(os.getenv("RATE_LIMIT_DELAY", "2"))

# Ensure critical directories exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, RESULTS_DIR, 
                  SESSIONS_DIR, LANGFUSE_DATASETS_DIR, REPORTS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

def validate_environment():
    """Validate that all required environment variables are set"""
    missing = []
    
    if not LANGFUSE_PUBLIC_KEY:
        missing.append("LANGFUSE_PUBLIC_KEY")
    if not LANGFUSE_SECRET_KEY:
        missing.append("LANGFUSE_SECRET_KEY")
    if not OPENAI_API_KEY:
        missing.append("OPENAI_API_KEY")
    
    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}\n"
            f"Please ensure {ENV_FILE} exists and contains these variables."
        )
    
    return True

# Export key variables for easy import
__all__ = [
    'PROJECT_ROOT',
    'DATA_DIR',
    'RESULTS_DIR',
    'PROCESSED_DATA_DIR',
    'EVALUATORS_FILE',
    'DATASET_NAME',
    'get_latest_diagnostic_results',
    'get_latest_recommendations',
    'validate_environment',
    'LANGFUSE_HOST',
    'EVALUATION_MODEL',
    'RATE_LIMIT_DELAY'
]