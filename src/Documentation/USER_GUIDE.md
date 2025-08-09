# User Guide

## Getting Started

### Launching the Application
```bash
python run_gui.py
```

### Main Interface Overview
The GUI consists of two main sections:
1. **Input Tab**: Enter chemical parameters
2. **Results Tab**: View calculation results

## Input Tab

### General Parameters
- **pH**: Solution pH (0-14)
- **Temperature**: Temperature in Celsius (0-100°C)
- **Activity Model**: Choose thermodynamic model
  - Davies (default)
  - Bromley
  - SIT
  - B-dot
  - Pitzer
- **Engine**: Select calculation engine
  - Working Engine
  - Enhanced Engine
  - Optimized Engine

### Species Input
Enter concentrations for chemical species in multiple units:
- **mg/L**: Milligrams per liter
- **ppm CaCO3**: Parts per million as calcium carbonate
- **mol/L**: Moles per liter
- **meq/L**: Milliequivalents per liter

#### Supported Species
**Cations**: Ca++, Mg++, Na+, K+, Fe++, Fe+++, Al+++, etc.
**Anions**: HCO3-, SO4--, Cl-, NO3-, PO4---, etc.
**Trace Metals**: Cu++, Zn++, Pb++, Cd++, etc.

### Quick Actions
- **Load Fresh Water**: Pre-fill with typical freshwater composition
- **Load Sample Data**: Load from saved data file
- **Calculate**: Run speciation calculations
- **Clear All**: Reset all inputs

## Results Tab

### Free Ions Tab
Displays individual ion concentrations:
- **Species**: Chemical species name
- **Concentration**: Free ion concentration (mol/L)
- **Activity Coefficient**: Thermodynamic correction factor

### Complexes Tab
Shows complex formation results:
- **Species**: Complex or free ion name
- **Concentration**: Total concentration (mol/L)
- **Molality**: Molal concentration
- **Activity**: Thermodynamic activity
- **Type**: Cation/Anion classification
- **Percentage**: Fraction of total element

**Visual Indicators**:
- **Light Blue Background**: Free ions
- **"(Free)" Suffix**: Free ion designation

### Precipitation Tab
Displays mineral saturation analysis:
- **Mineral**: Mineral name
- **Amount**: Estimated precipitation (mol/L)
- **Saturation Index**: Log(IAP/Ksp)
- **IAP**: Ion Activity Product
- **Ksp**: Solubility Product
- **IAP/Ksp**: Saturation ratio
- **Type**: Mineral classification
- **Status**: Saturation status

**Status Colors**:
- **Red**: Saturated (SI > 0.1)
- **Yellow**: Near saturation (-0.1 < SI < 0.1)
- **Green**: Undersaturated (SI < -0.1)

### Activity Coefficients Tab
Shows thermodynamic corrections:
- **Species**: Chemical species
- **Activity Coefficient**: γ value
- **Charge**: Ionic charge
- **Model**: Applied thermodynamic model

## Advanced Features

### Engine Selection
**Working Engine**:
- Best for: Research and detailed analysis
- Features: Mass-conserving iterative solver
- Use when: High accuracy is required

**Enhanced Engine**:
- Best for: Advanced speciation studies
- Features: Metal hydroxide speciation
- Use when: Complex metal speciation needed

**Optimized Engine**:
- Best for: Large-scale calculations
- Features: Performance monitoring and caching
- Use when: Speed is priority

### Activity Model Selection
**Davies** (Default):
- Good for: Most natural waters
- Ionic strength: < 0.5 mol/L
- Accuracy: High for dilute solutions

**Bromley**:
- Good for: High ionic strength
- Ionic strength: 0.5-6 mol/L
- Accuracy: Better for concentrated solutions

**Pitzer**:
- Good for: Very high ionic strength
- Ionic strength: > 6 mol/L
- Accuracy: Best for brines and concentrated solutions

## Data Management

