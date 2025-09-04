# Claude Code Prescriptive Success - Makefile
# Common operations for the evaluation pipeline

.PHONY: help preflight evaluate analyze test clean install security changelog release compliance-check pre-commit

# Default target - show help
help:
	@echo "Claude Code Prescriptive Success - Available Commands:"
	@echo ""
	@echo "Core Pipeline:"
	@echo "  make install         - Install Python dependencies"
	@echo "  make preflight       - Run pre-flight checks (verify setup)"
	@echo "  make evaluate        - Run full diagnostic evaluation"
	@echo "  make analyze         - Generate prescriptive recommendations"
	@echo "  make pipeline        - Run complete pipeline (preflight → evaluate → analyze)"
	@echo ""
	@echo "Security & Quality:"
	@echo "  make pre-commit      - Install pre-commit hooks"
	@echo "  make security        - Run security checks (secrets detection)"
	@echo "  make compliance-check - Check current compliance scores"
	@echo ""
	@echo "Release Management:"
	@echo "  make changelog       - Generate/update CHANGELOG.md"
	@echo "  make release         - Create new release with compliance check"
	@echo ""
	@echo "Development:"
	@echo "  make test            - Run test suite"
	@echo "  make clean           - Remove generated files and caches"
	@echo ""
	@echo "Usage examples:"
	@echo "  make preflight && make evaluate"
	@echo "  make security        # Check for exposed secrets"
	@echo "  make release         # Create release with changelog"

# Install dependencies
install:
	@echo "Installing dependencies..."
	pip3 install langfuse openai python-dotenv pytest

# Run pre-flight checks
preflight:
	@echo "Running pre-flight checks..."
	python3 src/evaluation/preflight_check.py

# Run full evaluation
evaluate:
	@echo "Running diagnostic evaluation..."
	python3 src/evaluation/run_remote_evaluation.py

# Generate prescriptive recommendations
analyze:
	@echo "Generating prescriptive recommendations..."
	python3 src/analysis/generate_prescriptive_recommendations.py

# Run tests
test:
	@echo "Running tests..."
	python3 -m pytest tests/ -v

# Clean up generated files
clean:
	@echo "Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name ".DS_Store" -delete
	@echo "Clean complete"

# Full pipeline: preflight -> evaluate -> analyze
pipeline: preflight evaluate analyze
	@echo "Full pipeline complete!"
	@echo "Check data/results/ for outputs"

# Install and configure pre-commit hooks
pre-commit:
	@echo "Installing pre-commit hooks..."
	@pip3 install pre-commit --quiet
	@pre-commit install
	@echo "✓ Pre-commit hooks installed"
	@echo "Running initial checks..."
	@pre-commit run --all-files || true
	@echo ""
	@echo "Pre-commit is now active. Hooks will run on every commit."
	@echo "To run manually: pre-commit run --all-files"

# Run security checks
security:
	@echo "Running security checks..."
	@echo ""
	@echo "1. Checking for secrets with gitleaks..."
	@if command -v gitleaks &> /dev/null; then \
		gitleaks detect --source . --verbose; \
	else \
		echo "  ⚠️  Gitleaks not installed. Install with: brew install gitleaks"; \
	fi
	@echo ""
	@echo "2. Validating environment configuration..."
	@python3 -c "from config.secrets import validate_environment; exit(0 if validate_environment() else 1)" || \
		echo "  ⚠️  Environment validation failed. Check your .env file."
	@echo ""
	@echo "3. Checking for exposed credentials in code..."
	@grep -r "sk-" --include="*.py" --exclude-dir=".git" . 2>/dev/null | grep -v ".env" | grep -v "template" || echo "  ✓ No exposed API keys found"
	@echo ""
	@echo "Security check complete."

# Check current compliance scores
compliance-check:
	@echo "Checking compliance scores..."
	@python3 scripts/check_compliance.py

# Generate or update changelog
changelog:
	@echo "Generating changelog..."
	@if command -v git-cliff &> /dev/null; then \
		git cliff -o CHANGELOG.md && echo "✓ CHANGELOG.md updated"; \
	else \
		echo "Installing git-cliff..."; \
		cargo install git-cliff 2>/dev/null || brew install git-cliff 2>/dev/null || \
		(echo "❌ Could not install git-cliff. Install manually:"; \
		 echo "  macOS: brew install git-cliff"; \
		 echo "  Other: cargo install git-cliff"); \
	fi

# Create a new release with compliance check
release: compliance-check
	@echo ""
	@echo "Preparing release..."
	@echo "1. Running evaluation to get latest metrics..."
	@$(MAKE) evaluate
	@echo ""
	@echo "2. Generating changelog with metrics..."
	@$(MAKE) changelog
	@echo ""
	@echo "3. Running security checks..."
	@$(MAKE) security
	@echo ""
	@echo "4. Compliance gate check..."
	@python3 scripts/check_compliance.py 0.5 0.5 || (echo "Release blocked due to compliance issues" && exit 1)
	@echo ""
	@echo "Release preparation complete!"
	@echo "Next steps:"
	@echo "  1. Review CHANGELOG.md"
	@echo "  2. Commit changes: git add -A && git commit -m 'chore: prepare release'"
	@echo "  3. Tag release: git tag -a v\$(VERSION) -m 'Release v\$(VERSION)'"
	@echo "  4. Push: git push && git push --tags"