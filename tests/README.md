# Test Suite for Enhanced Geochemical Speciation Engine

This directory contains a comprehensive test suite for the Enhanced Geochemical Speciation Engine. The tests cover all major components including core functionality, database management, engine calculations, GUI components, performance monitoring, and integration testing.

## 📁 Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Pytest configuration and fixtures
├── test_core.py             # Core functionality tests
├── test_database_manager.py # Database management tests
├── test_engine.py           # Engine calculation tests
├── test_gui.py              # GUI component tests
├── test_performance.py      # Performance monitoring tests
├── test_integration.py      # Integration tests
├── run_tests.py             # Test runner script
└── README.md               # This file
```

## 🚀 Quick Start

### Run All Tests
```bash
python tests/run_tests.py
```

### Run Specific Test Categories
```bash
# Core functionality tests
python tests/run_tests.py --core

# Database management tests
python tests/run_tests.py --test-pattern test_database_manager.py

# GUI tests
python tests/run_tests.py --gui

# Integration tests
python tests/run_tests.py --integration

# Performance tests
python tests/run_tests.py --performance
```

### Run with Coverage Analysis
```bash
python tests/run_tests.py --coverage
```

### Run with HTML Report
```bash
python tests/run_tests.py --html-report
```

### Quick Development Tests
```bash
python tests/run_tests.py --quick
```

## 📋 Test Categories

### 1. Core Tests (`test_core.py`)
Tests for core functionality including:
- Constants and configurations
- Unit conversion utilities
- Basic geochemical calculations
- Input validation

**Key Tests:**
- Molecular weights and valence validation
- Unit conversion (mg/L ↔ mmol/L ↔ meq/L)
- Ionic strength calculation
- Activity coefficient calculation (Davies equation)
- Charge balance validation

### 2. Database Manager Tests (`test_database_manager.py`)
Tests for database management functionality:
- Database loading and caching
- Search functionality
- Data validation
- Error handling

**Key Tests:**
- Complexes database loading
- Solids database loading
- Species database loading
- Search by cation/anion/type
- Database integrity validation
- Error handling for missing/corrupted files

### 3. Engine Tests (`test_engine.py`)
Tests for the main calculation engine:
- Speciation calculations
- Complex formation
- Precipitation calculations
- Redox calculations
- Activity coefficient calculations

**Key Tests:**
- Complete speciation workflow
- Complex formation with high concentrations
- Precipitation with supersaturated conditions
- Redox potential calculations
- Ionic strength and activity coefficients
- Error handling for invalid inputs

### 4. GUI Tests (`test_gui.py`)
Tests for GUI components:
- Main window functionality
- Input table operations
- Results table population
- File operations
- Error handling in UI

**Key Tests:**
- Window initialization
- Tab creation and navigation
- Input validation in UI
- Unit conversion in UI
- Table population with sample data
- Dark mode functionality
- File save/load operations

### 5. Performance Tests (`test_performance.py`)
Tests for performance monitoring:
- Performance tracking
- Memory monitoring
- CPU monitoring
- Profiling functionality
- Optimization techniques

**Key Tests:**
- Performance monitoring sessions
- Metric logging and analysis
- Memory and CPU profiling
- Caching functionality
- Batch processing
- Parallel processing
- Algorithm complexity analysis

### 6. Integration Tests (`test_integration.py`)
Tests for complete system integration:
- End-to-end workflows
- Component interaction
- Data consistency
- Error propagation

**Key Tests:**
- Complete speciation workflow
- Database integration
- Input processing integration
- Results consistency validation
- Scalability testing
- External data integration

## 🛠️ Test Configuration

### Pytest Configuration (`conftest.py`)
The `conftest.py` file provides:
- Common fixtures for all tests
- Test data generators
- Mock objects for testing
- Custom pytest markers
- Environment checking

### Test Fixtures
- `test_data_dir`: Temporary directory for test data
- `sample_input_data`: Sample input data for testing
- `sample_results_data`: Sample results data for testing
- `test_databases`: Test database files
- `mock_engine`: Mock engine for testing
- `mock_database_manager`: Mock database manager
- `mock_input_processor`: Mock input processor
- `gui_available`: Check for GUI availability
- `mock_gui_app`: Mock GUI application

## 📊 Test Markers

The test suite uses custom pytest markers:

- `@pytest.mark.slow`: Slow tests (can be skipped with `-m "not slow"`)
- `@pytest.mark.integration`: Integration tests
- `@pytest.mark.gui`: GUI tests
- `@pytest.mark.performance`: Performance tests

## 🔧 Running Tests

### Using the Test Runner Script
```bash
# Check test environment
python tests/run_tests.py --check-env