### Exporting Results
1. **Copy to Clipboard**: Right-click table → Copy
2. **Save to File**: Use export functionality
3. **Screenshot**: Use system screenshot tools

### Loading Data
1. **Sample Data**: Use "Load Sample Data" button
2. **Manual Entry**: Type concentrations directly
3. **Fresh Water**: Use "Load Fresh Water" preset

## Troubleshooting

### Common Issues

**No Results Displayed**:
- Check pH range (0-14)
- Verify species concentrations > 0
- Ensure temperature is reasonable (0-100°C)

**Calculation Errors**:
- Reduce concentration values
- Check for invalid species names
- Verify database files are present

**Slow Performance**:
- Use Optimized Engine for large datasets
- Reduce number of species
- Close other applications

### Debug Information
Enable debug mode by setting logging level:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Tips and Best Practices

### Input Guidelines
1. **Start Simple**: Begin with major ions (Ca++, Mg++, Na+, K+, HCO3-, SO4--, Cl-)
2. **Check Units**: Ensure consistent unit usage
3. **Realistic Values**: Use typical natural water concentrations
4. **pH Range**: Most natural waters: pH 6-9

### Interpretation Guidelines
1. **Saturation Index**: 
   - SI > 0: Supersaturated (may precipitate)
   - SI = 0: At equilibrium
   - SI < 0: Undersaturated
2. **Activity Coefficients**: 
   - γ < 1: Non-ideal behavior
   - γ = 1: Ideal solution
3. **Complex Formation**: 
   - High complexation: Less free ions available
   - Low complexation: More free ions available

### Performance Optimization
1. **Engine Selection**: Match engine to task
2. **Species Selection**: Include only relevant species
3. **Batch Processing**: Use Optimized Engine for multiple calculations
4. **Memory Management**: Close unused applications

## Examples

### Freshwater Analysis
**Input**:
- pH: 7.5
- Temperature: 25°C
- Ca++: 50 mg/L
- Mg++: 15 mg/L
- Na+: 20 mg/L
- HCO3-: 150 mg/L
- SO4--: 30 mg/L
- Cl-: 25 mg/L

**Expected Results**:
- Calcite saturation: Near equilibrium
- Dolomite: Undersaturated
- Gypsum: Undersaturated
- Major complexes: CaHCO3+, CaSO4(aq)

### Seawater Analysis
**Input**:
- pH: 8.1
- Temperature: 15°C
- Na+: 10,500 mg/L
- Cl-: 19,000 mg/L
- SO4--: 2,700 mg/L
- Mg++: 1,300 mg/L
- Ca++: 400 mg/L
- K+: 380 mg/L

**Expected Results**:
- Calcite: Supersaturated
- Aragonite: Supersaturated
- Gypsum: Undersaturated
- High ionic strength effects 

## Getting Started

### Launching the Application
```bash
python run_gui.py
```

### Main Interface Overview
The GUI consists of two main sections:
1. **Input Tab**: Enter chemical parameters
2. **Results Tab**: View calculation results

## Input Tab

### General Parameters
- **pH**: Solution pH (0-14)
- **Temperature**: Temperature in Celsius (0-100°C)
- **Activity Model**: Choose thermodynamic model
  - Davies (default)
  - Bromley
  - SIT
  - B-dot
  - Pitzer
- **Engine**: Select calculation engine
  - Working Engine
  - Enhanced Engine
  - Optimized Engine

### Species Input
Enter concentrations for chemical species in multiple units:
- **mg/L**: Milligrams per liter
- **ppm CaCO3**: Parts per million as calcium carbonate
- **mol/L**: Moles per liter
- **meq/L**: Milliequivalents per liter

#### Supported Species
**Cations**: Ca++, Mg++, Na+, K+, Fe++, Fe+++, Al+++, etc.
**Anions**: HCO3-, SO4--, Cl-, NO3-, PO4---, etc.
**Trace Metals**: Cu++, Zn++, Pb++, Cd++, etc.

