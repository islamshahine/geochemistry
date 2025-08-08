# Enhanced Geochemical Engine - API Reference

## Table of Contents
1. [Core Engines](#core-engines)
2. [GUI Components](#gui-components)
3. [Database System](#database-system)
4. [Core Utilities](#core-utilities)
5. [Chemical Models](#chemical-models)
6. [Data Structures](#data-structures)

## Core Engines

### WorkingEngine

**File**: `src/engine_working_unified.py`

#### Class Definition
```python
class WorkingEngine:
    """High-accuracy geochemical calculation engine"""
```

#### Methods

##### `__init__(self)`
Initialize the Working Engine with default parameters.

**Parameters**: None

**Returns**: None

**Example**:
```python
engine = WorkingEngine()
```

##### `calculate_speciation(self, input_data)`
Perform comprehensive speciation calculations.

**Parameters**:
- `input_data` (dict): Input data containing concentrations, temperature, pH, etc.

**Returns**:
- `dict`: Complete speciation results including free ions, complexes, precipitation, etc.

**Example**:
```python
input_data = {
    'concentrations': {'Na': 0.1, 'Cl': 0.1},
    'temperature': 25.0,
    'ph': 7.0,
    'ionic_strength_model': 'davies'
}
results = engine.calculate_speciation(input_data)
```

##### `calculate_activity_coefficients(self, ionic_strength, temperature)`
Calculate activity coefficients using selected model.

**Parameters**:
- `ionic_strength` (float): Solution ionic strength
- `temperature` (float): Solution temperature in Celsius

**Returns**:
- `dict`: Activity coefficients for all species

##### `calculate_precipitation(self, free_ions, activity_coeffs)`
Calculate mineral saturation and precipitation.

**Parameters**:
- `free_ions` (dict): Free ion concentrations
- `activity_coeffs` (dict): Activity coefficients

**Returns**:
- `dict`: Precipitation results with IAP, SI, and status

##### `calculate_pKw(self, temperature)`
Calculate temperature-dependent water dissociation constant.

**Parameters**:
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: pKw value

### EnhancedEngine

**File**: `src/enhanced_engine_unified.py`

#### Class Definition
```python
class EnhancedEngine:
    """Enhanced geochemical engine with hybrid solver"""
```

#### Methods

##### `__init__(self)`
Initialize the Enhanced Engine with hybrid solver.

**Parameters**: None

**Returns**: None

##### `calculate_speciation(self, input_data)`
Perform speciation calculations with hybrid solver and fallback.

**Parameters**:
- `input_data` (dict): Input data

**Returns**:
- `dict`: Speciation results

##### `phreeqc_matched_speciation_solver(self, input_data)`
Fast speciation solver matching PHREEQC results.

**Parameters**:
- `input_data` (dict): Input data

**Returns**:
- `dict`: Speciation results

##### `improved_speciation_solver(self, input_data)`
High-accuracy speciation solver with improved convergence.

**Parameters**:
- `input_data` (dict): Input data

**Returns**:
- `dict`: Speciation results

### OptimizedEngine

**File**: `src/engine_optimized_unified.py`

#### Class Definition
```python
class OptimizedEngine:
    """Optimized engine for fast calculations"""
```

#### Methods

##### `__init__(self)`
Initialize the Optimized Engine with performance optimizations.

**Parameters**: None

**Returns**: None

##### `calculate_speciation(self, input_data)`
Fast speciation calculations with simplified models.

**Parameters**:
- `input_data` (dict): Input data

**Returns**:
- `dict`: Speciation results

##### `calculate_estimated_precipitation_amounts(self, precipitation_data)`
Estimate precipitation amounts for saturated minerals.

**Parameters**:
- `precipitation_data` (dict): Precipitation results

**Returns**:
- `dict`: Estimated precipitation amounts

## GUI Components

### OrganizedGeochemicalGUI

**File**: `src/gui/organized_gui.py`

#### Class Definition
```python
class OrganizedGeochemicalGUI(QMainWindow):
    """Main application window"""
```

#### Methods

##### `__init__(self)`
Initialize the main GUI window.

**Parameters**: None

**Returns**: None

##### `setup_ui(self)`
Set up the user interface with tabs and widgets.

**Parameters**: None

**Returns**: None

##### `setup_threading(self)`
Set up multi-threading for calculations.

**Parameters**: None

**Returns**: None

##### `start_calculation(self)`
Start the calculation process in a separate thread.

**Parameters**: None

**Returns**: None

##### `on_calculation_finished(self, results)`
Handle calculation completion.

**Parameters**:
- `results` (dict): Calculation results

**Returns**: None

##### `on_calculation_error(self, error_message)`
Handle calculation errors.

**Parameters**:
- `error_message` (str): Error message

**Returns**: None

### InputTab

**File**: `src/gui/tabs/input_tab.py`

#### Class Definition
```python
class InputTab(QWidget):
    """Input tab for entering chemical data"""
```

#### Methods

##### `setup_ui(self)`
Set up the input interface.

**Parameters**: None

**Returns**: None

##### `on_ph_changed(self, ph_value)`
Handle pH changes and update H+/OH- concentrations.

**Parameters**:
- `ph_value` (float): New pH value

**Returns**: None

##### `on_ion_value_changed(self, ion_name, value, unit)`
Handle ion concentration changes.

**Parameters**:
- `ion_name` (str): Ion name
- `value` (float): Concentration value
- `unit` (str): Concentration unit

**Returns**: None

##### `get_input_data(self)`
Get all input data for calculations.

**Parameters**: None

**Returns**:
- `dict`: Input data dictionary

### ComplexationTab

**File**: `src/gui/tabs/complexes_tab.py`

#### Class Definition
```python
class ComplexationTab(QWidget):
    """Complexation analysis tab"""
```

#### Methods

##### `setup_ui(self)`
Set up the complexation interface.

**Parameters**: None

**Returns**: None

##### `update_results(self, results)`
Update the complexation results display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**: None

##### `calculate_complexation_data(self, results)`
Calculate complexation data for display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**:
- `dict`: Complexation data

##### `populate_complexation_table(self, data)`
Populate the complexation results table.

**Parameters**:
- `data` (dict): Complexation data

**Returns**: None

### PrecipitationTab

**File**: `src/gui/tabs/precipitation_tab.py`

#### Class Definition
```python
class PrecipitationTab(QWidget):
    """Precipitation analysis tab"""
```

#### Methods

##### `setup_ui(self)`
Set up the precipitation interface.

**Parameters**: None

**Returns**: None

##### `update_results(self, results)`
Update the precipitation results display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**: None

##### `calculate_precipitation_data(self, results)`
Calculate precipitation data for display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**:
- `dict`: Precipitation data

##### `determine_status(self, saturation_index, amount)`
Determine mineral saturation status.

**Parameters**:
- `saturation_index` (float): Saturation index
- `amount` (float): Precipitation amount

**Returns**:
- `str`: Status string

### ConductivityTab

**File**: `src/gui/tabs/conductivity_tab.py`

#### Class Definition
```python
class ConductivityTab(QWidget):
    """Conductivity analysis tab"""
```

#### Methods

##### `setup_ui(self)`
Set up the conductivity interface.

**Parameters**: None

**Returns**: None

##### `update_results(self, results)`
Update the conductivity results display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**: None

##### `calculate_conductivity_data(self, results)`
Calculate conductivity data for display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**:
- `dict`: Conductivity data

##### `export_data(self)`
Export conductivity data to CSV.

**Parameters**: None

**Returns**: None

### SummaryTab

**File**: `src/gui/tabs/summary_tab.py`

#### Class Definition
```python
class SummaryTab(QWidget):
    """Summary tab with comprehensive results"""
```

#### Methods

##### `setup_ui(self)`
Set up the summary interface.

**Parameters**: None

**Returns**: None

##### `update_results(self, results)`
Update the summary display.

**Parameters**:
- `results` (dict): Calculation results

**Returns**: None

##### `generate_comprehensive_summary(self, results)`
Generate comprehensive summary text.

**Parameters**:
- `results` (dict): Calculation results

**Returns**:
- `str`: Formatted summary text

## Database System

### DatabaseManager

**File**: `src/databases/database_manager.py`

#### Class Definition
```python
class DatabaseManager:
    """Manages chemical databases"""
```

#### Methods

##### `__init__(self)`
Initialize the database manager.

**Parameters**: None

**Returns**: None

##### `load_databases(self)`
Load all chemical databases.

**Parameters**: None

**Returns**: None

##### `get_species_info(self, species_name)`
Get information for a specific species.

**Parameters**:
- `species_name` (str): Species name

**Returns**:
- `dict`: Species information

##### `get_complex_info(self, complex_name)`
Get information for a specific complex.

**Parameters**:
- `complex_name` (str): Complex name

**Returns**:
- `dict`: Complex information

##### `get_solid_info(self, solid_name)`
Get information for a specific mineral.

**Parameters**:
- `solid_name` (str): Mineral name

**Returns**:
- `dict`: Mineral information

##### `get_pka_info(self, acid_name)`
Get pKa information for a specific acid.

**Parameters**:
- `acid_name` (str): Acid name

**Returns**:
- `dict`: pKa information

## Core Utilities

### UnitConverter

**File**: `src/core/unit_converter.py`

#### Class Definition
```python
class UnitConverter:
    """Handles unit conversions for concentrations"""
```

#### Methods

##### `__init__(self)`
Initialize the unit converter.

**Parameters**: None

**Returns**: None

##### `convert_concentration(self, value, from_unit, to_unit, molecular_weight, valence)`
Convert concentration between different units.

**Parameters**:
- `value` (float): Concentration value
- `from_unit` (str): Source unit
- `to_unit` (str): Target unit
- `molecular_weight` (float): Molecular weight
- `valence` (int): Ion valence

**Returns**:
- `float`: Converted concentration value

**Example**:
```python
converter = UnitConverter()
mg_l = converter.convert_concentration(0.1, 'mol/L', 'mg/L', 58.44, 1)
```

##### `_to_mol_per_l(self, value, unit, molecular_weight, valence)`
Convert to mol/L from other units.

**Parameters**:
- `value` (float): Concentration value
- `unit` (str): Source unit
- `molecular_weight` (float): Molecular weight
- `valence` (int): Ion valence

**Returns**:
- `float`: Concentration in mol/L

##### `_from_mol_per_l(self, mol_per_l, unit, molecular_weight, valence)`
Convert from mol/L to other units.

**Parameters**:
- `mol_per_l` (float): Concentration in mol/L
- `unit` (str): Target unit
- `molecular_weight` (float): Molecular weight
- `valence` (int): Ion valence

**Returns**:
- `float`: Converted concentration value

### Constants

**File**: `src/core/constants.py`

#### Module Variables

##### `CATION_FIELDS`
List of cation field names.

**Type**: `list[str]`

**Example**:
```python
CATION_FIELDS = ["H+", "Na", "Ca", "Mg", "K", "Sr", "total [NH4]"]
```

##### `ANION_FIELDS`
List of anion field names.

**Type**: `list[str]`

**Example**:
```python
ANION_FIELDS = ["OH-", "Cl", "Br", "NO3", "total [HCO3]", "Total [SO4]"]
```

##### `MOLECULAR_WEIGHTS`
Dictionary of molecular weights.

**Type**: `dict[str, float]`

**Example**:
```python
MOLECULAR_WEIGHTS = {
    "Na": 22.99,
    "Ca": 40.08,
    "Cl": 35.45,
    # ... more species
}
```

##### `VALENCE`
Dictionary of ion valences.

**Type**: `dict[str, int]`

**Example**:
```python
VALENCE = {
    "Na": 1,
    "Ca": 2,
    "Cl": -1,
    # ... more species
}
```

##### `DEFAULT_VALUES`
Default concentration values.

**Type**: `dict[str, dict[str, str]]`

**Example**:
```python
DEFAULT_VALUES = {
    "cations": {"Na": "0.1", "Ca": "0.01"},
    "anions": {"Cl": "0.1", "SO4": "0.01"}
}
```

## Chemical Models

### Activity Coefficient Models

#### `davies_activity_coefficient(ionic_strength, charge, temperature)`
Calculate activity coefficient using Davies equation.

**Parameters**:
- `ionic_strength` (float): Solution ionic strength
- `charge` (int): Ion charge
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: Activity coefficient

**Example**:
```python
gamma = davies_activity_coefficient(0.1, 1, 25.0)
```

#### `extended_debye_huckel(ionic_strength, charge, ion_size, temperature)`
Calculate activity coefficient using Extended Debye-Hückel equation.

**Parameters**:
- `ionic_strength` (float): Solution ionic strength
- `charge` (int): Ion charge
- `ion_size` (float): Ion size parameter
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: Activity coefficient

#### `sit_activity_coefficient(ionic_strength, charge, sit_parameters)`
Calculate activity coefficient using SIT model.

**Parameters**:
- `ionic_strength` (float): Solution ionic strength
- `charge` (int): Ion charge
- `sit_parameters` (dict): SIT model parameters

**Returns**:
- `float`: Activity coefficient

### Conductivity Models

#### `phreeqc_conductivity(species_concentrations, temperature)`
Calculate conductivity using PHREEQC model.

**Parameters**:
- `species_concentrations` (dict): Species concentrations
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: Conductivity in mS/cm

#### `kohlrausch_conductivity(ionic_strength, temperature)`
Calculate conductivity using Kohlrausch model.

**Parameters**:
- `ionic_strength` (float): Ionic strength
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: Conductivity in mS/cm

#### `limiting_conductivity(ionic_strength, temperature)`
Calculate conductivity using limiting law.

**Parameters**:
- `ionic_strength` (float): Ionic strength
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: Conductivity in mS/cm

#### `extended_conductivity(species_concentrations, temperature)`
Calculate conductivity using extended model.

**Parameters**:
- `species_concentrations` (dict): Species concentrations
- `temperature` (float): Temperature in Celsius

**Returns**:
- `float`: Conductivity in mS/cm

## Data Structures

### Input Data Structure

```python
input_data = {
    'concentrations': {
        'Na': 0.1,      # mol/L
        'Ca': 0.01,     # mol/L
        'Cl': 0.1,      # mol/L
        'SO4': 0.01,    # mol/L
        # ... more ions
    },
    'temperature': 25.0,  # Celsius
    'ph': 7.0,           # pH value
    'ionic_strength_model': 'davies',  # Model name
    'totals': {           # Total concentrations
        'Na': 0.1,
        'Ca': 0.01,
        # ... more elements
    }
}
```

### Results Data Structure

```python
results = {
    'free_ions': {
        'Na+': 0.1,
        'Ca++': 0.01,
        'Cl-': 0.1,
        # ... more ions
    },
    'activity_coefficients': {
        'Na+': 0.8,
        'Ca++': 0.6,
        'Cl-': 0.8,
        # ... more ions
    },
    'complexes': {
        'NaCl': 0.001,
        'CaSO4': 0.0001,
        # ... more complexes
    },
    'precipitation': {
        'Gypsum': {
            'iap': 1e-5,
            'ksp': 1e-4,
            'si': -1.0,
            'status': 'undersaturated'
        },
        # ... more minerals
    },
    'conductivity': {
        'phreeqc': 1.2,
        'kohlrausch': 1.1,
        'limiting': 1.0,
        'extended': 1.3
    },
    'mass_balances': {
        'Na': {
            'total': 0.1,
            'free': 0.09,
            'complexed': 0.01,
            'precipitated': 0.0,
            'balance_error': 0.0
        },
        # ... more elements
    },
    'physical_properties': {
        'ionic_strength': 0.15,
        'viscosity': 0.89,
        'density': 1.0,
        'dielectric_constant': 78.5,
        'tds': 1000.0
    }
}
```

### Error Handling

#### Exception Classes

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

#### Error Response Structure

```python
error_response = {
    'error_type': 'ValidationError',
    'message': 'Invalid concentration value',
    'details': {
        'field': 'Na',
        'value': -0.1,
        'expected_range': '0.0 to 10.0'
    },
    'suggestions': [
        'Check concentration values',
        'Ensure all values are positive',
        'Verify unit conversions'
    ]
}
```

### Configuration

#### Engine Configuration

```python
engine_config = {
    'working': {
        'max_iterations': 1000,
        'convergence_tolerance': 1e-6,
        'activity_model': 'davies',
        'include_hydroxide_speciation': True
    },
    'enhanced': {
        'max_iterations': 500,
        'convergence_tolerance': 1e-5,
        'hybrid_solver': True,
        'fallback_engine': 'working'
    },
    'optimized': {
        'max_iterations': 100,
        'convergence_tolerance': 1e-4,
        'simplified_models': True,
        'cache_results': True
    }
}
```

#### GUI Configuration

```python
gui_config = {
    'window_size': {
        'width': 1400,
        'height': 900,
        'min_width': 800,
        'min_height': 600
    },
    'display_options': {
        'scientific_notation': True,
        'decimal_places': 3,
        'color_coding': True
    },
    'export_options': {
        'csv_format': True,
        'include_headers': True,
        'encoding': 'utf-8'
    }
}
```

This API reference provides comprehensive documentation of all classes, methods, and data structures in the Enhanced Geochemical Engine. It serves as a complete reference for developers working with the system.
