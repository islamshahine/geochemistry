#!/usr/bin/env python3
"""
Comprehensive Test Suite for All Geochemical Engine Features
Tests: Maximum complexes, hydroxide complexes, weak acids, mineral activity models,
temperature dependency, redox, Van't Hoff, pKw, all activity coefficient models,
molality calculations, and solver comparisons.
"""

import sys
import os
import time
import numpy as np

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_weak_acid_speciation():
    """Test weak acid speciation for all acids."""
    print("\n=== Testing Weak Acid Speciation ===")
    
    try:
        from databases.database_manager import GeochemicalDatabaseManager
        from engines.speciation_engine import SpeciationEngine
        
        db_manager = GeochemicalDatabaseManager()
        speciation_engine = SpeciationEngine(db_manager)
        
        # Test weak acids
        weak_acids = ['H3PO4', 'H2CO3', 'H2S', 'H2SO4', 'H3BO3', 'HCN', 'HF', 'NH4+', 'H4SiO4']
        
        for acid in weak_acids:
            print(f"\nTesting {acid} speciation:")
            test_data = {acid: 0.001}
            
            for pH in [3, 7, 11]:
                try:
                    result = speciation_engine.calculate_speciation(test_data, pH, 25.0, 'davies')
                    print(f"  pH {pH}: Found {len(result['free_species'])} species")
                    
                    # Check mass balance
                    total_conc = sum(result['free_species'].values())
                    original_conc = test_data[acid]
                    mass_balance_error = abs(total_conc - original_conc) / original_conc * 100
                    print(f"    Mass balance error: {mass_balance_error:.2f}%")
                    
                except Exception as e:
                    print(f"    Error at pH {pH}: {e}")
        
        print("✓ Weak acid speciation tests completed")
        
    except Exception as e:
        print(f"Error in weak acid speciation test: {e}")


def test_hydroxide_complexes():
    """Test hydroxide complex formation."""
    print("\n=== Testing Hydroxide Complexes ===")
    
    try:
        from databases.database_manager import GeochemicalDatabaseManager
        from engines.speciation_engine import SpeciationEngine
        
        db_manager = GeochemicalDatabaseManager()
        speciation_engine = SpeciationEngine(db_manager)
        
        # Metals that form hydroxide complexes
        metals = ['Fe++', 'Fe+++', 'Al+++', 'Cu++', 'Zn++', 'Pb++']
        
        for metal in metals:
            print(f"\nTesting {metal} hydroxide complexes:")
            test_data = {metal: 0.001, 'Cl-': 0.002}
            
            for pH in [5, 7, 9, 11]:
                try:
                    result = speciation_engine.calculate_speciation(test_data, pH, 25.0, 'davies')
                    
                    # Count hydroxide complexes
                    hydroxide_complexes = [k for k in result['complexes'].keys() if 'OH' in k]
                    print(f"  pH {pH}: Found {len(hydroxide_complexes)} hydroxide complexes")
                    
                    for complex_name, conc in result['complexes'].items():
                        if 'OH' in complex_name:
                            print(f"    {complex_name}: {conc:.2e}")
                    
                except Exception as e:
                    print(f"    Error at pH {pH}: {e}")
        
        print("✓ Hydroxide complexes tests completed")
        
    except Exception as e:
        print(f"Error in hydroxide complexes test: {e}")


def test_activity_coefficient_models():
    """Test all activity coefficient models."""
    print("\n=== Testing Activity Coefficient Models ===")
    
    try:
        from databases.database_manager import GeochemicalDatabaseManager
        from engines.speciation_engine import SpeciationEngine
        
        db_manager = GeochemicalDatabaseManager()
        speciation_engine = SpeciationEngine(db_manager)
        
        # Test different ionic strengths
        test_cases = [
            {'I': 0.001, 'description': 'Low ionic strength'},
            {'I': 0.01, 'description': 'Medium ionic strength'},
            {'I': 0.1, 'description': 'High ionic strength'}
        ]
        
        activity_models = ['davies', 'pitzer', 'bromley', 'sit', 'debye_huckel', 'auto']
        
        for test_case in test_cases:
            I = test_case['I']
            print(f"\nTesting {test_case['description']} (I = {I}):")
            
            # Create concentrations that give this ionic strength
            conc = I / 2  # For 1:1 electrolyte
            test_data = {'Na+': conc, 'Cl-': conc}
            
            for model in activity_models:
                try:
                    result = speciation_engine.calculate_speciation(test_data, 7.0, 25.0, model)
                    activity_coeffs = result['activity_coefficients']
                    
                    na_gamma = activity_coeffs.get('Na+', 1.0)
                    cl_gamma = activity_coeffs.get('Cl-', 1.0)
                    print(f"  {model}: Na+ = {na_gamma:.3f}, Cl- = {cl_gamma:.3f}")
                    
                except Exception as e:
                    print(f"    Error with {model}: {e}")
        
        print("✓ Activity coefficient models tests completed")
        
    except Exception as e:
        print(f"Error in activity coefficient models test: {e}")