# Run all tests
python tests/run_tests.py

# Run with verbose output
python tests/run_tests.py --verbose

# Run with coverage
python tests/run_tests.py --coverage

# Run specific test file
python tests/run_tests.py --test-pattern test_core.py

# Run tests with specific markers
python tests/run_tests.py --markers "gui and not slow"
```

### Using pytest Directly
```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_core.py

# Run with verbose output
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test class
pytest tests/test_core.py::TestConstants

# Run specific test method
pytest tests/test_core.py::TestConstants::test_molecular_weights_exist
```

## 📈 Coverage Analysis

To generate coverage reports:

```bash
# Install coverage tools
pip install pytest-cov

# Run with coverage
python tests/run_tests.py --coverage

# This will generate:
# - Terminal coverage report
# - HTML coverage report in htmlcov/
```

## 🐛 Debugging Tests

### Running Individual Tests
```bash
# Run a specific test with maximum verbosity
pytest tests/test_core.py::TestConstants::test_molecular_weights_exist -vvv

# Run with print statements visible
pytest tests/test_core.py -s

# Run with debugger
pytest tests/test_core.py --pdb
```

### Test Output
- ✅ Passed tests
- ❌ Failed tests with detailed error messages
- ⚠️ Warnings and skipped tests
- 📊 Coverage statistics

## 🔄 Continuous Integration

The test suite is designed to work with CI/CD systems:

```yaml
# Example GitHub Actions workflow
- name: Run Tests
  run: |
    python tests/run_tests.py --coverage
    python tests/run_tests.py --html-report
```

## 📝 Adding New Tests

### Creating a New Test File
1. Create a new file `test_<component>.py`
2. Import required modules and fixtures
3. Create test classes with descriptive names
4. Add comprehensive test methods

### Example Test Structure
```python
import pytest
from src.component import Component

class TestComponent:
    """Test component functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.component = Component()
    
    def test_basic_functionality(self):
        """Test basic component functionality."""
        result = self.component.process("test_input")
        assert result is not None
    
    def test_error_handling(self):
        """Test error handling."""
        with pytest.raises(ValueError):
            self.component.process(None)
```

### Using Fixtures
```python
def test_with_fixture(sample_input_data):
    """Test using fixture data."""
    result = process_data(sample_input_data)
    assert 'expected_key' in result
```

## 🎯 Best Practices

1. **Test Isolation**: Each test should be independent
2. **Descriptive Names**: Use clear, descriptive test names
3. **Comprehensive Coverage**: Test both success and failure cases
4. **Mock External Dependencies**: Use mocks for external systems
5. **Fast Execution**: Keep tests fast for quick feedback
6. **Clear Assertions**: Use specific assertions with clear messages

## 📚 Dependencies

Required packages for testing:
```bash
pip install pytest pytest-cov pytest-html
```

Optional packages:
```bash
pip install pytest-xdist  # For parallel test execution
pip install pytest-mock   # For advanced mocking
```

## 🤝 Contributing

When adding new features:
1. Write tests first (TDD approach)
2. Ensure all tests pass
3. Add appropriate test coverage
4. Update this README if needed

## 📞 Support

For test-related issues:
1. Check the test output for specific error messages
2. Run individual tests to isolate issues
3. Check the test environment with `--check-env`
4. Review the test fixtures in `conftest.py` 
 