#!/usr/bin/env python3
"""
Basic Usage Example for Enhanced Geochemical Engine

This example demonstrates how to use the Enhanced Geochemical Engine
programmatically without the GUI.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from engine_working_unified import WorkingEngine
from engine_optimized_unified import OptimizedEngine
from enhanced_engine_unified import EnhancedEngine

def main():
    """Demonstrate basic usage of the geochemical engines."""
    
    print("Enhanced Geochemical Engine - Basic Usage Example")
    print("=" * 50)
    
    # Sample input data (typical groundwater composition)
    input_data = {
        'concentrations': {
            'Na': 0.01,    # 10 mg/L as Na
            'Ca': 0.005,   # 20 mg/L as Ca
            'Mg': 0.002,   # 5 mg/L as Mg
            'K': 0.001,    # 1 mg/L as K
            'Cl': 0.015,   # 15 mg/L as Cl
            'SO4': 0.008,  # 8 mg/L as SO4
            'HCO3': 0.012, # 12 mg/L as HCO3
            'NO3': 0.001,  # 1 mg/L as NO3
        },
        'temperature': 25.0,  # Celsius
        'ph': 7.5,           # pH value
        'ionic_strength_model': 'davies'
    }
    
    print(f"Input Data:")
    print(f"  Temperature: {input_data['temperature']}°C")
    print(f"  pH: {input_data['ph']}")
    print(f"  Ionic Strength Model: {input_data['ionic_strength_model']}")
    print(f"  Concentrations:")
    for ion, conc in input_data['concentrations'].items():
        print(f"    {ion}: {conc} mol/L")
    print()
    
    # Test different engines
    engines = {
        'Working Engine': WorkingEngine(),
        'Enhanced Engine': EnhancedEngine(),
        'Optimized Engine': OptimizedEngine()
    }
    
    for engine_name, engine in engines.items():
        print(f"Running {engine_name}...")
        try:
            results = engine.calculate_speciation(input_data)
            
            print(f"  Results from {engine_name}:")
            print(f"    Ionic Strength: {results.get('ionic_strength', 'N/A'):.4f}")
            print(f"    Total Species: {len(results.get('free_ions', {}))}")
            
            # Show some free ions
            free_ions = results.get('free_ions', {})
            print(f"    Free Ions (top 5):")
            sorted_ions = sorted(free_ions.items(), key=lambda x: x[1], reverse=True)[:5]
            for ion, conc in sorted_ions:
                print(f"      {ion}: {conc:.2e} mol/L")
            
            # Show precipitation results
            precipitation = results.get('precipitation', {})
            saturated_count = sum(1 for mineral in precipitation.values() 
                               if mineral.get('status') == 'saturated')
            print(f"    Saturated Minerals: {saturated_count}")
            
            # Show conductivity
            conductivity = results.get('conductivity', {})
            if conductivity:
                print(f"    Conductivity (PHREEQC model): {conductivity.get('phreeqc', 'N/A'):.2f} mS/cm")
            
            print()
            
        except Exception as e:
            print(f"  Error with {engine_name}: {str(e)}")
            print()

def demonstrate_activity_coefficients():
    """Demonstrate activity coefficient calculations."""
    
    print("Activity Coefficient Example")
    print("=" * 30)
    
    engine = WorkingEngine()
    
    # Test different ionic strengths
    ionic_strengths = [0.001, 0.01, 0.1, 0.5, 1.0]
    temperature = 25.0
    
    print(f"Temperature: {temperature}°C")
    print(f"{'Ionic Strength':<15} {'Na+':<10} {'Ca++':<10} {'Cl-':<10}")
    print("-" * 50)
    
    for ionic_strength in ionic_strengths:
        activity_coeffs = engine.calculate_activity_coefficients(ionic_strength, temperature)
        
        na_coeff = activity_coeffs.get('Na+', 'N/A')
        ca_coeff = activity_coeffs.get('Ca++', 'N/A')
        cl_coeff = activity_coeffs.get('Cl-', 'N/A')
        
        print(f"{ionic_strength:<15.3f} {na_coeff:<10.3f} {ca_coeff:<10.3f} {cl_coeff:<10.3f}")
    
    print()

def demonstrate_precipitation():
    """Demonstrate precipitation calculations."""
    
    print("Precipitation Example")
    print("=" * 25)
    
    engine = WorkingEngine()
    
    # Create input with high calcium and sulfate for gypsum precipitation
    input_data = {
        'concentrations': {
            'Ca': 0.01,    # High calcium
            'SO4': 0.01,   # High sulfate
            'Na': 0.02,    # Background ions
            'Cl': 0.02,
        },
        'temperature': 25.0,
        'ph': 7.0,
        'ionic_strength_model': 'davies'
    }
    
    results = engine.calculate_speciation(input_data)
    precipitation = results.get('precipitation', {})
    
    print("Mineral Saturation Analysis:")
    print(f"{'Mineral':<20} {'IAP':<12} {'Ksp':<12} {'SI':<8} {'Status':<15}")
    print("-" * 70)
    
    for mineral_name, mineral_data in precipitation.items():
        if mineral_name in ['Gypsum', 'Calcite', 'Dolomite', 'Anhydrite']:
            iap = mineral_data.get('iap', 'N/A')
            ksp = mineral_data.get('ksp', 'N/A')
            si = mineral_data.get('si', 'N/A')
            status = mineral_data.get('status', 'N/A')
            
            print(f"{mineral_name:<20} {iap:<12.2e} {ksp:<12.2e} {si:<8.2f} {status:<15}")
    
    print()

if __name__ == "__main__":
    main()
    demonstrate_activity_coefficients()
    demonstrate_precipitation()
    
    print("Example completed successfully!")
    print("\nTo run the GUI version, use:")
    print("  cd src")
    print("  python gui/organized_gui.py")
