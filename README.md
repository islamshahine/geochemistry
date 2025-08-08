# Enhanced Geochemical Engine

A comprehensive Python-based geochemical modeling and speciation analysis tool with an intuitive graphical user interface.

## 🌟 Features

### Core Capabilities
- **Multi-Engine Architecture**: Three distinct geochemical engines (Working, Enhanced, Optimized) for different accuracy and performance needs
- **Comprehensive Speciation Analysis**: Complete aqueous speciation including complexation, precipitation, and weak acid/base equilibria
- **Advanced GUI**: Modern PySide6-based interface with tabbed organization
- **Real-time Calculations**: Multi-threaded processing with progress indicators
- **Export Capabilities**: CSV export for all results and data

### Chemical Modeling Features
- **Ionic Strength Calculations**: Davies, Extended Debye-Hückel, and SIT models
- **Activity Coefficients**: Multiple models for accurate thermodynamic calculations
- **Complexation Modeling**: Metal-ligand complex formation and stability
- **Precipitation Analysis**: Mineral saturation indices and solubility products
- **Conductivity Modeling**: PHREEQC, Kohlrausch, Limiting, and Extended models
- **Weak Acid/Base Speciation**: pH-dependent speciation with plotting capabilities

### GUI Components
- **Input Tab**: Comprehensive ion input with unit conversion and charge balance
- **Complexation Tab**: Detailed speciation analysis and complex formation
- **Precipitation Tab**: Mineral saturation analysis with color-coded status
- **Conductivity Tab**: Multiple conductivity models with comparison
- **Summary Tab**: Comprehensive results overview
- **Free Ions Tab**: Detailed free ion concentration analysis
- **Weak Acid Speciation Tab**: pH-dependent speciation with interactive plots

