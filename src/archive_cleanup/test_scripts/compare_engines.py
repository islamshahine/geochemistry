#!/usr/bin/env python3
"""
Comparison script to test the original, working, and optimized engines
with the same input data and show the differences in results.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference_original"))

from engine_optimized import OptimizedEngine
from engine_working_final import Engine
from engine_original import Engine as OriginalEngine

def test_hydroxide_speciation_comparison():
    """Compare hydroxide speciation between original, working, and optimized engines."""
    print("=" * 80)
    print("HYDROXIDE SPECIATION COMPARISON")
    print("=" * 80)
    
    # Initialize all three engines
    original_engine = OriginalEngine()
    working_engine = Engine()
    optimized_engine = OptimizedEngine()
    
    # Test data
    test_metals = {
        'Fe++': 0.001,
        'Fe+++': 0.0005,
        'Al+++': 0.0003,
        'Cu++': 0.0002,
        'Zn++': 0.0001
    }
    
    pH = 7.0
    temperature = 25.0
    
    print(f"Test conditions: pH = {pH}, T = {temperature}°C")
    print()
    
    for metal, total_conc in test_metals.items():
        print(f"--- {metal} Hydroxide Speciation ---")
        print(f"Total {metal}: {total_conc:.6f} mol/L")
        
        try:
            # Test original engine
            original_result = original_engine.calculate_metal_hydroxide_speciation(
                metal, total_conc, pH, temperature
            )
            
            # Test working engine
            working_result = working_engine.calculate_metal_hydroxide_speciation(
                metal, total_conc, pH, temperature
            )
            
            # Test optimized engine
            optimized_result = optimized_engine.calculate_metal_hydroxide_speciation(
                metal, total_conc, pH, temperature
            )
            
            # Compare free metal concentrations
            original_free = original_result.get(metal, 0.0)
            working_free = working_result.get(metal, 0.0)
            optimized_free = optimized_result.get(metal, 0.0)
            
            original_free_pct = (original_free / total_conc) * 100 if total_conc > 0 else 0
            working_free_pct = (working_free / total_conc) * 100 if total_conc > 0 else 0
            optimized_free_pct = (optimized_free / total_conc) * 100 if total_conc > 0 else 0
            
            print(f"Original Engine  - Free {metal}: {original_free:.6f} mol/L ({original_free_pct:.2f}%)")
            print(f"Working Engine   - Free {metal}: {working_free:.6f} mol/L ({working_free_pct:.2f}%)")
            print(f"Optimized Engine - Free {metal}: {optimized_free:.6f} mol/L ({optimized_free_pct:.2f}%)")
            
            # Show complex distributions
            print("\nOriginal Engine Complexes:")
            for species, conc in original_result.items():
                if species != metal:
                    pct = (conc / total_conc) * 100 if total_conc > 0 else 0
                    print(f"  {species}: {conc:.6f} mol/L ({pct:.2f}%)")
            
            print("\nWorking Engine Complexes:")
            for species, conc in working_result.items():
                if species != metal:
                    pct = (conc / total_conc) * 100 if total_conc > 0 else 0
                    print(f"  {species}: {conc:.6f} mol/L ({pct:.2f}%)")
            
            print("\nOptimized Engine Complexes:")
            for species, conc in optimized_result.items():
                if species != metal:
                    pct = (conc / total_conc) * 100 if total_conc > 0 else 0
                    print(f"  {species}: {conc:.6f} mol/L ({pct:.2f}%)")
            
        except Exception as e:
            print(f"Error testing {metal}: {e}")
        
        print("\n" + "-" * 60 + "\n")

def test_activity_coefficients_comparison():
    """Compare activity coefficient calculations between engines."""
    print("=" * 80)
    print("ACTIVITY COEFFICIENT COMPARISON")
    print("=" * 80)
    
    # Initialize all three engines
    original_engine = OriginalEngine()
    working_engine = Engine()
    optimized_engine = OptimizedEngine()
    
    # Test ions and conditions
    test_ions = ['Na+', 'Ca++', 'Cl-', 'SO4--', 'Fe+++', 'Al+++']
    ionic_strengths = [0.01, 0.1, 0.5, 1.0, 2.0]
    models = ['davies', 'bromley', 'debye_huckel']
    
    for model in models:
        print(f"\n--- {model.upper()} Model ---")
        for I in ionic_strengths:
            print(f"\nIonic Strength = {I}")
            for ion in test_ions:
                try:
                    # Get charge
                    original_charge = original_engine._get_species_charge(ion)
                    working_charge = working_engine._get_species_charge(ion)
                    optimized_charge = optimized_engine._get_species_charge(ion)
                    
                    if all(charge is not None for charge in [original_charge, working_charge, optimized_charge]):
                        original_gamma = original_engine.get_activity_coefficient(model, original_charge, I)
                        working_gamma = working_engine.get_activity_coefficient(model, working_charge, I)
                        optimized_gamma = optimized_engine.get_activity_coefficient(model, optimized_charge, I)
                        
                        print(f"  {ion}: Original={original_gamma:.4f}, Working={working_gamma:.4f}, Optimized={optimized_gamma:.4f}")
                    else:
                        print(f"  {ion}: Charge not determined")
                        
                except Exception as e:
                    print(f"  {ion}: Error - {e}")

def test_precipitation_comparison():
    """Compare precipitation calculations between engines."""
    print("=" * 80)
    print("PRECIPITATION COMPARISON")
    print("=" * 80)
    
    # Initialize all three engines
    original_engine = OriginalEngine()
    working_engine = Engine()
    optimized_engine = OptimizedEngine()
    
    # Test data
    test_ions = {
        'Ca++': 0.01,
        'Mg++': 0.005,
        'Fe+++': 0.001,
        'Al+++': 0.0005,
        'CO3--': 0.008,
        'OH-': 0.001,
        'PO4---': 0.002
    }
    
    # Calculate activity coefficients
    I = sum(0.5 * conc * (optimized_engine._get_species_charge(ion) or 0) ** 2 
            for ion, conc in test_ions.items())
    
    original_activities = {}
    working_activities = {}
    optimized_activities = {}
    
    for ion, conc in test_ions.items():
        charge = optimized_engine._get_species_charge(ion)
        if charge is not None:
            original_activities[ion] = original_engine.get_activity_coefficient('davies', charge, I)
            working_activities[ion] = working_engine.get_activity_coefficient('davies', charge, I)
            optimized_activities[ion] = optimized_engine.get_activity_coefficient('davies', charge, I)
    
    print(f"Ionic Strength: {I:.4f}")
    print()
    
    # Test precipitation
    try:
        original_precip = original_engine.calculate_precipitation(test_ions, original_activities, original_engine.solids)
        working_precip = working_engine.calculate_precipitation(test_ions, working_activities, working_engine.solids)
        optimized_precip = optimized_engine.calculate_precipitation(test_ions, optimized_activities, optimized_engine.solids)
        
        print("Original Engine Precipitation Results:")
        for solid, result in original_precip.items():
            print(f"  {solid}: Saturated={result.get('saturated', False)}, SI={result.get('saturation_index', 0):.3f}")
        
        print("\nWorking Engine Precipitation Results:")
        for solid, result in working_precip.items():
            print(f"  {solid}: Saturated={result.get('saturated', False)}, SI={result.get('saturation_index', 0):.3f}")
        
        print("\nOptimized Engine Precipitation Results:")
        for solid, result in optimized_precip.items():
            print(f"  {solid}: Saturated={result.get('saturated', False)}, SI={result.get('saturation_index', 0):.3f}")
            
    except Exception as e:
        print(f"Error in precipitation comparison: {e}")

def test_oh_concentration_comparison():
    """Compare OH- concentration calculations."""
    print("=" * 80)
    print("OH- CONCENTRATION COMPARISON")
    print("=" * 80)
    
    # Initialize all three engines
    original_engine = OriginalEngine()
    working_engine = Engine()
    optimized_engine = OptimizedEngine()
    
    # Test pH values
    pH_values = [6.0, 7.0, 8.0, 9.0, 10.0]
    temperature = 25.0
    
    print(f"Temperature: {temperature}°C")
    print()
    
    for pH in pH_values:
        try:
            original_oh = original_engine.calculate_oh_conc(pH, temperature)
            working_oh = working_engine.calculate_oh_conc(pH, temperature)
            optimized_oh = optimized_engine.calculate_oh_conc(pH, temperature)
            
            print(f"pH {pH}: Original OH- = {original_oh:.2e}, Working OH- = {working_oh:.2e}, Optimized OH- = {optimized_oh:.2e}")
            
        except Exception as e:
            print(f"Error at pH {pH}: {e}")

def test_pKw_comparison():
    """Compare pKw calculations."""
    print("=" * 80)
    print("PKW COMPARISON")
    print("=" * 80)
    
    # Initialize all three engines
    original_engine = OriginalEngine()
    working_engine = Engine()
    optimized_engine = OptimizedEngine()
    
    # Test temperatures
    temperatures = [0, 10, 25, 40, 60, 80]
    
    print("Temperature (°C) | Original pKw | Working pKw | Optimized pKw")
    print("-" * 70)
    
    for temp in temperatures:
        try:
            original_pkw = original_engine.calculate_pKw(temp)
            working_pkw = working_engine.calculate_pKw(temp)
            optimized_pkw = optimized_engine.calculate_pKw(temp)
            
            print(f"{temp:14.0f} | {original_pkw:13.3f} | {working_pkw:11.3f} | {optimized_pkw:13.3f}")
            
        except Exception as e:
            print(f"Error at {temp}°C: {e}")

def test_solver_comparison():
    """Compare the main solver functions between engines."""
    print("=" * 80)
    print("SOLVER COMPARISON")
    print("=" * 80)
    
    # Initialize all three engines
    original_engine = OriginalEngine()
    working_engine = Engine()
    optimized_engine = OptimizedEngine()
    
    # Test data
    test_species = {
        'Na+': 0.01,
        'Ca++': 0.005,
        'Cl-': 0.015,
        'SO4--': 0.002,
        'Fe+++': 0.0001,
        'Al+++': 0.00005
    }
    
    pH = 7.0
    temperature = 25.0
    
    print(f"Test conditions: pH = {pH}, T = {temperature}°C")
    print(f"Test species: {test_species}")
    print()
    
    try:
        # Test original solver
        original_result = original_engine.phreeqc_matched_speciation_solver(
            test_species, pH, original_engine.complexes, original_engine.solids, 
            temperature_c=temperature
        )
        
        # Test working solver
        working_result = working_engine.phreeqc_matched_speciation_solver(
            test_species, pH, working_engine.complexes, working_engine.solids, 
            temperature_c=temperature
        )
        
        # Test optimized solver
        optimized_result = optimized_engine.phreeqc_matched_speciation_solver(
            test_species, pH, optimized_engine.complexes, optimized_engine.solids, 
            temperature_c=temperature
        )
        
        print("Original Engine Results:")
        for species, conc in original_result[0].items():
            print(f"  {species}: {conc:.6f} mol/L")
        
        print("\nWorking Engine Results:")
        for species, conc in working_result[0].items():
            print(f"  {species}: {conc:.6f} mol/L")
        
        print("\nOptimized Engine Results:")
        for species, conc in optimized_result[0].items():
            print(f"  {species}: {conc:.6f} mol/L")
            
    except Exception as e:
        print(f"Error in solver comparison: {e}")

if __name__ == "__main__":
    print("COMPARISON BETWEEN ORIGINAL, WORKING, AND OPTIMIZED ENGINES")
    print("=" * 80)
    
    # Run all comparisons
    test_oh_concentration_comparison()
    print("\n")
    
    test_pKw_comparison()
    print("\n")
    
    test_hydroxide_speciation_comparison()
    print("\n")
    
    test_activity_coefficients_comparison()
    print("\n")
    
    test_precipitation_comparison()
    print("\n")
    
    test_solver_comparison()
    
    print("\n" + "=" * 80)
    print("COMPARISON COMPLETE")
    print("=" * 80) 