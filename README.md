# Enhanced Geochemical Engine

A comprehensive geochemical speciation and equilibrium calculation system with multiple engines and a modern GUI.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PySide6](https://img.shields.io/badge/GUI-PySide6-orange.svg)](https://doc.qt.io/qtforpython/)

## 🚀 Features

- **Three Unified Engines**: Working, Enhanced, and Optimized geochemical engines
- **Modern GUI**: Professional PySide6-based interface with multiple tabs
- **Comprehensive Calculations**: Speciation, complexation, precipitation, conductivity
- **Export Functionality**: CSV export for conductivity data
- **Real-time Updates**: Dynamic calculations with progress tracking
- **Professional Visualization**: Tree-like structures and organized displays

## 📋 Requirements

- Python 3.8 or higher
- PySide6
- NumPy
- SciPy

## 🛠️ Installation

```bash
# Clone the repository
git clone https://github.com/your-username/enhanced-geochemical-engine.git
cd enhanced-geochemical-engine

# Install dependencies
pip install -r requirements.txt

# Run the application
python src/gui/organized_gui.py
```

## 🎯 Quick Start

1. **Launch the GUI**: Run `python src/gui/organized_gui.py`
2. **Input Parameters**: Set pH, temperature, and species concentrations
3. **Select Engine**: Choose from Working, Enhanced, or Optimized engines
4. **Calculate**: Click "Calculate" to run speciation calculations
5. **View Results**: Explore results across multiple tabs

## 📊 GUI Tabs

### Input Tab
- User-friendly input interface
- Unit conversions (mg/L, mol/L, meq/L, ppm CaCO3)
- H+ and OH- concentration integration
- Real-time charge balance calculation

### Results Tab
- Comprehensive calculation results
- Speciation data display
- Activity coefficients
- Mass balance information

### Weak Acid Speciation Tab
- Professional tree-like visualization
- Dynamic loading from pKas.json database
- Proper branching structure (├───, └───, │   )

### Complexes Tab
- Detailed complexation results
- Grouped by metal speciation
- Free ions and complexes display

### Precipitation Tab
- Mineral saturation analysis
- Consistent calculations across all engines
- Status indicators (saturated, near saturation, undersaturated)

### Conductivity Tab
- Multi-model conductivity calculations
- Physical properties display (viscosity, density, TDS)
- CSV export functionality
- Model comparisons (PHREEQC, Kohlrausch, Limiting, Extended)

### Summary Tab
- Consolidated results overview
- Physical properties section
- Professional formatting

## 🔬 Calculation Features

### Speciation Calculations
- Weak acid speciation (H2CO3, H3PO4, H2S, etc.)
- Metal hydroxide speciation
- Temperature-dependent calculations
- Activity coefficient corrections

### Complexation Modeling
- Metal-ligand complexation
- Stability constant calculations
- Speciation by metal type (Fe++, Fe+++, etc.)

### Precipitation Analysis
- Mineral saturation indices
- Precipitation potential assessment
- Multiple mineral databases

### Conductivity Modeling
- PHREEQC-compatible calculations
- Kohlrausch limiting law
- Extended models
- Temperature effects

## 🏗️ Architecture

### Engine Types

1. **Working Engine**: Core, stable engine for basic calculations
2. **Enhanced Engine**: Full-featured engine with all components
3. **Optimized Engine**: Performance-optimized version

### Database System
- JSON-based chemical databases
- Comprehensive species information
- Stability constants and physical properties

## 📁 Project Structure

```
Enhanced_Geochemical_Engine_Clean/
├── src/
│   ├── gui/                     # GUI components
│   │   ├── organized_gui.py     # Main GUI application
│   │   └── tabs/               # Individual tab implementations
│   ├── core/                   # Core calculation modules
│   ├── databases/              # Chemical databases
│   ├── base_engine.py          # Base engine class
│   ├── engine_working_unified.py
│   ├── enhanced_engine_unified.py
│   ├── engine_optimized_unified.py
│   └── conductivity_calculator.py
├── docs/                       # Documentation
├── examples/                   # Example files
├── tests/                      # Test files
├── requirements.txt            # Dependencies
└── README.md                  # This file
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/your-username/enhanced-geochemical-engine.git
cd enhanced-geochemical-engine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
python -m pytest tests/
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with PySide6 for the GUI framework
- Comprehensive geochemical modeling capabilities
- Professional documentation and testing

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/enhanced-geochemical-engine/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/enhanced-geochemical-engine/discussions)
- **Documentation**: Check the `docs/` directory for detailed guides

---

**Enhanced Geochemical Engine** - Professional geochemical modeling made simple! 🧪⚗️
 