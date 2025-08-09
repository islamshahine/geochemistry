# Architecture Documentation

## System Overview

The Enhanced Geochemical Engine follows a modular architecture with three specialized engines sharing a common base class.

## Core Architecture

### Base Engine (`base_engine.py`)
**Purpose**: Provides shared utilities and abstract interface for all engines.

**Key Components**:
- **Database Management**: JSON-based chemical databases
- **Activity Coefficients**: Multiple thermodynamic models
- **Unit Conversions**: Molarity/molality conversions
- **Utility Methods**: Common calculations and helpers

**Shared Methods**:
```python
def calculate_ionic_strength(self, species: Dict[str, float]) -> float
def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]
```

### Engine Implementations

#### Working Engine (`engine_working_unified.py`)
**Architecture**: Mass-conserving iterative solver
- **Solver Type**: Iterative with convergence checking
- **Mass Conservation**: Ensures total mass balance
- **Complex Formation**: Comprehensive complexation calculations
- **Precipitation**: Detailed mineral saturation analysis

#### Enhanced Engine (`enhanced_engine_unified.py`)
**Architecture**: Advanced speciation with research features
- **Metal Hydroxide Speciation**: Specialized metal speciation
- **Advanced Precipitation**: Enhanced mineral modeling
- **Performance Tracking**: Execution time and memory monitoring

#### Optimized Engine (`engine_optimized_unified.py`)
**Architecture**: High-performance with caching
- **Performance Monitoring**: Decorator-based timing
- **Caching System**: Result caching for repeated calculations
- **Memory Optimization**: Efficient data structures

## Data Flow

### Input Processing
1. **Species Input**: User provides total concentrations
2. **Unit Conversion**: Molarity to molality conversion
3. **pH Dependence**: H+ and OH- concentration calculation
4. **Weak Acid Speciation**: Alpha method for acid distribution

### Core Calculations
1. **Ionic Strength**: Charge-weighted concentration sum
2. **Activity Coefficients**: Thermodynamic model application
3. **Complex Formation**: Equilibrium constant calculations
4. **Precipitation**: Saturation index calculations

### Output Generation
1. **Free Ions**: Individual species concentrations
2. **Complexes**: Complex formation results
3. **Precipitation**: Mineral saturation status
4. **Activity Coefficients**: Thermodynamic corrections

## Database Structure

### Complexes Database (`complexes.json`)
```json
{
  "product": "CaCO3(aq)",
  "reactants": {"Ca++": 1, "CO3--": 1},
  "logK": 3.2,
  "delta_h": 5.2
}
```

### Solids Database (`solids.json`)
```json
{
  "product": "Calcite",
  "reactants": {"Ca++": 1, "CO3--": 1},
  "logK_25C": -8.48,
  "delta_h_kjmol": 12.0
}
```

### pKa Database (`pKas.json`)
```json
{
  "H2CO3": {
    "pKa1": 6.35,
    "pKa2": 10.33,
    "delta_h1": 7.0,
    "delta_h2": 3.0
  }
}
```

## GUI Architecture

### Main Application (`organized_gui.py`)
- **Multi-threading**: Calculation thread for responsiveness
- **Engine Selection**: Dynamic engine switching
- **Result Display**: Real-time result updates

### Tab System
- **Input Tab**: Species concentration input
- **Results Tab**: Multi-tab result display
  - Free Ions Tab
  - Complexes Tab
  - Precipitation Tab
  - Activity Coefficients Tab

## Performance Considerations

### Memory Management
- **Efficient Data Structures**: Dictionary-based species storage
- **Lazy Loading**: Database loading on demand
- **Caching**: Result caching in Optimized Engine

### Calculation Optimization
- **Vectorization**: NumPy for array operations
- **Convergence**: Iterative solver with tolerance
- **Parallel Processing**: Multi-threading for GUI

## Extensibility

### Adding New Engines
1. Inherit from `BaseEngine`
2. Implement abstract methods
3. Add engine-specific features
4. Update GUI engine selection

### Adding New Features
1. Extend base class with new methods
2. Update database schemas
3. Add GUI components
4. Update documentation

## Error Handling

### Validation
- **Input Validation**: Concentration and pH range checking
- **Database Validation**: JSON schema validation
- **Convergence Checking**: Iterative solver monitoring

### Error Recovery
- **Graceful Degradation**: Fallback calculations
- **User Feedback**: Clear error messages
- **Debug Information**: Detailed logging

## Testing Strategy

### Unit Testing
- **Method Testing**: Individual method validation
- **Engine Testing**: Engine-specific functionality
- **Database Testing**: JSON schema validation

### Integration Testing
- **GUI Testing**: User interface validation
- **End-to-End Testing**: Complete workflow testing
- **Performance Testing**: Speed and memory validation 