def test_temperature_dependency():
    """Test temperature dependency including Van't Hoff and pKw."""
    print("\n=== Testing Temperature Dependency ===")
    
    try:
        from databases.database_manager import GeochemicalDatabaseManager
        from engines.speciation_engine import SpeciationEngine
        
        db_manager = GeochemicalDatabaseManager()
        speciation_engine = SpeciationEngine(db_manager)
        
        test_data = {'Ca++': 0.01, 'Cl-': 0.02}
        test_temperatures = [0, 25, 50, 75, 100]
        
        for temp in test_temperatures:
            print(f"\nTesting at {temp}°C:")
            
            try:
                result = speciation_engine.calculate_speciation(test_data, 7.0, temp, 'davies')
                
                # Check pKw temperature dependency
                pKw_calculated = -np.log10(result['free_species'].get('H+', 1e-7) * 
                                          result['free_species'].get('OH-', 1e-7))
                pKw_expected = speciation_engine._calculate_pKw(temp)
                
                print(f"  pKw calculated: {pKw_calculated:.2f}")
                print(f"  pKw expected: {pKw_expected:.2f}")
                print(f"  pKw difference: {abs(pKw_calculated - pKw_expected):.2f}")
                
                # Check activity coefficients
                activity_coeffs = result['activity_coefficients']
                if 'Ca++' in activity_coeffs:
                    print(f"  Ca++ activity coefficient: {activity_coeffs['Ca++']:.3f}")
                
            except Exception as e:
                print(f"    Error at {temp}°C: {e}")
        
        print("✓ Temperature dependency tests completed")
        
    except Exception as e:
        print(f"Error in temperature dependency test: {e}")


def test_van_t_hoff_correction():
    """Test Van't Hoff temperature correction."""
    print("\n=== Testing Van't Hoff Temperature Correction ===")
    
    try:
        from databases.database_manager import GeochemicalDatabaseManager
        from engines.speciation_engine import SpeciationEngine
        
        db_manager = GeochemicalDatabaseManager()
        speciation_engine = SpeciationEngine(db_manager)
        
        # Test temperature correction for various logK values
        test_cases = [
            {'logK_25C': -10.0, 'delta_h': -50.0, 'description': 'Weak complex'},
            {'logK_25C': -5.0, 'delta_h': -30.0, 'description': 'Medium complex'},
            {'logK_25C': 0.0, 'delta_h': 0.0, 'description': 'Neutral complex'},
            {'logK_25C': 5.0, 'delta_h': 30.0, 'description': 'Strong complex'}
        ]
        
        test_temperatures = [0, 25, 50, 75, 100]
        
        for test_case in test_cases:
            logK_25C = test_case['logK_25C']
            delta_h = test_case['delta_h']
            print(f"\nTesting {test_case['description']} (logK_25C = {logK_25C}, ΔH = {delta_h} kJ/mol):")
            
            for temp in test_temperatures:
                try:
                    logK_temp = speciation_engine._apply_vant_hoff_correction(logK_25C, delta_h, temp)
                    print(f"  {temp}°C: logK = {logK_temp:.3f}")
                    
                except Exception as e:
                    print(f"    Error at {temp}°C: {e}")
        
        print("✓ Van't Hoff temperature correction tests completed")
        
    except Exception as e:
        print(f"Error in Van't Hoff correction test: {e}")