## 🚀 Quick Start

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/enhanced-geochemical-engine.git
   cd enhanced-geochemical-engine
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   cd src
   python gui/organized_gui.py
   ```

### Basic Usage

1. **Input Data**: Enter ion concentrations in the Input tab
2. **Set Parameters**: Configure temperature, pH, and other parameters
3. **Run Calculation**: Click "Calculate" to process the data
4. **View Results**: Navigate through tabs to examine different aspects of the results
5. **Export Data**: Use export functions to save results as CSV files

## 📁 Project Structure

```
Enhanced_Geochemical_Engine_Clean/
├── src/                          # Main source code
│   ├── gui/                      # Graphical user interface
│   │   ├── organized_gui.py      # Main GUI window
│   │   └── tabs/                 # Individual tab components
│   ├── core/                     # Core utilities
│   │   ├── constants.py          # Application constants
│   │   └── unit_converter.py     # Unit conversion utilities
│   ├── databases/                # Chemical databases
│   │   ├── complexes.json        # Complexation data
│   │   ├── solids.json           # Mineral data
│   │   ├── species_db.json       # Species information
│   │   └── pKas.json            # Acid dissociation constants
│   └── engines/                  # Geochemical engines
│       ├── engine_working_unified.py
│       ├── enhanced_engine_unified.py
│       └── engine_optimized_unified.py
├── docs/                         # Documentation
├── examples/                     # Example files
├── tests/                        # Test suite
└── requirements.txt              # Python dependencies
```

## 🔧 Architecture

### Engine System
The application features three distinct geochemical engines:

1. **Working Engine** (`engine_working_unified.py`)
   - High accuracy calculations
   - Comprehensive speciation analysis
   - Suitable for research and detailed analysis

2. **Enhanced Engine** (`enhanced_engine_unified.py`)
   - Balanced accuracy and performance
   - Advanced complexation modeling
   - Hybrid solver with fallback mechanisms

3. **Optimized Engine** (`engine_optimized_unified.py`)
   - Fast calculations for real-time applications
   - Simplified models for quick results
   - Suitable for iterative calculations

### GUI Architecture
- **Main Window**: `organized_gui.py` - Central application window
- **Tab System**: Modular tab components for different analysis types
- **Multi-threading**: QThread-based calculation processing
- **Signal/Slot**: Qt-based event handling for responsive UI

### Database System
- **JSON-based**: Lightweight, human-readable data storage
- **Modular**: Separate databases for different chemical entities
- **Extensible**: Easy to add new species, complexes, or minerals

## 📊 Key Features in Detail

### Input Processing
- **Unit Conversion**: Automatic conversion between mg/L, mol/L, mmol/L, meq/L, ppm CaCO3
- **Charge Balance**: Real-time charge balance calculation and display
- **pH Integration**: Automatic H+ and OH- calculation from pH
- **Validation**: Input validation and error handling

### Speciation Analysis
- **Free Ions**: Complete free ion concentration analysis
- **Complexation**: Metal-ligand complex formation and stability
- **Weak Acids**: pH-dependent speciation of weak acids and bases
- **Activity Coefficients**: Multiple models for thermodynamic accuracy

### Precipitation Analysis
- **Mineral Database**: 77+ minerals with solubility products
- **Saturation Indices**: SI calculation and interpretation
- **Color Coding**: Visual status indicators (Saturated, Near Saturation, Undersaturated)
- **IAP Calculation**: Ion Activity Product calculations

### Conductivity Modeling
- **Multiple Models**: PHREEQC, Kohlrausch, Limiting, Extended
- **Species Contributions**: Individual ion contributions to conductivity
- **Temperature Effects**: Temperature-dependent conductivity calculations
- **Model Comparison**: Side-by-side comparison of different models

## 🧪 Chemical Models

### Activity Coefficient Models
- **Davies Equation**: Simple, widely-used model
- **Extended Debye-Hückel**: More accurate for higher ionic strengths
- **SIT (Specific Ion Interaction Theory)**: Advanced model for complex solutions

### Conductivity Models
- **PHREEQC Model**: Based on PHREEQC database
- **Kohlrausch Model**: Classical limiting law approach
- **Limiting Model**: Simplified conductivity calculation
- **Extended Model**: Comprehensive conductivity modeling

### Speciation Models
- **Complexation**: Metal-ligand complex formation
- **Weak Acid/Base**: pH-dependent speciation
- **Precipitation**: Mineral solubility and saturation
- **Redox**: Oxidation-reduction reactions (if applicable)

## 📈 Performance

### Calculation Speed
- **Working Engine**: ~2-5 seconds for typical problems
- **Enhanced Engine**: ~1-3 seconds with hybrid solver
- **Optimized Engine**: ~0.5-2 seconds for fast results

### Memory Usage
- **Typical**: 50-100 MB RAM
- **Large Problems**: Up to 200 MB for complex systems
- **Database Loading**: ~10-20 MB for chemical databases

## 🔍 Troubleshooting

### Common Issues

1. **GUI Not Starting**
   - Ensure PySide6 is installed: `pip install PySide6`
   - Check Python version (3.8+ required)

2. **Calculation Errors**
   - Verify input data is within reasonable ranges
   - Check for missing required ions
   - Ensure temperature is set correctly

3. **Export Issues**
   - Ensure write permissions in target directory
   - Check available disk space

### Debug Mode
Enable debug output by setting environment variable:
```bash
export DEBUG_MODE=1
python gui/organized_gui.py
```

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed contribution guidelines.

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **PHREEQC**: Reference for geochemical calculations
- **PySide6**: Qt framework for the GUI
- **NumPy**: Numerical computing foundation
- **Scientific Community**: For geochemical data and models

## 📞 Support

- **Issues**: Report bugs and feature requests on GitHub
- **Documentation**: See the `docs/` directory for detailed documentation
- **Examples**: Check the `examples/` directory for usage examples

## 🔄 Version History

See [CHANGELOG.md](CHANGELOG.md) for detailed version history and updates.

---

**Note**: This software is designed for educational and research purposes. Always validate results against experimental data for critical applications.
 