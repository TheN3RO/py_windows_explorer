# Tests

Comprehensive test suite for Python Windows Explorer.

## Structure

```
tests/
├── conftest.py              # Pytest fixtures and configuration
├── unit/                    # Unit tests for individual components
│   ├── test_file_manager.py
│   ├── test_settings.py
│   ├── test_sorter.py
│   └── test_launcher.py
├── integration/             # Integration tests for component interactions
└── fixtures/                # Test data and sample files
```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=src --cov-report=html
```

### Run Specific Test Categories
```bash
# Unit tests only
pytest tests/unit -v

# Integration tests only
pytest tests/integration -v

# Specific test file
pytest tests/unit/test_file_manager.py -v

# Specific test
pytest tests/unit/test_file_manager.py::TestFileManager::test_set_path_success -v
```

### Run with Markers
```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

## Code Quality Checks

### Linting with Ruff (Fast)
```bash
ruff check src/
```

### Deep Analysis with Pylint
```bash
pylint src/
```

### Type Checking with MyPy
```bash
mypy src/ --ignore-missing-imports
```

### Code Formatting with Black
```bash
# Check formatting
black --check src/

# Apply formatting
black src/
```

### Run All Quality Checks
```bash
ruff check src/ && pylint src/ && mypy src/ --ignore-missing-imports && black --check src/
```

## Coverage Goals

- **Minimum**: 70% code coverage
- **Target**: 80%+ code coverage
- **View HTML Report**: `htmlcov/index.html` after running tests with coverage

## Writing New Tests

Follow the project's docstring conventions:

```python
def test_example_function(fixture_name):
    """
    Test description in present tense.

    Args:
        fixture_name: Description of the fixture

    Returns:
        None
    """
    # Arrange
    expected = "value"
    
    # Act
    result = function_to_test()
    
    # Assert
    assert result == expected
```

## Test Fixtures

Common fixtures available in `conftest.py`:

- `temp_dir`: Temporary directory for file operations
- `temp_config_path`: Temporary config file path
- `settings_instance`: Initialized Settings object
- `file_manager_instance`: Initialized FileManager object
- `sample_files`: Dictionary of sample test files

## Pre-Deployment Checklist

Before deploying, ensure all tests pass:

```bash
# 1. Run full test suite
pytest --cov=src --cov-report=term-missing

# 2. Check code quality
ruff check src/
pylint src/

# 3. Verify type hints
mypy src/ --ignore-missing-imports

# 4. Format code
black src/

# 5. Build executable (if tests pass)
pyinstaller WindowsExplorer.spec --clean --noconfirm
```
