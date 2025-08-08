# Enhanced Geochemical Engine - Installation Guide

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation Methods](#installation-methods)
3. [Dependencies](#dependencies)
4. [Configuration](#configuration)
5. [Troubleshooting](#troubleshooting)
6. [Development Setup](#development-setup)

## System Requirements

### Minimum Requirements
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher
- **RAM**: 4 GB minimum, 8 GB recommended
- **Storage**: 500 MB available space
- **Display**: 1024x768 minimum resolution

### Recommended Requirements
- **Operating System**: Windows 11, macOS 12+, or Ubuntu 20.04+
- **Python**: 3.9 or higher
- **RAM**: 8 GB or more
- **Storage**: 1 GB available space
- **Display**: 1920x1080 or higher resolution
- **CPU**: Multi-core processor (4+ cores recommended)

### Python Version Compatibility
- **Python 3.8**: Full compatibility
- **Python 3.9**: Full compatibility (recommended)
- **Python 3.10**: Full compatibility
- **Python 3.11**: Full compatibility
- **Python 3.12**: Full compatibility

## Installation Methods

### Method 1: Direct Installation (Recommended)

#### Step 1: Clone the Repository
```bash
# Clone the repository
git clone https://github.com/yourusername/enhanced-geochemical-engine.git

# Navigate to the project directory
cd enhanced-geochemical-engine
```

#### Step 2: Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

#### Step 4: Verify Installation
```bash
# Navigate to source directory
cd src

# Run the application
python gui/organized_gui.py
```

### Method 2: Using pip (Alternative)

#### Step 1: Install via pip
```bash
# Install the package
pip install enhanced-geochemical-engine

# Or install from GitHub
pip install git+https://github.com/yourusername/enhanced-geochemical-engine.git
```

#### Step 2: Run the Application
```bash
# Run the GUI
python -m enhanced_geochemical_engine
```

### Method 3: Docker Installation

#### Step 1: Create Dockerfile
```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/

# Set environment variables
ENV PYTHONPATH=/app/src

# Expose port (if needed)
EXPOSE 8080

# Run the application
CMD ["python", "src/gui/organized_gui.py"]
```

#### Step 2: Build and Run
```bash
# Build the Docker image
docker build -t enhanced-geochemical-engine .

# Run the container
docker run -it --rm enhanced-geochemical-engine
```

## Dependencies

### Core Dependencies

#### Required Packages
```txt
PySide6>=6.0.0          # GUI framework
numpy>=1.21.0            # Numerical computing
scipy>=1.7.0             # Scientific computing
matplotlib>=3.5.0        # Plotting
pandas>=1.3.0            # Data manipulation
```

#### Optional Packages
```txt
jupyter>=1.0.0           # Jupyter notebooks
pytest>=6.0.0            # Testing framework
black>=21.0.0            # Code formatting
flake8>=3.8.0            # Code linting
```

### System Dependencies

#### Windows
- **Visual C++ Redistributable**: Required for some Python packages
- **Git**: For version control (optional but recommended)

#### macOS
- **Xcode Command Line Tools**: Required for some Python packages
```bash
xcode-select --install
```

#### Linux (Ubuntu/Debian)
```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install python3-dev python3-pip python3-venv
sudo apt-get install libgl1-mesa-glx libglib2.0-0
```

#### Linux (CentOS/RHEL)
```bash
# Install system dependencies
sudo yum install python3-devel python3-pip
sudo yum install mesa-libGL
```

### Dependency Installation

#### Automatic Installation
```bash
# Install all dependencies
pip install -r requirements.txt
```

#### Manual Installation
```bash
# Install core dependencies
pip install PySide6 numpy scipy matplotlib pandas

# Install optional dependencies
pip install jupyter pytest black flake8
```

#### Troubleshooting Dependencies

##### PySide6 Issues
```bash
# On Windows, if PySide6 fails to install:
pip install --upgrade pip
pip install PySide6 --force-reinstall

# On Linux, if GUI doesn't work:
sudo apt-get install libxcb-xinerama0
```

##### NumPy/SciPy Issues
```bash
# If NumPy/SciPy installation fails:
pip install --upgrade setuptools wheel
pip install numpy scipy --no-cache-dir
```

## Configuration

### Environment Variables

#### Setting Environment Variables
```bash
# Windows (Command Prompt)
set PYTHONPATH=%PYTHONPATH%;C:\path\to\enhanced-geochemical-engine\src
set DEBUG_MODE=1

# Windows (PowerShell)
$env:PYTHONPATH = "$env:PYTHONPATH;C:\path\to\enhanced-geochemical-engine\src"
$env:DEBUG_MODE = "1"

# macOS/Linux
export PYTHONPATH=$PYTHONPATH:/path/to/enhanced-geochemical-engine/src
export DEBUG_MODE=1
```

#### Configuration File
Create a `config.ini` file in the project root:
```ini
[Application]
debug_mode = false
log_level = INFO
cache_size = 1000

[GUI]
window_width = 1400
window_height = 900
theme = default

[Engines]
default_engine = enhanced
max_iterations = 1000
convergence_tolerance = 1e-6

[Database]
auto_load = true
cache_databases = true
```

### Database Configuration

#### Database Paths
The application uses JSON databases located in `src/databases/`:
- `species_db.json`: Chemical species information
- `complexes.json`: Complexation data
- `solids.json`: Mineral solubility data
- `pKas.json`: Acid dissociation constants

#### Custom Database Setup
```python
# Create custom database configuration
custom_config = {
    'database_path': '/path/to/custom/databases',
    'species_db': 'custom_species.json',
    'complexes_db': 'custom_complexes.json',
    'solids_db': 'custom_solids.json',
    'pkas_db': 'custom_pkas.json'
}
```

### Engine Configuration

#### Engine Selection
```python
# Available engines
engines = {
    'working': 'High accuracy, slower calculations',
    'enhanced': 'Balanced accuracy and performance',
    'optimized': 'Fast calculations, simplified models'
}
```

#### Engine Parameters
```python
# Working Engine parameters
working_params = {
    'max_iterations': 1000,
    'convergence_tolerance': 1e-6,
    'activity_model': 'davies',
    'include_hydroxide_speciation': True
}

# Enhanced Engine parameters
enhanced_params = {
    'max_iterations': 500,
    'convergence_tolerance': 1e-5,
    'hybrid_solver': True,
    'fallback_engine': 'working'
}

# Optimized Engine parameters
optimized_params = {
    'max_iterations': 100,
    'convergence_tolerance': 1e-4,
    'simplified_models': True,
    'cache_results': True
}
```

## Troubleshooting

### Common Installation Issues

#### Python Version Issues
```bash
# Check Python version
python --version

# If Python 3.8+ is not available:
# Windows: Download from python.org
# macOS: Install via Homebrew
brew install python@3.9

# Linux: Install via package manager
sudo apt-get install python3.9
```

#### Virtual Environment Issues
```bash
# Create virtual environment with specific Python version
python3.9 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Verify Python version in virtual environment
python --version
```

#### Dependency Installation Issues
```bash
# Upgrade pip
pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v

# Install with force reinstall
pip install -r requirements.txt --force-reinstall
```

### GUI Issues

#### PySide6 Installation Problems
```bash
# On Windows
pip install PySide6 --force-reinstall

# On Linux
sudo apt-get install libxcb-xinerama0
sudo apt-get install libxcb-icccm4
sudo apt-get install libxcb-image0
sudo apt-get install libxcb-keysyms1
sudo apt-get install libxcb-randr0
sudo apt-get install libxcb-render-util0

# On macOS
brew install qt6
```

#### Display Issues
```bash
# Set display environment variable (Linux)
export DISPLAY=:0

# Run with specific display
python gui/organized_gui.py --display :0
```

#### Window Geometry Issues
```bash
# Run with specific window size
python gui/organized_gui.py --width 1200 --height 800

# Run in fullscreen mode
python gui/organized_gui.py --fullscreen
```

### Calculation Issues

#### Memory Issues
```bash
# Increase Python memory limit
python -X maxsize=2G gui/organized_gui.py

# Run with garbage collection
python -X dev gui/organized_gui.py
```

#### Convergence Issues
```python
# Modify engine parameters
engine_params = {
    'max_iterations': 2000,
    'convergence_tolerance': 1e-8,
    'relaxation_factor': 0.5
}
```

### Database Issues

#### Database Loading Errors
```bash
# Check database file permissions
ls -la src/databases/

# Verify JSON syntax
python -m json.tool src/databases/species_db.json

# Recreate databases if corrupted
python scripts/rebuild_databases.py
```

#### Missing Database Files
```bash
# Download databases from repository
git checkout src/databases/

# Or regenerate databases
python scripts/generate_databases.py
```

### Performance Issues

#### Slow Calculations
```python
# Use optimized engine for speed
engine = OptimizedEngine()

# Reduce calculation complexity
params = {
    'max_iterations': 100,
    'simplified_models': True,
    'cache_results': True
}
```

#### Memory Usage
```python
# Enable memory optimization
import gc
gc.enable()

# Clear cache periodically
engine.clear_cache()
```

## Development Setup

### Development Environment

#### Install Development Dependencies
```bash
# Install development tools
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

#### Code Formatting
```bash
# Format code with Black
black src/

# Check code style
flake8 src/

# Sort imports
isort src/
```

#### Testing Setup
```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_engines.py::test_working_engine
```

### Debugging

#### Enable Debug Mode
```bash
# Set debug environment variable
export DEBUG_MODE=1

# Run with debug output
python -u gui/organized_gui.py
```

#### Logging Configuration
```python
# Configure logging
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

#### Profiling
```bash
# Profile with cProfile
python -m cProfile -o profile.stats gui/organized_gui.py

# Analyze profile
python -c "import pstats; pstats.Stats('profile.stats').sort_stats('cumulative').print_stats(20)"
```

### Building Executable

#### Using PyInstaller
```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
pyinstaller --onefile --windowed src/gui/organized_gui.py

# Build with additional data
pyinstaller --onefile --windowed --add-data "src/databases:databases" src/gui/organized_gui.py
```

#### Using cx_Freeze
```bash
# Install cx_Freeze
pip install cx_Freeze

# Build executable
python setup.py build
```

### Continuous Integration

#### GitHub Actions
Create `.github/workflows/ci.yml`:
```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    - name: Run tests
      run: pytest tests/
    - name: Check formatting
      run: black --check src/
```

This installation guide provides comprehensive instructions for setting up the Enhanced Geochemical Engine on various platforms and configurations.
