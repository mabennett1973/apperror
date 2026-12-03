.PHONY: test test-unit test-integration test-verbose test-clean

# Run all tests
test:
	.venv/bin/python -m pytest tests/ -v

# Run unit tests only
test-unit:
	.venv/bin/python -m pytest tests/unit/ -v

# Run integration tests only
test-integration:
	.venv/bin/python -m pytest tests/integration/ -v

# Run tests with verbose output and detailed traceback
test-verbose:
	.venv/bin/python -m pytest tests/ -vv --tb=long

# Run tests with coverage (requires pytest-cov)
test-cov:
	.venv/bin/python -m pytest tests/ --cov=src/mabennett1973_app_error --cov-report=term-missing

# Clean test cache
test-clean:
	rm -rf .pytest_cache .coverage htmlcov/