## System Overview

The Enhanced Geochemical Engine follows a modular architecture with three specialized engines sharing a common base class.

## Core Architecture

### Base Engine (`base_engine.py`)
**Purpose**: Provides shared utilities and abstract interface for all engines.

**Key Components**:
- **Database Management**: JSON-based chemical databases
- **Activity Coefficients**: Multiple thermodynamic models
- **Unit Conversions**: Molarity/molality conversions
- **Utility Methods**: Common calculations and helpers

**Shared Methods**:
```python
def calculate_ionic_strength(self, species: Dict[str, float]) -> float
def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]
```

### Engine Implementations

#### Working Engine (`engine_working_unified.py`)
**Architecture**: Mass-conserving iterative solver
- **Solver Type**: Iterative with convergence checking
- **Mass Conservation**: Ensures total mass balance
- **Complex Formation**: Comprehensive complexation calculations
- **Precipitation**: Detailed mineral saturation analysis

#### Enhanced Engine (`enhanced_engine_unified.py`)
**Architecture**: Advanced speciation with research features
- **Metal Hydroxide Speciation**: Specialized metal speciation
- **Advanced Precipitation**: Enhanced mineral modeling
- **Performance Tracking**: Execution time and memory monitoring

#### Optimized Engine (`engine_optimized_unified.py`)
**Architecture**: High-performance with caching
- **Performance Monitoring**: Decorator-based timing
- **Caching System**: Result caching for repeated calculations
- **Memory Optimization**: Efficient data structures

## Data Flow

### Input Processing
1. **Species Input**: User provides total concentrations
2. **Unit Conversion**: Molarity to molality conversion
3. **pH Dependence**: H+ and OH- concentration calculation
4. **Weak Acid Speciation**: Alpha method for acid distribution

### Core Calculations
1. **Ionic Strength**: Charge-weighted concentration sum
2. **Activity Coefficients**: Thermodynamic model application
3. **Complex Formation**: Equilibrium constant calculations
4. **Precipitation**: Saturation index calculations

### Output Generation
1. **Free Ions**: Individual species concentrations
2. **Complexes**: Complex formation results
3. **Precipitation**: Mineral saturation status
4. **Activity Coefficients**: Thermodynamic corrections

## Database Structure

### Complexes Database (`complexes.json`)
```json
{
  "product": "CaCO3(aq)",
  "reactants": {"Ca++": 1, "CO3--": 1},
  "logK": 3.2,
  "delta_h": 5.2
}
```

### Solids Database (`solids.json`)
```json
{
  "product": "Calcite",
  "reactants": {"Ca++": 1, "CO3--": 1},
  "logK_25C": -8.48,
  "delta_h_kjmol": 12.0
}
```

### pKa Database (`pKas.json`)
```json
{
  "H2CO3": {
    "pKa1": 6.35,
    "pKa2": 10.33,
    "delta_h1": 7.0,
    "delta_h2": 3.0
  }
}
```

## GUI Architecture

### Main Application (`organized_gui.py`)
- **Multi-threading**: Calculation thread for responsiveness
- **Engine Selection**: Dynamic engine switching
- **Result Display**: Real-time result updates

### Tab System
- **Input Tab**: Species concentration input
- **Results Tab**: Multi-tab result display
  - Free Ions Tab
  - Complexes Tab
  - Precipitation Tab
  - Activity Coefficients Tab

## Performance Considerations

### Memory Management
- **Efficient Data Structures**: Dictionary-based species storage
- **Lazy Loading**: Database loading on demand
- **Caching**: Result caching in Optimized Engine

### Calculation Optimization
- **Vectorization**: NumPy for array operations
- **Convergence**: Iterative solver with tolerance
- **Parallel Processing**: Multi-threading for GUI

## Extensibility

### Adding New Engines
1. Inherit from `BaseEngine`
2. Implement abstract methods
3. Add engine-specific features
4. Update GUI engine selection

### Adding New Features
1. Extend base class with new methods
2. Update database schemas
3. Add GUI components
4. Update documentation

## Error Handling

### Validation
- **Input Validation**: Concentration and pH range checking
- **Database Validation**: JSON schema validation
- **Convergence Checking**: Iterative solver monitoring

### Error Recovery
- **Graceful Degradation**: Fallback calculations
- **User Feedback**: Clear error messages
- **Debug Information**: Detailed logging

## Testing Strategy

### Unit Testing
- **Method Testing**: Individual method validation
- **Engine Testing**: Engine-specific functionality
- **Database Testing**: JSON schema validation

### Integration Testing
- **GUI Testing**: User interface validation
- **End-to-End Testing**: Complete workflow testing
- **Performance Testing**: Speed and memory validation 

