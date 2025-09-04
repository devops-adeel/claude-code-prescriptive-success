# Claude Code Prescriptive Success

## Overview

This project implements a diagnostic evaluation pipeline for Claude Code's architectural compliance, with prescriptive recommendations to improve from 20% to 50%+ compliance.

## Key Results

- **Current Compliance**: 20.2%
- **Target Compliance**: 50%+ 
- **Estimated Effort**: 7-10 days of engineering work
- **Critical Finding**: Library verification (0% compliance) is the primary bottleneck

## Project Structure

```
claude-code-prescriptive-success/
├── data/
│   ├── processed/          # Evaluator configurations
│   └── results/            # Evaluation results and recommendations
├── src/
│   ├── data_pipeline/      # Data processing scripts
│   ├── evaluation/         # Evaluation runner and preflight checks
│   ├── analysis/           # Analysis and recommendation generation
│   └── utils/              # Configuration management
├── config/                 # Environment configuration
├── reports/                # Final reports and documentation
└── scripts/                # Utility scripts
```

## Installation

1. **Clone the project**:
   ```bash
   cd ~/Documents/1_projects/claude-code-prescriptive-success
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**:
   ```bash
   cp config/.env.example config/.env
   # Edit config/.env with your credentials:
   # - Langfuse API keys
   # - OpenAI API key
   ```

## Usage

### Run Pre-flight Checks

Verify all dependencies and connections before running evaluations:

```bash
make preflight
# or
python src/evaluation/preflight_check.py
```

### Run Full Evaluation

Execute diagnostic evaluation on the Langfuse dataset:

```bash
make evaluate
# or
python src/evaluation/run_remote_evaluation.py
```

### Generate Prescriptive Recommendations

Transform diagnostic results into actionable recommendations:

```bash
python src/analysis/generate_prescriptive_recommendations.py
```

## Configuration

All configuration is centralized in `src/utils/config.py`:

- **Dataset Name**: Set via `LANGFUSE_DATASET_NAME` environment variable
- **Evaluation Model**: Default is `gpt-4o` (supports JSON mode)
- **Rate Limiting**: 2-second delay between evaluations to avoid API limits

## Key Findings

### Compliance Scores

| Area | Score | Status |
|------|-------|--------|
| Library Verification | 0.49 | 🔴 CRITICAL |
| Error Handling | 0.50 | 🟠 BORDERLINE |
| Convention Detection | 0.72 | 🟡 GOOD |
| Testing Practice | 0.80 | 🟢 EXCELLENT |
| Framework Patterns | 1.00 | 🟢 PERFECT |

### Issue Distribution

- **HIGH severity**: 10 issues (14%)
- **MEDIUM severity**: 60 issues (85%)
- **LOW severity**: 1 issue (1%)

## Prescriptive Recommendations

### Priority 1: Library Verification System (2-3 days)
- Check package.json/requirements.txt before using libraries
- Provide fallbacks for missing dependencies
- Expected improvement: 0% → 80% compliance

### Priority 2: Error Handling Templates (1-2 days)
- Add try-catch to all async operations
- Include input validation by default
- Expected improvement: 41% → 70% compliance

### Priority 3: Convention Auto-Detection (3-4 days)
- Scan existing files to detect naming conventions
- Apply detected patterns to generated code
- Expected improvement: 72% → 90% compliance

## Reports

- `reports/PRESCRIPTIVE_SUCCESS_FINAL.md` - Comprehensive final report
- `reports/PRESCRIPTIVE_SUCCESS_PROGRESS.md` - Progress tracking
- `data/results/diagnostic_results_*.json` - Raw evaluation data
- `data/results/prescriptive_recommendations_*.json` - Generated recommendations

## Testing

Run tests to verify the pipeline:

```bash
make test
# or
pytest tests/
```

## Viewing Results in Langfuse

1. Navigate to: http://langfuse.local
2. Go to: Datasets → `claude-code-baseline-prescriptive`
3. Click run: `diagnostic_eval_20250904_040323`
4. Review: 50 scores with diagnostic JSON in comments

## Development

### Running Individual Scripts

```bash
# Setup Langfuse credentials
python src/data_pipeline/setup_langfuse_auto.py

# Run evaluation on subset
python src/evaluation/run_remote_evaluation.py --test
```

### Environment Variables

Required environment variables (see `config/.env.example`):
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`
- `LANGFUSE_HOST`
- `OPENAI_API_KEY`

## License

Internal project - not for public distribution.

## Contact

For questions about this evaluation pipeline, contact the Platform Team.