### Quick Actions
- **Load Fresh Water**: Pre-fill with typical freshwater composition
- **Load Sample Data**: Load from saved data file
- **Calculate**: Run speciation calculations
- **Clear All**: Reset all inputs

## Results Tab

### Free Ions Tab
Displays individual ion concentrations:
- **Species**: Chemical species name
- **Concentration**: Free ion concentration (mol/L)
- **Activity Coefficient**: Thermodynamic correction factor

### Complexes Tab
Shows complex formation results:
- **Species**: Complex or free ion name
- **Concentration**: Total concentration (mol/L)
- **Molality**: Molal concentration
- **Activity**: Thermodynamic activity
- **Type**: Cation/Anion classification
- **Percentage**: Fraction of total element

**Visual Indicators**:
- **Light Blue Background**: Free ions
- **"(Free)" Suffix**: Free ion designation

### Precipitation Tab
Displays mineral saturation analysis:
- **Mineral**: Mineral name
- **Amount**: Estimated precipitation (mol/L)
- **Saturation Index**: Log(IAP/Ksp)
- **IAP**: Ion Activity Product
- **Ksp**: Solubility Product
- **IAP/Ksp**: Saturation ratio
- **Type**: Mineral classification
- **Status**: Saturation status

**Status Colors**:
- **Red**: Saturated (SI > 0.1)
- **Yellow**: Near saturation (-0.1 < SI < 0.1)
- **Green**: Undersaturated (SI < -0.1)

### Activity Coefficients Tab
Shows thermodynamic corrections:
- **Species**: Chemical species
- **Activity Coefficient**: γ value
- **Charge**: Ionic charge
- **Model**: Applied thermodynamic model

## Advanced Features

### Engine Selection
**Working Engine**:
- Best for: Research and detailed analysis
- Features: Mass-conserving iterative solver
- Use when: High accuracy is required

**Enhanced Engine**:
- Best for: Advanced speciation studies
- Features: Metal hydroxide speciation
- Use when: Complex metal speciation needed

**Optimized Engine**:
- Best for: Large-scale calculations
- Features: Performance monitoring and caching
- Use when: Speed is priority

### Activity Model Selection
**Davies** (Default):
- Good for: Most natural waters
- Ionic strength: < 0.5 mol/L
- Accuracy: High for dilute solutions

**Bromley**:
- Good for: High ionic strength
- Ionic strength: 0.5-6 mol/L
- Accuracy: Better for concentrated solutions

**Pitzer**:
- Good for: Very high ionic strength
- Ionic strength: > 6 mol/L
- Accuracy: Best for brines and concentrated solutions

## Data Management

### Exporting Results
1. **Copy to Clipboard**: Right-click table → Copy
2. **Save to File**: Use export functionality
3. **Screenshot**: Use system screenshot tools

### Loading Data
1. **Sample Data**: Use "Load Sample Data" button
2. **Manual Entry**: Type concentrations directly
3. **Fresh Water**: Use "Load Fresh Water" preset

## Troubleshooting

### Common Issues

**No Results Displayed**:
- Check pH range (0-14)
- Verify species concentrations > 0
- Ensure temperature is reasonable (0-100°C)

**Calculation Errors**:
- Reduce concentration values
- Check for invalid species names
- Verify database files are present

**Slow Performance**:
- Use Optimized Engine for large datasets
- Reduce number of species
- Close other applications

### Debug Information
Enable debug mode by setting logging level:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Tips and Best Practices

### Input Guidelines
1. **Start Simple**: Begin with major ions (Ca++, Mg++, Na+, K+, HCO3-, SO4--, Cl-)
2. **Check Units**: Ensure consistent unit usage
3. **Realistic Values**: Use typical natural water concentrations
4. **pH Range**: Most natural waters: pH 6-9

### Interpretation Guidelines
1. **Saturation Index**: 
   - SI > 0: Supersaturated (may precipitate)
   - SI = 0: At equilibrium
   - SI < 0: Undersaturated
2. **Activity Coefficients**: 
   - γ < 1: Non-ideal behavior
   - γ = 1: Ideal solution
