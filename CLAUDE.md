# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a diagnostic evaluation pipeline that measures and improves Claude Code's architectural compliance. Current compliance is 20.2% with a target of 50%+ through prescriptive recommendations.

## Commands

### Full Pipeline Execution
```bash
# Run complete pipeline: preflight → evaluate → analyze
make pipeline

# Or run steps individually:
make preflight    # Verify setup and connections
make evaluate     # Run diagnostic evaluation on Langfuse dataset
make analyze      # Generate prescriptive recommendations
```

### Development Commands
```bash
# Install dependencies
pip3 install langfuse openai python-dotenv pytest

# Setup Langfuse credentials (auto-retrieves from 1Password)
python3 src/data_pipeline/setup_langfuse_auto.py

# Run evaluation on test subset (faster debugging)
python3 src/evaluation/run_remote_evaluation.py --test

# Clean generated files and caches
make clean
```

### Viewing Results
- **Langfuse UI**: http://langfuse.local → Datasets → `claude-code-baseline-prescriptive`
- **Latest results**: Use `config.get_latest_diagnostic_results()` and `config.get_latest_recommendations()`
- **Reports**: Check `reports/PRESCRIPTIVE_SUCCESS_FINAL.md` for comprehensive analysis

## Architecture

### Pipeline Flow
1. **Data Pipeline** (`src/data_pipeline/`): Prepares datasets and manages credentials
2. **Evaluation** (`src/evaluation/`): Runs remote evaluations using Langfuse SDK and OpenAI GPT-4
3. **Analysis** (`src/analysis/`): Transforms diagnostic results into prescriptive recommendations

### Diagnostic Evaluators
The system uses 5 evaluators defined in `data/processed/diagnostic_evaluators.json`:
- **library_verification_diagnostic**: Detects missing dependency checks (0.49 compliance - CRITICAL)
- **error_handling_diagnostic**: Analyzes error handling robustness (0.50 compliance - BORDERLINE)
- **convention_detection_diagnostic**: Identifies convention mismatches (0.72 compliance - GOOD)
- **testing_practice_diagnostic**: Evaluates testing patterns and containerization (0.80 compliance - EXCELLENT)
- **framework_pattern_diagnostic**: Checks framework-specific idioms (1.00 compliance - PERFECT)

### Configuration Management
- **Central config**: `src/utils/config.py` manages all paths and settings
- **Environment**: `config/.env` (copy from `.env.example`)
- **Rate limiting**: 2-second delay between API calls (configurable via `RATE_LIMIT_DELAY`)

## Key Technical Context

### Environment Setup
Required environment variables:
- `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`
- `OPENAI_API_KEY`
- `LANGFUSE_DATASET_NAME` (default: claude-code-baseline-prescriptive)

### Evaluation Model
- Default: GPT-4o with JSON mode support
- Temperature: 0 for consistent results
- Rate limiting: Automatic 2-second delays between evaluations

### File Naming Conventions
- Results: `diagnostic_results_diagnostic_eval_YYYYMMDD_HHMMSS.json`
- Recommendations: `prescriptive_recommendations_YYYYMMDD_HHMMSS.json`
- Use helper functions in config.py to get latest files

## Current State & Goals

### Compliance Scores
- Library Verification: 0.49 (Target: 0.80)
- Error Handling: 0.50 (Target: 0.70)
- Convention Detection: 0.72 (Target: 0.90)
- Testing Practice: 0.80 (Already excellent)
- Framework Patterns: 1.00 (Perfect)

### Issue Distribution
- HIGH severity: 10 issues (14%)
- MEDIUM severity: 60 issues (85%)
- LOW severity: 1 issue (1%)

## Important Notes
- **No test files exist yet** - `pytest tests/` will fail until tests are created
- **1Password integration**: The setup script can auto-retrieve Langfuse credentials from 1Password vault
- **Langfuse v3 SDK**: Uses the latest Langfuse SDK for remote dataset evaluation
- **Results visibility**: All evaluation scores include diagnostic JSON in comments field