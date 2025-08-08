# Contributing to Enhanced Geochemical Engine

Thank you for your interest in contributing to the Enhanced Geochemical Engine! This document provides guidelines and information for contributors.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Reporting Issues](#reporting-issues)
- [Feature Requests](#feature-requests)

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Create a branch** for your feature/fix
4. **Make your changes**
5. **Test your changes**
6. **Submit a pull request**

## Development Setup

### Prerequisites

- Python 3.8 or higher
- PySide6 (for GUI)
- NumPy
- SciPy
- Additional dependencies listed in `requirements.txt`

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/enhanced-geochemical-engine.git
cd enhanced-geochemical-engine

# Install dependencies
pip install -r requirements.txt

# Run the application
python src/gui/organized_gui.py
```

## Code Style

### Python Code

- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings for all public functions and classes
- Keep functions focused and reasonably sized
- Use type hints where appropriate

### Example

```python
def calculate_ionic_strength(concentrations: Dict[str, float]) -> float:
    """
    Calculate ionic strength from species concentrations.
    
    Args:
        concentrations: Dictionary of species concentrations in mol/L
        
    Returns:
        Ionic strength in mol/L
    """
    ionic_strength = 0.0
    for species, concentration in concentrations.items():
        charge = get_species_charge(species)
        ionic_strength += 0.5 * concentration * (charge ** 2)
    return ionic_strength
```

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_engine.py

# Run with coverage
python -m pytest --cov=src tests/
```

### Writing Tests

- Write tests for new features
- Ensure tests cover edge cases
- Use descriptive test names
- Follow the AAA pattern (Arrange, Act, Assert)

### Example Test

```python
def test_calculate_ionic_strength():
    """Test ionic strength calculation with known values."""
    # Arrange
    concentrations = {'Na+': 0.1, 'Cl-': 0.1}
    
    # Act
    ionic_strength = calculate_ionic_strength(concentrations)
    
    # Assert
    assert abs(ionic_strength - 0.1) < 1e-6
```

## Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new functionality
3. **Ensure all tests pass**
4. **Update CHANGELOG.md** with your changes
5. **Submit the pull request** with a clear description

### Pull Request Template

```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
- [ ] All tests pass
- [ ] New tests added for new functionality
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No breaking changes
```

## Reporting Issues

When reporting issues, please include:

1. **Operating System** and version
2. **Python version**
3. **Steps to reproduce** the issue
4. **Expected behavior**
5. **Actual behavior**
6. **Error messages** (if any)
7. **Screenshots** (if applicable)

## Feature Requests

For feature requests, please:

1. **Check existing issues** to avoid duplicates
2. **Provide a clear description** of the feature
3. **Explain the use case** and benefits
4. **Include examples** if possible

## Code of Conduct

- Be respectful and inclusive
- Focus on the code, not the person
- Help others learn and grow
- Be open to feedback and suggestions

## Getting Help

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Documentation**: Check the docs/ directory for detailed guides

## License

By contributing to this project, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing to the Enhanced Geochemical Engine! 🚀