3. **Complex Formation**: 
   - High complexation: Less free ions available
   - Low complexation: More free ions available

### Performance Optimization
1. **Engine Selection**: Match engine to task
2. **Species Selection**: Include only relevant species
3. **Batch Processing**: Use Optimized Engine for multiple calculations
4. **Memory Management**: Close unused applications

## Examples

### Freshwater Analysis
**Input**:
- pH: 7.5
- Temperature: 25°C
- Ca++: 50 mg/L
- Mg++: 15 mg/L
- Na+: 20 mg/L
- HCO3-: 150 mg/L
- SO4--: 30 mg/L
- Cl-: 25 mg/L

**Expected Results**:
- Calcite saturation: Near equilibrium
- Dolomite: Undersaturated
- Gypsum: Undersaturated
- Major complexes: CaHCO3+, CaSO4(aq)

### Seawater Analysis
**Input**:
- pH: 8.1
- Temperature: 15°C
- Na+: 10,500 mg/L
- Cl-: 19,000 mg/L
- SO4--: 2,700 mg/L
- Mg++: 1,300 mg/L
- Ca++: 400 mg/L
- K+: 380 mg/L

**Expected Results**:
- Calcite: Supersaturated
- Aragonite: Supersaturated
- Gypsum: Undersaturated
- High ionic strength effects 

## Getting Started

### Launching the Application
```bash
python run_gui.py
```

### Main Interface Overview
The GUI consists of two main sections:
1. **Input Tab**: Enter chemical parameters
2. **Results Tab**: View calculation results

## Input Tab

### General Parameters
- **pH**: Solution pH (0-14)
- **Temperature**: Temperature in Celsius (0-100°C)
- **Activity Model**: Choose thermodynamic model
  - Davies (default)
  - Bromley
  - SIT
  - B-dot
  - Pitzer
- **Engine**: Select calculation engine
  - Working Engine
  - Enhanced Engine
  - Optimized Engine

### Species Input
Enter concentrations for chemical species in multiple units:
- **mg/L**: Milligrams per liter
- **ppm CaCO3**: Parts per million as calcium carbonate
- **mol/L**: Moles per liter
- **meq/L**: Milliequivalents per liter

#### Supported Species
**Cations**: Ca++, Mg++, Na+, K+, Fe++, Fe+++, Al+++, etc.
**Anions**: HCO3-, SO4--, Cl-, NO3-, PO4---, etc.
**Trace Metals**: Cu++, Zn++, Pb++, Cd++, etc.

### Quick Actions
- **Load Fresh Water**: Pre-fill with typical freshwater composition
- **Load Sample Data**: Load from saved data file
- **Calculate**: Run speciation calculations
- **Clear All**: Reset all inputs

## Results Tab

### Free Ions Tab
Displays individual ion concentrations:
- **Species**: Chemical species name
- **Concentration**: Free ion concentration (mol/L)
- **Activity Coefficient**: Thermodynamic correction factor

### Complexes Tab
Shows complex formation results:
- **Species**: Complex or free ion name
- **Concentration**: Total concentration (mol/L)
- **Molality**: Molal concentration
- **Activity**: Thermodynamic activity
- **Type**: Cation/Anion classification
- **Percentage**: Fraction of total element

**Visual Indicators**:
- **Light Blue Background**: Free ions
- **"(Free)" Suffix**: Free ion designation

### Precipitation Tab
Displays mineral saturation analysis:
- **Mineral**: Mineral name
- **Amount**: Estimated precipitation (mol/L)
- **Saturation Index**: Log(IAP/Ksp)
- **IAP**: Ion Activity Product
- **Ksp**: Solubility Product
- **IAP/Ksp**: Saturation ratio
- **Type**: Mineral classification
- **Status**: Saturation status

**Status Colors**:
- **Red**: Saturated (SI > 0.1)
- **Yellow**: Near saturation (-0.1 < SI < 0.1)
- **Green**: Undersaturated (SI < -0.1)

