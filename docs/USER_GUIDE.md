# Enhanced Geochemical Engine - User Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Input Tab](#input-tab)
3. [Complexation Tab](#complexation-tab)
4. [Precipitation Tab](#precipitation-tab)
5. [Conductivity Tab](#conductivity-tab)
6. [Summary Tab](#summary-tab)
7. [Free Ions Tab](#free-ions-tab)
8. [Weak Acid Speciation Tab](#weak-acid-speciation-tab)
9. [Exporting Results](#exporting-results)
10. [Troubleshooting](#troubleshooting)

## Getting Started

### Launching the Application
1. Navigate to the project directory
2. Run: `python src/gui/organized_gui.py`
3. The main window will appear with multiple tabs

### Basic Workflow
1. **Input Data**: Enter ion concentrations in the Input tab
2. **Set Parameters**: Configure temperature, pH, and other parameters
3. **Run Calculation**: Click the "Calculate" button
4. **View Results**: Navigate through tabs to examine results
5. **Export Data**: Save results as CSV files if needed

## Input Tab

### Overview
The Input tab is where you enter all the chemical composition data for your aqueous solution.

### Components

#### Cation Input Section
- **H+**: Automatically calculated from pH (read-only)
- **Na+**: Sodium concentration
- **Ca++**: Calcium concentration
- **Mg++**: Magnesium concentration
- **K+**: Potassium concentration
- **Sr++**: Strontium concentration
- **NH4+**: Ammonium concentration

#### Anion Input Section
- **OH-**: Automatically calculated from pH (read-only)
- **Cl-**: Chloride concentration
- **Br-**: Bromide concentration
- **NO3-**: Nitrate concentration
- **HCO3-**: Bicarbonate concentration
- **SO4--**: Sulfate concentration
- **PO4---**: Phosphate concentration
- **F-**: Fluoride concentration
- **I-**: Iodide concentration

#### Unit Conversion
Each ion has multiple unit options:
- **mg/L**: Milligrams per liter
- **mol/L**: Moles per liter
- **mmol/L**: Millimoles per liter
- **meq/L**: Milliequivalents per liter
- **ppm CaCO3**: Parts per million as calcium carbonate

#### Parameters Section
- **Temperature**: Solution temperature in Celsius
- **pH**: Solution pH (affects H+ and OH- concentrations)
- **Ionic Strength Model**: Choose calculation method
  - Davies
  - Extended Debye-Hückel
  - SIT (Specific Ion Interaction Theory)

### Features

#### Real-time Charge Balance
- The charge balance is calculated automatically
- Displays total positive and negative charges
- Shows the charge balance error percentage
- Green background indicates good balance (< 5% error)
- Red background indicates poor balance (> 5% error)

#### pH Integration
- H+ and OH- concentrations are automatically calculated from pH
- Uses temperature-dependent pKw for accurate calculations
- Fields are read-only and display in green background

#### Input Validation
- Checks for reasonable concentration ranges
- Validates temperature and pH values
- Provides error messages for invalid inputs

### Tips
- Start with major ions (Na+, Ca++, Cl-, SO4--)
- Use mg/L for most natural waters
- Ensure charge balance is within 5% for best results
- Set temperature accurately for thermodynamic calculations

## Complexation Tab

### Overview
The Complexation tab shows detailed speciation analysis, including free ions, complexes, and hydroxide species.

### Components

#### Summary Section
- **Total Species**: Count of all chemical species
- **Free Ions**: Count of free ionic species
- **Complexes**: Count of complexed species
- **Hydroxide Species**: Count of hydroxide complexes

#### Detailed Tables
- **Free Ions Table**: Shows concentration and activity of free ions
- **Complexes Table**: Shows complex formation and concentrations
- **Hydroxide Species Table**: Shows metal hydroxide speciation

### Table Columns
- **Species**: Chemical formula
- **Concentration**: Molar concentration
- **Activity**: Activity coefficient × concentration
- **Activity Coefficient**: Thermodynamic correction factor
- **Charge**: Ionic charge

### Features

#### Color Coding
- **Free Ions**: Blue background
- **Complexes**: Green background
- **Hydroxide Species**: Yellow background

#### Sorting
- Click column headers to sort
- Default sort by concentration (highest first)

#### Filtering
- Use the filter dropdown to show specific species types
- Options: All, Free Ions, Complexes, Hydroxide Species

### Interpretation

#### Free Ions
- Shows the concentration of uncomplexed ions
- Important for understanding solution chemistry
- Used in precipitation calculations

#### Complexes
- Shows metal-ligand complexes
- Indicates complexation extent
- Affects free ion availability

#### Hydroxide Species
- Shows metal hydroxide complexes
- Important for metal speciation
- pH-dependent formation

## Precipitation Tab

### Overview
The Precipitation tab analyzes mineral saturation and precipitation potential.

### Components

#### Summary Section
- **Total Minerals**: Count of all minerals in database
- **Saturated**: Count of saturated minerals
- **Near Saturation**: Count of minerals near saturation
- **Undersaturated**: Count of undersaturated minerals
- **Precipitating**: Count of actively precipitating minerals

#### Mineral Table
Shows detailed information for each mineral:
- **Mineral Name**: Chemical formula
- **IAP**: Ion Activity Product
- **Ksp**: Solubility Product Constant
- **SI**: Saturation Index
- **Status**: Saturated/Near Saturation/Undersaturated/Precipitating
- **Amount**: Estimated precipitation amount

### Status Categories

#### Saturated (Red)
- SI > 0.1
- Mineral is oversaturated
- Precipitation is thermodynamically favorable
- May precipitate under appropriate conditions

#### Near Saturation (Yellow)
- -0.1 ≤ SI ≤ 0.1
- Mineral is close to saturation
- Sensitive to small changes in conditions
- Monitor for potential precipitation

#### Undersaturated (Green)
- SI < -0.1
- Mineral is undersaturated
- Will not precipitate
- May dissolve if present

#### Precipitating (Red)
- Currently precipitating
- Amount > 0
- Active precipitation occurring

### Features

#### Color Coding
- **Red**: Saturated/Precipitating minerals
- **Yellow**: Near saturation minerals
- **Green**: Undersaturated minerals

#### Filtering
- Filter by status: All, Saturated, Near Saturation, Undersaturated, Precipitating
- Filter by mineral type or composition

#### Sorting
- Sort by SI, IAP, Ksp, or mineral name
- Default sort by SI (highest first)

### Interpretation

#### Saturation Index (SI)
- SI = log(IAP/Ksp)
- SI > 0: Oversaturated
- SI = 0: At saturation
- SI < 0: Undersaturated

#### Ion Activity Product (IAP)
- Product of activities of ions in mineral formula
- Accounts for activity coefficients
- Used to calculate SI

#### Solubility Product (Ksp)
- Thermodynamic equilibrium constant
- Temperature dependent
- From literature or experimental data

## Conductivity Tab

### Overview
The Conductivity tab calculates and compares different conductivity models.

### Components

#### Summary Section
- **Total Dissolved Solids (TDS)**: Calculated from ion concentrations
- **Ionic Strength**: Calculated ionic strength
- **Temperature**: Solution temperature
- **Viscosity**: Calculated solution viscosity
- **Density**: Calculated solution density
- **Dielectric Constant**: Calculated dielectric constant

#### Model Comparison Table
Shows conductivity results from different models:
- **PHREEQC Model**: Based on PHREEQC database
- **Kohlrausch Model**: Classical limiting law approach
- **Limiting Model**: Simplified conductivity calculation
- **Extended Model**: Comprehensive conductivity modeling

#### Species Contributions Table
Shows individual ion contributions to conductivity:
- **Ion**: Chemical formula
- **Concentration**: Molar concentration
- **Equivalent Conductivity**: Ion-specific conductivity
- **Contribution**: Individual ion contribution to total conductivity

### Models Explained

#### PHREEQC Model
- Based on PHREEQC thermodynamic database
- Comprehensive speciation included
- Most accurate for complex solutions

#### Kohlrausch Model
- Classical limiting law approach
- Good for dilute solutions
- Simple and fast calculation

#### Limiting Model
- Simplified conductivity calculation
- Uses limiting equivalent conductivities
- Good approximation for many solutions

#### Extended Model
- Comprehensive conductivity modeling
- Includes temperature effects
- Accounts for ion interactions

### Features

#### Export Functionality
- Export all conductivity data to CSV
- Includes summary, model comparisons, and species contributions
- Structured format for further analysis

#### Temperature Effects
- All models account for temperature
- Viscosity and density corrections
- Temperature-dependent equivalent conductivities

## Summary Tab

### Overview
The Summary tab provides a comprehensive overview of all calculation results.

### Sections

#### 1. Basic Information
- **Input Parameters**: Temperature, pH, ionic strength model
- **Solution Composition**: Major ions and concentrations
- **Charge Balance**: Total charges and balance error

#### 2. Ionic Strength
- **Calculated Ionic Strength**: Total ionic strength
- **Activity Coefficient Model**: Selected model
- **Average Activity Coefficient**: Mean activity coefficient

#### 3. Mass Balance
- **Element**: Chemical element
- **Total Concentration**: Sum of all forms
- **Free Ion**: Uncomplexed concentration
- **Complexed**: Complexed concentration
- **Precipitated**: Precipitated concentration
- **Balance**: Mass balance check

#### 4. Key Results Summary
- **Total Species**: Count of all species
- **Saturated Minerals**: Count of saturated minerals
- **Conductivity**: Selected model conductivity
- **TDS**: Total dissolved solids

#### 5. Physical Properties
- **Temperature**: Solution temperature
- **Viscosity**: Calculated viscosity
- **Density**: Calculated density
- **Dielectric Constant**: Calculated dielectric constant
- **TDS**: Total dissolved solids

#### 6. Performance
- **Calculation Time**: Time taken for calculations
- **Engine Used**: Which engine was selected
- **Memory Usage**: Approximate memory usage

### Features

#### Comprehensive Display
- All results in one place
- Formatted for easy reading
- Clear section organization

#### Copy Functionality
- Copy summary text to clipboard
- Useful for reports and documentation

## Free Ions Tab

### Overview
The Free Ions tab provides detailed analysis of free ion concentrations and activities.

### Components

#### Free Ions Table
Shows detailed information for each free ion:
- **Ion**: Chemical formula
- **Concentration**: Molar concentration
- **Activity**: Activity coefficient × concentration
- **Activity Coefficient**: Thermodynamic correction factor
- **Charge**: Ionic charge
- **Percentage**: Percentage of total element

#### Summary Statistics
- **Total Free Ions**: Count of free ionic species
- **Average Activity Coefficient**: Mean activity coefficient
- **Total Charge**: Sum of all charges
- **Charge Balance**: Charge balance error

### Features

#### Detailed Analysis
- Shows all free ions in solution
- Includes activity coefficients
- Displays charge contributions

#### Sorting and Filtering
- Sort by concentration, activity, or charge
- Filter by charge type (cations/anions)

## Weak Acid Speciation Tab

### Overview
The Weak Acid Speciation tab analyzes pH-dependent speciation of weak acids and bases.

### Components

#### Speciation Plots
- **pH vs Concentration**: Shows how species concentrations change with pH
- **Interactive**: Click and drag to explore different pH values
- **Multiple Species**: Shows all species of each weak acid/base

#### Speciation Tables
- **Species**: Chemical formula
- **Concentration**: Molar concentration at current pH
- **Percentage**: Percentage of total acid/base
- **pKa**: Acid dissociation constant

### Features

#### Interactive Plots
- Real-time pH adjustment
- Visual representation of speciation
- Multiple acid/base systems

#### pH Sensitivity
- Shows how speciation changes with pH
- Identifies pH ranges for different species
- Useful for pH optimization

## Exporting Results

### CSV Export
Most tabs include export functionality:
1. Click the "Export" button
2. Choose file location and name
3. Select export options if available
4. Save the CSV file

### Export Options

#### Complexation Tab
- Free ions data
- Complexes data
- Hydroxide species data

#### Precipitation Tab
- Mineral saturation data
- IAP and SI values
- Status information

#### Conductivity Tab
- Model comparison data
- Species contributions
- Physical properties

#### Summary Tab
- Complete summary text
- All calculation results
- Formatted for reports

### Export Format
- **CSV**: Comma-separated values
- **UTF-8 Encoding**: Supports special characters
- **Headers**: Clear column headers
- **Units**: Included where applicable

## Troubleshooting

### Common Issues

#### Calculation Errors
- **Check Input Data**: Ensure all concentrations are reasonable
- **Verify Temperature**: Set temperature correctly
- **Check pH**: Ensure pH is within valid range (0-14)
- **Charge Balance**: Ensure charge balance is reasonable (< 10% error)

#### GUI Issues
- **Window Size**: Application automatically adjusts to screen size
- **Tab Navigation**: Use tab buttons to navigate between sections
- **Progress Indicators**: Wait for calculations to complete

#### Export Issues
- **File Permissions**: Ensure write permissions in target directory
- **Disk Space**: Check available disk space
- **File Format**: CSV files can be opened in Excel or other spreadsheet software

### Getting Help
- Check the console output for error messages
- Verify input data ranges
- Ensure all required dependencies are installed
- Contact support with specific error messages

### Performance Tips
- Use appropriate engine for your needs
- Limit number of species for faster calculations
- Close other applications to free memory
- Use SSD storage for better file I/O performance