## System Overview

The Enhanced Geochemical Engine follows a modular architecture with three specialized engines sharing a common base class.

## Core Architecture

### Base Engine (`base_engine.py`)
**Purpose**: Provides shared utilities and abstract interface for all engines.

**Key Components**:
- **Database Management**: JSON-based chemical databases
- **Activity Coefficients**: Multiple thermodynamic models
- **Unit Conversions**: Molarity/molality conversions
- **Utility Methods**: Common calculations and helpers

**Shared Methods**:
```python
def calculate_ionic_strength(self, species: Dict[str, float]) -> float
def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]
```

### Engine Implementations

#### Working Engine (`engine_working_unified.py`)
**Architecture**: Mass-conserving iterative solver
- **Solver Type**: Iterative with convergence checking
- **Mass Conservation**: Ensures total mass balance
- **Complex Formation**: Comprehensive complexation calculations
- **Precipitation**: Detailed mineral saturation analysis

#### Enhanced Engine (`enhanced_engine_unified.py`)
**Architecture**: Advanced speciation with research features
- **Metal Hydroxide Speciation**: Specialized metal speciation
- **Advanced Precipitation**: Enhanced mineral modeling
- **Performance Tracking**: Execution time and memory monitoring

#### Optimized Engine (`engine_optimized_unified.py`)
**Architecture**: High-performance with caching
- **Performance Monitoring**: Decorator-based timing
- **Caching System**: Result caching for repeated calculations
- **Memory Optimization**: Efficient data structures

## Data Flow

### Input Processing
1. **Species Input**: User provides total concentrations
2. **Unit Conversion**: Molarity to molality conversion
3. **pH Dependence**: H+ and OH- concentration calculation
4. **Weak Acid Speciation**: Alpha method for acid distribution

### Core Calculations
1. **Ionic Strength**: Charge-weighted concentration sum
2. **Activity Coefficients**: Thermodynamic model application
3. **Complex Formation**: Equilibrium constant calculations
4. **Precipitation**: Saturation index calculations

### Output Generation
1. **Free Ions**: Individual species concentrations
2. **Complexes**: Complex formation results
3. **Precipitation**: Mineral saturation status
4. **Activity Coefficients**: Thermodynamic corrections

## Database Structure

### Complexes Database (`complexes.json`)
```json
{
  "product": "CaCO3(aq)",
  "reactants": {"Ca++": 1, "CO3--": 1},
  "logK": 3.2,
  "delta_h": 5.2
}
```

### Solids Database (`solids.json`)
```json
{
  "product": "Calcite",
  "reactants": {"Ca++": 1, "CO3--": 1},
  "logK_25C": -8.48,
  "delta_h_kjmol": 12.0
}
```

### pKa Database (`pKas.json`)
```json
{
  "H2CO3": {
    "pKa1": 6.35,
    "pKa2": 10.33,
    "delta_h1": 7.0,
    "delta_h2": 3.0
  }
}
```

## GUI Architecture

### Main Application (`organized_gui.py`)
- **Multi-threading**: Calculation thread for responsiveness
- **Engine Selection**: Dynamic engine switching
- **Result Display**: Real-time result updates

### Tab System
- **Input Tab**: Species concentration input
- **Results Tab**: Multi-tab result display
  - Free Ions Tab
  - Complexes Tab
  - Precipitation Tab
  - Activity Coefficients Tab

## Performance Considerations

### Memory Management
- **Efficient Data Structures**: Dictionary-based species storage
- **Lazy Loading**: Database loading on demand
- **Caching**: Result caching in Optimized Engine

### Calculation Optimization
- **Vectorization**: NumPy for array operations
- **Convergence**: Iterative solver with tolerance
- **Parallel Processing**: Multi-threading for GUI

## Extensibility

### Adding New Engines
1. Inherit from `BaseEngine`
2. Implement abstract methods
3. Add engine-specific features
4. Update GUI engine selection

### Adding New Features
1. Extend base class with new methods
2. Update database schemas
3. Add GUI components
4. Update documentation

## Error Handling

### Validation
- **Input Validation**: Concentration and pH range checking
- **Database Validation**: JSON schema validation
- **Convergence Checking**: Iterative solver monitoring

### Error Recovery
- **Graceful Degradation**: Fallback calculations
- **User Feedback**: Clear error messages
- **Debug Information**: Detailed logging

## Testing Strategy

### Unit Testing
- **Method Testing**: Individual method validation
- **Engine Testing**: Engine-specific functionality
- **Database Testing**: JSON schema validation

### Integration Testing
- **GUI Testing**: User interface validation
- **End-to-End Testing**: Complete workflow testing
- **Performance Testing**: Speed and memory validation 
 