### Activity Coefficients Tab
Shows thermodynamic corrections:
- **Species**: Chemical species
- **Activity Coefficient**: γ value
- **Charge**: Ionic charge
- **Model**: Applied thermodynamic model

## Advanced Features

### Engine Selection
**Working Engine**:
- Best for: Research and detailed analysis
- Features: Mass-conserving iterative solver
- Use when: High accuracy is required

**Enhanced Engine**:
- Best for: Advanced speciation studies
- Features: Metal hydroxide speciation
- Use when: Complex metal speciation needed

**Optimized Engine**:
- Best for: Large-scale calculations
- Features: Performance monitoring and caching
- Use when: Speed is priority

### Activity Model Selection
**Davies** (Default):
- Good for: Most natural waters
- Ionic strength: < 0.5 mol/L
- Accuracy: High for dilute solutions

**Bromley**:
- Good for: High ionic strength
- Ionic strength: 0.5-6 mol/L
- Accuracy: Better for concentrated solutions

**Pitzer**:
- Good for: Very high ionic strength
- Ionic strength: > 6 mol/L
- Accuracy: Best for brines and concentrated solutions

## Data Management

### Exporting Results
1. **Copy to Clipboard**: Right-click table → Copy
2. **Save to File**: Use export functionality
3. **Screenshot**: Use system screenshot tools

### Loading Data
1. **Sample Data**: Use "Load Sample Data" button
2. **Manual Entry**: Type concentrations directly
3. **Fresh Water**: Use "Load Fresh Water" preset

## Troubleshooting

### Common Issues

**No Results Displayed**:
- Check pH range (0-14)
- Verify species concentrations > 0
- Ensure temperature is reasonable (0-100°C)

**Calculation Errors**:
- Reduce concentration values
- Check for invalid species names
- Verify database files are present

**Slow Performance**:
- Use Optimized Engine for large datasets
- Reduce number of species
- Close other applications

### Debug Information
Enable debug mode by setting logging level:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Tips and Best Practices

### Input Guidelines
1. **Start Simple**: Begin with major ions (Ca++, Mg++, Na+, K+, HCO3-, SO4--, Cl-)
2. **Check Units**: Ensure consistent unit usage
3. **Realistic Values**: Use typical natural water concentrations
4. **pH Range**: Most natural waters: pH 6-9

### Interpretation Guidelines
1. **Saturation Index**: 
   - SI > 0: Supersaturated (may precipitate)
   - SI = 0: At equilibrium
   - SI < 0: Undersaturated
2. **Activity Coefficients**: 
   - γ < 1: Non-ideal behavior
   - γ = 1: Ideal solution
3. **Complex Formation**: 
   - High complexation: Less free ions available
   - Low complexation: More free ions available

### Performance Optimization
1. **Engine Selection**: Match engine to task
2. **Species Selection**: Include only relevant species
3. **Batch Processing**: Use Optimized Engine for multiple calculations
4. **Memory Management**: Close unused applications

## Examples

### Freshwater Analysis
**Input**:
- pH: 7.5
- Temperature: 25°C
- Ca++: 50 mg/L
- Mg++: 15 mg/L
- Na+: 20 mg/L
- HCO3-: 150 mg/L
- SO4--: 30 mg/L
- Cl-: 25 mg/L

**Expected Results**:
- Calcite saturation: Near equilibrium
- Dolomite: Undersaturated
- Gypsum: Undersaturated
- Major complexes: CaHCO3+, CaSO4(aq)

### Seawater Analysis
**Input**:
- pH: 8.1
- Temperature: 15°C
- Na+: 10,500 mg/L
- Cl-: 19,000 mg/L
- SO4--: 2,700 mg/L
- Mg++: 1,300 mg/L
- Ca++: 400 mg/L
- K+: 380 mg/L

**Expected Results**:
- Calcite: Supersaturated
- Aragonite: Supersaturated
- Gypsum: Undersaturated
- High ionic strength effects 
 