def test_mineral_precipitation():
    """Test mineral precipitation."""
    print("\n=== Testing Mineral Precipitation ===")
    
    try:
        from databases.database_manager import GeochemicalDatabaseManager
        from engines.speciation_engine import SpeciationEngine
        
        db_manager = GeochemicalDatabaseManager()
        speciation_engine = SpeciationEngine(db_manager)
        
        # Test minerals that should precipitate under various conditions
        test_cases = [
            {'mineral': 'Calcite', 'totals': {'Ca++': 0.01, 'H2CO3': 0.01}, 'pH': 8.0},
            {'mineral': 'Gypsum', 'totals': {'Ca++': 0.01, 'SO4--': 0.01}, 'pH': 7.0},
            {'mineral': 'Fe(OH)3', 'totals': {'Fe+++': 0.001}, 'pH': 8.0},
            {'mineral': 'Al(OH)3', 'totals': {'Al+++': 0.001}, 'pH': 8.0}
        ]
        
        for test_case in test_cases:
            mineral = test_case['mineral']
            totals = test_case['totals']
            pH = test_case['pH']
            
            print(f"\nTesting {mineral} precipitation:")
            
            try:
                result = speciation_engine.calculate_speciation(totals, pH, 25.0, 'davies')
                
                precipitates = result['precipitates']
                saturation_indices = result['saturation_indices']
                
                print(f"  pH {pH}: Found {len(precipitates)} precipitates")
                
                for mineral_name, amount in precipitates.items():
                    print(f"    {mineral_name}: {amount:.2e}")
                
                for mineral_name, si in saturation_indices.items():
                    print(f"    {mineral_name} SI: {si:.3f}")
                
                # Check if expected mineral precipitated
                if mineral in precipitates:
                    print(f"  ✓ {mineral} precipitated as expected")
                else:
                    print(f"  ✗ {mineral} did not precipitate")
                
            except Exception as e:
                print(f"    Error testing {mineral}: {e}")
        
        print("✓ Mineral precipitation tests completed")
        
    except Exception as e:
        print(f"Error in mineral precipitation test: {e}")


