# Enhanced Geochemical Engine - Technical Documentation

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Engine System](#engine-system)
3. [GUI Architecture](#gui-architecture)
4. [Database System](#database-system)
5. [Chemical Models](#chemical-models)
6. [Algorithms](#algorithms)
7. [Performance Optimization](#performance-optimization)
8. [Error Handling](#error-handling)
9. [Testing Strategy](#testing-strategy)
10. [Deployment](#deployment)

## Architecture Overview

### System Design
The Enhanced Geochemical Engine follows a modular, layered architecture:

```
┌─────────────────────────────────────┐
│              GUI Layer              │
│  (PySide6-based User Interface)    │
├─────────────────────────────────────┤
│           Business Logic            │
│    (Calculation Engines)           │
├─────────────────────────────────────┤
│           Data Layer               │
│    (JSON Databases)                │
├─────────────────────────────────────┤
│           Core Utilities           │
│  (Unit Conversion, Constants)      │
└─────────────────────────────────────┘
```

### Key Components

#### 1. GUI Layer (`src/gui/`)
- **Main Window**: `organized_gui.py` - Central application controller
- **Tab System**: Modular tab components for different analysis types
- **Widgets**: Custom widgets for input, display, and interaction

#### 2. Engine Layer (`src/`)
- **Working Engine**: `engine_working_unified.py` - High accuracy calculations
- **Enhanced Engine**: `enhanced_engine_unified.py` - Balanced performance
- **Optimized Engine**: `engine_optimized_unified.py` - Fast calculations

#### 3. Data Layer (`src/databases/`)
- **Chemical Databases**: JSON files containing thermodynamic data
- **Database Manager**: `database_manager.py` - Data access and validation

#### 4. Core Layer (`src/core/`)
- **Constants**: `constants.py` - Application-wide constants
- **Unit Converter**: `unit_converter.py` - Unit conversion utilities

## Engine System

### Engine Architecture

#### Working Engine (`engine_working_unified.py`)
```python
class WorkingEngine:
    def __init__(self):
        self.temperature = 25.0
        self.ionic_strength_model = "davies"
    
    def calculate_speciation(self, input_data):
        # Comprehensive speciation calculation
        # Includes complexation, precipitation, activity coefficients
        pass
    
    def calculate_precipitation(self, free_ions, activity_coeffs):
        # Mineral saturation analysis
        # IAP and SI calculations
        pass
```

**Features:**
- High accuracy thermodynamic calculations
- Comprehensive speciation analysis
- Advanced activity coefficient models
- Detailed error checking and validation

**Use Cases:**
- Research applications
- Detailed analysis
- Validation of results
- High-precision calculations

#### Enhanced Engine (`enhanced_engine_unified.py`)
```python
class EnhancedEngine:
    def __init__(self):
        self.hybrid_solver = True
        self.fallback_engine = "working"
    
    def calculate_speciation(self, input_data):
        # Hybrid solver with fallback
        try:
            return self.fast_solver(input_data)
        except ConvergenceError:
            return self.fallback_solver(input_data)
```

**Features:**
- Hybrid solver with fallback mechanisms
- Balanced accuracy and performance
- Advanced complexation modeling
- Automatic error recovery

**Use Cases:**
- General applications
- Real-time calculations
- Interactive analysis
- Robust performance

#### Optimized Engine (`engine_optimized_unified.py`)
```python
class OptimizedEngine:
    def __init__(self):
        self.simplified_models = True
        self.cache_results = True
    
    def calculate_speciation(self, input_data):
        # Simplified models for speed
        # Cached results for repeated calculations
        pass
```

**Features:**
- Simplified thermodynamic models
- Result caching for performance
- Fast calculations
- Memory optimization

**Use Cases:**
- Real-time applications
- Iterative calculations
- Large-scale simulations
- Performance-critical scenarios

### Engine Selection Strategy

```python
def select_engine(accuracy_requirement, performance_requirement):
    if accuracy_requirement == "high":
        return "working"
    elif performance_requirement == "high":
        return "optimized"
    else:
        return "enhanced"
```

## GUI Architecture

### Main Window Structure

#### Organized GUI (`organized_gui.py`)
```python
class OrganizedGeochemicalGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_threading()
        self.setup_connections()
    
    def setup_ui(self):
        # Central widget with tab system
        self.central_widget = QWidget()
        self.tab_widget = QTabWidget()
        
        # Add individual tabs
        self.input_tab = InputTab()
        self.complexation_tab = ComplexationTab()
        self.precipitation_tab = PrecipitationTab()
        # ... other tabs
```

### Tab System Architecture

#### Tab Base Class
```python
class BaseTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.setup_connections()
    
    def setup_ui(self):
        # Common UI setup
        pass
    
    def update_results(self, results):
        # Common result update method
        pass
```

#### Individual Tab Components

**Input Tab (`input_tab.py`)**
- Ion input widgets with unit conversion
- Real-time charge balance calculation
- pH integration with H+/OH- calculation
- Input validation and error handling

**Complexation Tab (`complexes_tab.py`)**
- Free ions display with activity coefficients
- Complex formation analysis
- Hydroxide speciation
- Filtering and sorting capabilities

**Precipitation Tab (`precipitation_tab.py`)**
- Mineral saturation analysis
- IAP and SI calculations
- Color-coded status display
- Export functionality

**Conductivity Tab (`conductivity_tab.py`)**
- Multiple conductivity models
- Temperature effects
- Species contributions
- Comprehensive export

### Multi-threading Architecture

#### Calculation Thread
```python
class CalculationThread(QThread):
    finished = pyqtSignal(dict)
    progress = pyqtSignal(int)
    error = pyqtSignal(str)
    
    def __init__(self, engine, input_data):
        super().__init__()
        self.engine = engine
        self.input_data = input_data
    
    def run(self):
        try:
            results = self.engine.calculate_speciation(self.input_data)
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))
```

#### Thread Management
```python
def start_calculation(self):
    self.calculation_thread = CalculationThread(
        self.selected_engine, 
        self.get_input_data()
    )
    self.calculation_thread.finished.connect(self.on_calculation_finished)
    self.calculation_thread.error.connect(self.on_calculation_error)
    self.calculation_thread.start()
```

## Database System

### Database Structure

#### JSON Database Format
```json
{
    "species_name": {
        "molecular_weight": 58.44,
        "valence": 1,
        "charge": 1,
        "type": "cation"
    }
}
```

#### Database Types

**Species Database (`species_db.json`)**
- Chemical species information
- Molecular weights and valences
- Charge and type classification

**Complexes Database (`complexes.json`)**
- Metal-ligand complexes
- Formation constants
- Reactant stoichiometry

**Solids Database (`solids.json`)**
- Mineral solubility products
- Temperature dependencies
- Reactant stoichiometry

**pKas Database (`pKas.json`)**
- Acid dissociation constants
- Temperature dependencies
- Species relationships

### Database Manager

#### Database Access
```python
class DatabaseManager:
    def __init__(self):
        self.databases = {}
        self.load_databases()
    
    def load_databases(self):
        # Load all JSON databases
        self.species_db = self.load_json("species_db.json")
        self.complexes_db = self.load_json("complexes.json")
        self.solids_db = self.load_json("solids.json")
        self.pkas_db = self.load_json("pKas.json")
    
    def get_species_info(self, species_name):
        return self.species_db.get(species_name, {})
    
    def get_complex_info(self, complex_name):
        return self.complexes_db.get(complex_name, {})
```

## Chemical Models

### Activity Coefficient Models

#### Davies Equation
```python
def davies_activity_coefficient(ionic_strength, charge, temperature):
    """
    Calculate activity coefficient using Davies equation
    """
    A = 1.82483e6 * (density * temperature) ** 0.5 / (dielectric_constant * temperature) ** 1.5
    log_gamma = -A * abs(charge) * (ionic_strength ** 0.5 / (1 + ionic_strength ** 0.5) - 0.3 * ionic_strength)
    return 10 ** log_gamma
```

#### Extended Debye-Hückel
```python
def extended_debye_huckel(ionic_strength, charge, ion_size, temperature):
    """
    Calculate activity coefficient using Extended Debye-Hückel equation
    """
    A = calculate_A_parameter(temperature)
    B = calculate_B_parameter(temperature)
    log_gamma = -A * abs(charge) * ionic_strength ** 0.5 / (1 + B * ion_size * ionic_strength ** 0.5)
    return 10 ** log_gamma
```

#### SIT Model
```python
def sit_activity_coefficient(ionic_strength, charge, sit_parameters):
    """
    Calculate activity coefficient using SIT model
    """
    # Specific Ion Interaction Theory implementation
    # Includes ion-specific interaction parameters
    pass
```

### Conductivity Models

#### PHREEQC Model
```python
def phreeqc_conductivity(species_concentrations, temperature):
    """
    Calculate conductivity using PHREEQC model
    """
    total_conductivity = 0
    for species, concentration in species_concentrations.items():
        equivalent_conductivity = get_phreeqc_equivalent_conductivity(species, temperature)
        total_conductivity += concentration * equivalent_conductivity
    return total_conductivity
```

#### Kohlrausch Model
```python
def kohlrausch_conductivity(ionic_strength, temperature):
    """
    Calculate conductivity using Kohlrausch limiting law
    """
    limiting_conductivity = calculate_limiting_conductivity(temperature)
    conductivity = limiting_conductivity * (1 - kohlrausch_constant * ionic_strength ** 0.5)
    return conductivity
```

### Speciation Models

#### Complexation
```python
def calculate_complexation(free_ions, complexes_db, temperature):
    """
    Calculate metal-ligand complex formation
    """
    complex_concentrations = {}
    for complex_name, complex_data in complexes_db.items():
        formation_constant = complex_data.get('formation_constant', 0)
        reactants = complex_data.get('reactants', {})
        
        # Calculate complex concentration using formation constant
        complex_conc = calculate_complex_concentration(
            free_ions, reactants, formation_constant, temperature
        )
        complex_concentrations[complex_name] = complex_conc
    
    return complex_concentrations
```

#### Precipitation
```python
def calculate_precipitation(free_ions, activity_coeffs, solids_db):
    """
    Calculate mineral saturation and precipitation
    """
    precipitation_results = {}
    for mineral_name, mineral_data in solids_db.items():
        ksp = mineral_data.get('ksp', 0)
        reactants = mineral_data.get('reactants', {})
        
        # Calculate IAP
        iap = calculate_iap(free_ions, activity_coeffs, reactants)
        
        # Calculate SI
        si = math.log10(iap / ksp) if iap > 0 and ksp > 0 else -999.0
        
        precipitation_results[mineral_name] = {
            'iap': iap,
            'ksp': ksp,
            'si': si,
            'status': determine_status(si, 0.0)
        }
    
    return precipitation_results
```

## Algorithms

### Ionic Strength Calculation
```python
def calculate_ionic_strength(concentrations, charges):
    """
    Calculate ionic strength: I = 0.5 * Σ(ci * zi²)
    """
    ionic_strength = 0.0
    for species, concentration in concentrations.items():
        charge = charges.get(species, 0)
        ionic_strength += 0.5 * concentration * charge ** 2
    return ionic_strength
```

### Charge Balance Calculation
```python
def calculate_charge_balance(concentrations, charges):
    """
    Calculate charge balance and error
    """
    total_positive = 0.0
    total_negative = 0.0
    
    for species, concentration in concentrations.items():
        charge = charges.get(species, 0)
        if charge > 0:
            total_positive += concentration * charge
        elif charge < 0:
            total_negative += abs(concentration * charge)
    
    total_charge = total_positive + total_negative
    charge_balance_error = abs(total_positive - total_negative) / total_charge * 100
    
    return {
        'positive': total_positive,
        'negative': total_negative,
        'total': total_charge,
        'error_percent': charge_balance_error
    }
```

### Unit Conversion
```python
def convert_concentration(value, from_unit, to_unit, molecular_weight, valence):
    """
    Convert between concentration units
    """
    # Convert to mol/L first
    mol_per_l = convert_to_mol_per_l(value, from_unit, molecular_weight, valence)
    
    # Convert to target unit
    return convert_from_mol_per_l(mol_per_l, to_unit, molecular_weight, valence)
```

### Mass Balance Calculation
```python
def calculate_mass_balance(totals, free_ions, complex_concentrations, precipitated_concentrations):
    """
    Calculate mass balance for each element
    """
    mass_balances = {}
    for element, total_conc in totals.items():
        free_conc = free_ions.get(element, 0.0)
        complexed_conc = calculate_complexed_concentration(element, complex_concentrations)
        precipitated_conc = precipitated_concentrations.get(element, 0.0)
        
        calculated_total = free_conc + complexed_conc + precipitated_conc
        balance_error = abs(total_conc - calculated_total) / total_conc * 100 if total_conc > 0 else 0
        
        mass_balances[element] = {
            'total': total_conc,
            'free': free_conc,
            'complexed': complexed_conc,
            'precipitated': precipitated_conc,
            'calculated_total': calculated_total,
            'balance_error': balance_error
        }
    
    return mass_balances
```

## Performance Optimization

### Caching Strategy
```python
class CalculationCache:
    def __init__(self):
        self.cache = {}
        self.max_size = 1000
    
    def get_cached_result(self, input_hash):
        return self.cache.get(input_hash)
    
    def cache_result(self, input_hash, result):
        if len(self.cache) >= self.max_size:
            # Remove oldest entries
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
        self.cache[input_hash] = result
```

### Memory Management
```python
def optimize_memory_usage():
    """
    Memory optimization strategies
    """
    # Use numpy arrays for large datasets
    # Implement lazy loading for databases
    # Clear intermediate results
    # Use generators for large iterations
    pass
```

### Calculation Optimization
```python
def optimize_calculations():
    """
    Calculation optimization strategies
    """
    # Vectorize calculations using NumPy
    # Use compiled functions for critical paths
    # Implement early termination for convergence
    # Parallel processing for independent calculations
    pass
```

## Error Handling

### Exception Hierarchy
```python
class GeochemicalError(Exception):
    """Base exception for geochemical calculations"""
    pass

class ConvergenceError(GeochemicalError):
    """Raised when calculations fail to converge"""
    pass

class ValidationError(GeochemicalError):
    """Raised when input data is invalid"""
    pass

class DatabaseError(GeochemicalError):
    """Raised when database operations fail"""
    pass
```

### Error Recovery
```python
def robust_calculation(engine, input_data):
    """
    Robust calculation with error recovery
    """
    try:
        return engine.calculate_speciation(input_data)
    except ConvergenceError:
        # Try with different parameters
        return engine.calculate_speciation_with_fallback(input_data)
    except ValidationError:
        # Validate and correct input data
        corrected_data = validate_and_correct(input_data)
        return engine.calculate_speciation(corrected_data)
    except Exception as e:
        # Log error and return partial results
        log_error(e)
        return get_partial_results(input_data)
```

### Input Validation
```python
def validate_input_data(input_data):
    """
    Comprehensive input validation
    """
    errors = []
    
    # Check concentration ranges
    for ion, concentration in input_data['concentrations'].items():
        if concentration < 0:
            errors.append(f"Negative concentration for {ion}")
        elif concentration > MAX_CONCENTRATION:
            errors.append(f"Concentration too high for {ion}")
    
    # Check temperature range
    temperature = input_data.get('temperature', 25.0)
    if temperature < 0 or temperature > 100:
        errors.append("Temperature out of valid range (0-100°C)")
    
    # Check pH range
    ph = input_data.get('ph', 7.0)
    if ph < 0 or ph > 14:
        errors.append("pH out of valid range (0-14)")
    
    return errors
```

## Testing Strategy

### Unit Testing
```python
def test_activity_coefficient_calculation():
    """Test activity coefficient calculations"""
    # Test Davies equation
    gamma = davies_activity_coefficient(0.1, 1, 25.0)
    assert 0.7 < gamma < 0.9
    
    # Test Extended Debye-Hückel
    gamma = extended_debye_huckel(0.1, 1, 3.0, 25.0)
    assert 0.6 < gamma < 0.8
```

### Integration Testing
```python
def test_full_calculation_workflow():
    """Test complete calculation workflow"""
    input_data = create_test_input_data()
    engine = WorkingEngine()
    results = engine.calculate_speciation(input_data)
    
    # Verify results structure
    assert 'free_ions' in results
    assert 'complexes' in results
    assert 'precipitation' in results
    assert 'conductivity' in results
```

### Performance Testing
```python
def test_calculation_performance():
    """Test calculation performance"""
    input_data = create_large_test_dataset()
    
    start_time = time.time()
    engine = OptimizedEngine()
    results = engine.calculate_speciation(input_data)
    end_time = time.time()
    
    assert (end_time - start_time) < 5.0  # Should complete within 5 seconds
```

## Deployment

### Requirements
```txt
PySide6>=6.0.0
numpy>=1.21.0
scipy>=1.7.0
matplotlib>=3.5.0
pandas>=1.3.0
```

### Installation Script
```python
def install_dependencies():
    """Install required dependencies"""
    subprocess.run([
        sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
    ])
```

### Distribution
```python
def create_executable():
    """Create standalone executable"""
    import PyInstaller
    
    PyInstaller.main([
        '--onefile',
        '--windowed',
        'src/gui/organized_gui.py'
    ])
```

### Configuration
```python
def load_configuration():
    """Load application configuration"""
    config = {
        'default_engine': 'enhanced',
        'max_iterations': 1000,
        'convergence_tolerance': 1e-6,
        'cache_size': 1000,
        'log_level': 'INFO'
    }
    return config
```

This technical documentation provides a comprehensive overview of the Enhanced Geochemical Engine's architecture, algorithms, and implementation details. It serves as a reference for developers, maintainers, and advanced users who need to understand the system's internal workings.
