#!/usr/bin/env python3
"""
Comprehensive Weak Acid Speciation Review
========================================

This script performs a comprehensive review of all weak acids from pKas.json
across all engines and presents results in a table format.
"""

import sys
import os
import json
from typing import Dict, List, Any
import pandas as pd

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def load_pkas_database():
    """Load the pKas database."""
    try:
        with open('databases/pKas.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading pKas database: {e}")
        return {}

def get_expected_species_for_acid(acid_name: str, acid_data: Dict[str, Any]) -> List[str]:
    """Get expected species names for an acid based on its pKa structure."""
    species_names = []
    
    # Check for numbered pKa values
    pka_count = 0
    i = 1
    while f'pKa{i}' in acid_data:
        pka_count += 1
        i += 1
    
    # If no numbered pKa values, check for single 'pKa'
    if pka_count == 0 and 'pKa' in acid_data:
        pka_count = 1
    
    # Generate species names based on acid name and pKa count
    if acid_name == "H2CO3":
        return ["H2CO3", "HCO3-", "CO3--"]
    elif acid_name == "H3PO4":
        return ["H3PO4", "H2PO4-", "HPO4--", "PO4---"]
    elif acid_name == "H2SO4":
        return ["H2SO4", "HSO4-", "SO4--"]
    elif acid_name == "H2S":
        return ["H2S", "HS-", "S--"]
    elif acid_name == "H3AsO3":
        return ["H3AsO3", "H2AsO3-", "HAsO3--", "AsO3---"]
    elif acid_name == "H3BO3":
        return ["H3BO3", "H2BO3-", "HBO3--", "BO3---"]
    elif acid_name == "H4SiO4":
        return ["H4SiO4", "H3SiO4-", "H2SiO4--", "HSiO4---", "SiO4----"]
    elif acid_name == "NH4+":
        return ["NH4+", "NH3"]
    elif acid_name == "HOCl":
        return ["HOCl", "OCl-"]
    elif acid_name == "HCN":
        return ["HCN", "CN-"]
    elif acid_name == "HF":
        return ["HF", "F-"]
    elif acid_name == "H2SO3":
        return ["H2SO3", "HSO3-", "SO3--"]
    elif acid_name == "HNO2":
        return ["HNO2", "NO2-"]
    elif acid_name == "CH3COOH":
        return ["CH3COOH", "CH3COO-"]
    elif acid_name == "HCOOH":
        return ["HCOOH", "HCOO-"]
    elif acid_name == "HCl":
        return ["HCl", "Cl-"]
    elif acid_name == "HNO3":
        return ["HNO3", "NO3-"]
    elif acid_name == "H4EDTA":
        return ["H4EDTA", "H3EDTA-", "H2EDTA--", "HEDTA---", "EDTA----"]
    else:
        # Generic case
        for i in range(pka_count + 1):
            if i == 0:
                species_names.append(acid_name)
            else:
                # Remove H+ and add appropriate charge
                base_name = acid_name.replace(f"H{i}", "")
                charge = "-" * i
                species_names.append(f"{base_name}{charge}")
        return species_names

def test_engine_weak_acid_speciation(engine, acid_name: str, acid_data: Dict[str, Any], 
                                    test_ph: float = 7.0, test_conc: float = 0.01) -> Dict[str, Any]:
    """Test weak acid speciation for a specific engine and acid."""
    try:
        # Create test input
        test_input = {acid_name: test_conc}
        
        # Test weak acid speciation
        weak_acid_results = engine.speciate_weak_acids(test_input, test_ph, 25.0)
        
        # Get expected species
        expected_species = get_expected_species_for_acid(acid_name, acid_data)
        
        # Analyze results
        results = {
            'acid_name': acid_name,
            'expected_species': expected_species,
            'found_species': [],
            'missing_species': [],
            'total_concentration': 0.0,
            'mass_balance_error': 0.0,
            'dominant_species': None,
            'dominant_fraction': 0.0
        }
        
        # Check which species were found
        for species in expected_species:
            if species in weak_acid_results:
                conc = weak_acid_results[species]
                results['found_species'].append(species)
                results['total_concentration'] += conc
                
                # Track dominant species
                if conc > results['dominant_fraction']:
                    results['dominant_species'] = species
                    results['dominant_fraction'] = conc
            else:
                results['missing_species'].append(species)
        
        # Calculate mass balance error
        if results['total_concentration'] > 0:
            results['mass_balance_error'] = abs(results['total_concentration'] - test_conc) / test_conc * 100
        
        return results
        
    except Exception as e:
        return {
            'acid_name': acid_name,
            'error': str(e),
            'expected_species': get_expected_species_for_acid(acid_name, acid_data),
            'found_species': [],
            'missing_species': [],
            'total_concentration': 0.0,
            'mass_balance_error': 0.0,
            'dominant_species': None,
            'dominant_fraction': 0.0
        }

def run_comprehensive_review():
    """Run comprehensive review of all weak acids across all engines."""
    
    print("🔍 COMPREHENSIVE WEAK ACID SPECIATION REVIEW")
    print("=" * 80)
    
    # Load pKas database
    pkas_data = load_pkas_database()
    if not pkas_data:
        return
    
    print(f"📊 Testing {len(pkas_data)} weak acids from pKas.json database")
    print(f"🔧 Testing across all engines at pH=7.0")
    print()
    
    # Initialize engines
    engines = {}
    try:
        from engine_working_unified import WorkingEngine
        engines['Working'] = WorkingEngine()
        print("✅ Working Engine loaded")
    except Exception as e:
        print(f"❌ Working Engine error: {e}")
    
    try:
        from engine_optimized_unified import OptimizedEngine
        engines['Optimized'] = OptimizedEngine()
        print("✅ Optimized Engine loaded")
    except Exception as e:
        print(f"❌ Optimized Engine error: {e}")
    
    try:
        from enhanced_engine_unified import EnhancedEngine
        engines['Enhanced'] = EnhancedEngine()
        print("✅ Enhanced Engine loaded")
    except Exception as e:
        print(f"❌ Enhanced Engine error: {e}")
    
    if not engines:
        print("❌ No engines loaded successfully")
        return
    
    print()
    
    # Test each acid across all engines
    all_results = []
    
    for acid_name, acid_data in pkas_data.items():
        print(f"🔍 Testing {acid_name}...")
        
        acid_results = {'acid_name': acid_name}
        
        # Get acid properties
        pka_values = []
        i = 1
        while f'pKa{i}' in acid_data:
            pka_values.append(acid_data[f'pKa{i}'])
            i += 1
        if not pka_values and 'pKa' in acid_data:
            pka_values.append(acid_data['pKa'])
        
        acid_results['pka_values'] = pka_values
        acid_results['pka_count'] = len(pka_values)
        
        # Test each engine
        for engine_name, engine in engines.items():
            result = test_engine_weak_acid_speciation(engine, acid_name, acid_data)
            acid_results[f'{engine_name}_found'] = len(result['found_species'])
            acid_results[f'{engine_name}_missing'] = len(result['missing_species'])
            acid_results[f'{engine_name}_total'] = result['total_concentration']
            acid_results[f'{engine_name}_error'] = result.get('error', '')
            acid_results[f'{engine_name}_dominant'] = result['dominant_species']
            acid_results[f'{engine_name}_mass_balance'] = result['mass_balance_error']
        
        all_results.append(acid_results)
    
    # Create summary table
    print("\n" + "=" * 80)
    print("📋 COMPREHENSIVE WEAK ACID SPECIATION RESULTS")
    print("=" * 80)
    
    # Create DataFrame for better formatting
    df_data = []
    for result in all_results:
        row = {
            'Acid': result['acid_name'],
            'pKa Count': result['pka_count'],
            'pKa Values': str(result['pka_values'])
        }
        
        for engine_name in engines.keys():
            row[f'{engine_name}_Found'] = result[f'{engine_name}_found']
            row[f'{engine_name}_Missing'] = result[f'{engine_name}_missing']
            row[f'{engine_name}_Total'] = f"{result[f'{engine_name}_total']:.6f}"
            row[f'{engine_name}_Dominant'] = result[f'{engine_name}_dominant'] or 'N/A'
            row[f'{engine_name}_Mass_Error'] = f"{result[f'{engine_name}_mass_balance']:.2f}%"
            if result[f'{engine_name}_error']:
                row[f'{engine_name}_Error'] = result[f'{engine_name}_error']
        
        df_data.append(row)
    
    df = pd.DataFrame(df_data)
    
    # Display table
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', 20)
    
    print(df.to_string(index=False))
    
    # Summary statistics
    print("\n" + "=" * 80)
    print("📊 SUMMARY STATISTICS")
    print("=" * 80)
    
    for engine_name in engines.keys():
        print(f"\n🔧 {engine_name} Engine:")
        
        # Count acids with issues
        total_acids = len(all_results)
        acids_with_errors = sum(1 for r in all_results if r[f'{engine_name}_error'])
        acids_with_missing = sum(1 for r in all_results if r[f'{engine_name}_missing'] > 0)
        acids_with_mass_balance_issues = sum(1 for r in all_results if r[f'{engine_name}_mass_balance'] > 5.0)
        
        print(f"   Total acids tested: {total_acids}")
        print(f"   Acids with errors: {acids_with_errors}")
        print(f"   Acids with missing species: {acids_with_missing}")
        print(f"   Acids with mass balance issues (>5%): {acids_with_mass_balance_issues}")
        
        # List problematic acids
        problematic_acids = []
        for r in all_results:
            if (r[f'{engine_name}_error'] or 
                r[f'{engine_name}_missing'] > 0 or 
                r[f'{engine_name}_mass_balance'] > 5.0):
                problematic_acids.append(r['acid_name'])
        
        if problematic_acids:
            print(f"   Problematic acids: {', '.join(problematic_acids)}")
        else:
            print(f"   ✅ All acids working correctly")
    
    # Specific issues analysis
    print("\n" + "=" * 80)
    print("🔍 SPECIFIC ISSUES ANALYSIS")
    print("=" * 80)
    
    for result in all_results:
        acid_name = result['acid_name']
        issues = []
        
        for engine_name in engines.keys():
            if result[f'{engine_name}_error']:
                issues.append(f"{engine_name}: {result[f'{engine_name}_error']}")
            elif result[f'{engine_name}_missing'] > 0:
                issues.append(f"{engine_name}: Missing {result[f'{engine_name}_missing']} species")
            elif result[f'{engine_name}_mass_balance'] > 5.0:
                issues.append(f"{engine_name}: Mass balance error {result[f'{engine_name}_mass_balance']:.1f}%")
        
        if issues:
            print(f"\n❌ {acid_name}:")
            for issue in issues:
                print(f"   - {issue}")

if __name__ == "__main__":
    run_comprehensive_review() 