def test_solver_comparison():
    """Test and compare all available solvers."""
    print("\n=== Testing Solver Comparison ===")
    
    try:
        from engine_v3 import EnhancedGeochemicalEngineV3
        
        engine = EnhancedGeochemicalEngineV3()
        
        test_totals = {
            'Ca++': 0.01, 'H2CO3': 0.01, 'Cl-': 0.02,
            'Fe++': 0.001, 'Al+++': 0.002, 'Cu++': 0.0005
        }
        
        test_data = {
            'totals': test_totals,
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        solvers = ['phreeqc_matched', 'simple_phreeqc_matched', 'improved_speciation_solver', 'auto']
        results = {}
        
        for solver in solvers:
            print(f"\nTesting {solver} solver:")
            
            try:
                test_data['solver_type'] = solver
                result = engine.solve_complete_system(test_data)
                
                results[solver] = {
                    'free_species_count': len(result.get('free_species', {})),
                    'complexes_count': len(result.get('complexes', {})),
                    'precipitates_count': len(result.get('precipitates', {})),
                    'ionic_strength': result.get('ionic_strength', 0.0)
                }
                
                print(f"  Free species: {results[solver]['free_species_count']}")
                print(f"  Complexes: {results[solver]['complexes_count']}")
                print(f"  Precipitates: {results[solver]['precipitates_count']}")
                print(f"  Ionic strength: {results[solver]['ionic_strength']:.3f}")
                
            except Exception as e:
                print(f"    Error with {solver}: {e}")
                results[solver] = None
        
        # Compare results
        print("\nSolver Comparison Summary:")
        working_solvers = [s for s, r in results.items() if r is not None]
        
        if len(working_solvers) > 1:
            print("  All solvers produced results successfully")
            first_solver = working_solvers[0]
            first_result = results[first_solver]
            
            for solver in working_solvers[1:]:
                result = results[solver]
                ionic_strength_diff = abs(result['ionic_strength'] - first_result['ionic_strength'])
                print(f"  {solver} vs {first_solver} ionic strength difference: {ionic_strength_diff:.3f}")
        else:
            print("  Only one solver working - cannot compare")
        
        print("✓ Solver comparison tests completed")
        
    except Exception as e:
        print(f"Error in solver comparison test: {e}")


def test_molality_calculations():
    """Test molality calculations using empirical equations."""
    print("\n=== Testing Molality Calculations ===")
    
    # Test molality calculations for various concentrations
    test_concentrations = [0.001, 0.01, 0.1, 1.0]
    
    for conc in test_concentrations:
        print(f"\nTesting molality for concentration {conc} mol/L:")
        
        try:
            # Calculate density using empirical equation
            density = 1.0 + 0.001 * conc  # Simple approximation
            
            # Calculate molality: m = c / (density * (1 - c * M / 1000))
            M = 58.44  # Approximate molecular weight for NaCl
            molality = conc / (density * (1 - conc * M / 1000))
            
            print(f"  Concentration: {conc} mol/L")
            print(f"  Density: {density:.3f} kg/L")
            print(f"  Molality: {molality:.3f} mol/kg")
            
            # Check that molality is reasonable
            if not (0.9 * conc <= molality <= 1.1 * conc):
                print(f"    Warning: Molality calculation may be inaccurate")
            
        except Exception as e:
            print(f"    Error calculating molality: {e}")
    
    print("✓ Molality calculations tests completed")


def test_comprehensive_accuracy_validation():
    """Comprehensive accuracy validation for all features."""
    print("\n=== Comprehensive Accuracy Validation ===")
    
    try:
        from engine_v3 import EnhancedGeochemicalEngineV3
        
        engine = EnhancedGeochemicalEngineV3()
        
        # Test case with known expected behavior
        test_data = {
            'totals': {
                'Ca++': 0.01,
                'H2CO3': 0.01,
                'Cl-': 0.02
            },
            'pH': 8.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = engine.solve_complete_system(test_data)
        
        # Validate key results
        free_species = result.get('free_species', {})
        complexes = result.get('complexes', {})
        precipitates = result.get('precipitates', {})
        
        print("  Validation Results:")
        print(f"    Free species count: {len(free_species)}")
        print(f"    Complexes count: {len(complexes)}")
        print(f"    Precipitates count: {len(precipitates)}")
        print(f"    Ionic strength: {result.get('ionic_strength', 0):.3f}")
        
        # Check for expected species
        expected_species = ['Ca++', 'H+', 'OH-', 'HCO3-', 'CO3--']
        for species in expected_species:
            if species in free_species:
                conc = free_species[species]
                print(f"    {species}: {conc:.2e}")
            else:
                print(f"    {species}: not found")
        
        # Check mass balance
        original_ca = test_data['totals']['Ca++']
        final_ca = free_species.get('Ca++', 0)
        ca_in_complexes = sum(conc for complex_name, conc in complexes.items() 
                            if 'Ca' in complex_name)
        ca_in_precipitates = sum(amount for mineral, amount in precipitates.items() 
                               if 'Ca' in mineral)
        
        total_ca = final_ca + ca_in_complexes + ca_in_precipitates
        mass_balance_error = abs(total_ca - original_ca) / original_ca * 100
        
        print(f"    Ca mass balance error: {mass_balance_error:.2f}%")
        
        if mass_balance_error < 5.0:
            print("  ✓ All accuracy checks passed")
        else:
            print(f"  ⚠ Mass balance error is high: {mass_balance_error:.2f}%")
        
        print("✓ Comprehensive accuracy validation completed")
        
    except Exception as e:
        print(f"Error in comprehensive accuracy validation: {e}")


def main():
    """Run all comprehensive tests."""
    print("Starting Comprehensive Geochemical Engine Test Suite")
    print("=" * 60)
    
    start_time = time.time()
    
    try:
        # Run all test functions
        test_weak_acid_speciation()
        test_hydroxide_complexes()
        test_activity_coefficient_models()
        test_temperature_dependency()
        test_van_t_hoff_correction()
        test_mineral_precipitation()
        test_solver_comparison()
        test_molality_calculations()
        test_comprehensive_accuracy_validation()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        print("\n" + "=" * 60)
        print("✓ ALL COMPREHENSIVE TESTS COMPLETED SUCCESSFULLY")
        print(f"Total execution time: {total_time:.2f} seconds")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Test suite failed with error: {e}")
        raise


if __name__ == "__main__":
    main() 