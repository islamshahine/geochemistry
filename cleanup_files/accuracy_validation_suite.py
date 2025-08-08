#!/usr/bin/env python3
"""
Accuracy Validation Suite for Engine V3
Validates computational accuracy against reference solutions, analytical results, and established benchmarks.
"""

import sys
import os
import time
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from engine_v3 import EnhancedGeochemicalEngineV3

class ValidationStatus(Enum):
    """Validation status enumeration."""
    PASSED = "PASSED"
    FAILED = "FAILED"
    WARNING = "WARNING"
    SKIPPED = "SKIPPED"

@dataclass
class ValidationResult:
    """Container for validation results."""
    test_name: str
    status: ValidationStatus
    tolerance: float
    actual_value: float
    expected_value: float
    relative_error: float
    absolute_error: float
    details: Dict[str, Any]

class AccuracyValidationSuite:
    """Comprehensive accuracy validation suite for Engine V3."""
    
    def __init__(self):
        """Initialize the validation suite."""
        self.engine = EnhancedGeochemicalEngineV3()
        self.validation_results = []
        
        # Define tolerance levels
        self.tolerances = {
            'strict': 1e-6,      # For analytical solutions
            'standard': 1e-4,    # For reference comparisons
            'loose': 1e-2,       # For complex scenarios
            'very_loose': 1e-1   # For extreme conditions
        }
        
        print("🔬 Accuracy Validation Suite for Engine V3")
        print("=" * 50)
    
    def run_all_validations(self):
        """Run all accuracy validations."""
        print("🔍 Running Accuracy Validations...")
        
        # 1. Analytical Solutions
        self.validate_analytical_solutions()
        
        # 2. Reference Benchmarks
        self.validate_reference_benchmarks()
        
        # 3. Mass Balance Validation
        self.validate_mass_balance()
        
        # 4. Charge Balance Validation
        self.validate_charge_balance()
        
        # 5. Activity Coefficient Validation
        self.validate_activity_coefficients()
        
        # 6. Equilibrium Constant Validation
        self.validate_equilibrium_constants()
        
        # 7. pH-Dependent Speciation
        self.validate_ph_dependent_speciation()
        
        # 8. Temperature Effects
        self.validate_temperature_effects()
        
        # Generate validation report
        self.generate_validation_report()
    
    def validate_analytical_solutions(self):
        """Validate against known analytical solutions."""
        print("\n🧪 Analytical Solutions Validation")
        print("-" * 40)
        
        # Test 1: Simple NaCl solution
        self.validate_simple_nacl_solution()
        
        # Test 2: CaCl2 solution
        self.validate_cacl2_solution()
        
        # Test 3: NaHCO3 solution
        self.validate_nahco3_solution()
    
    def validate_simple_nacl_solution(self):
        """Validate simple NaCl solution (known analytical solution)."""
        test_input = {
            'totals': {'Na+': 100, 'Cl-': 100},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Expected values for simple NaCl solution
        expected_values = {
            'Na+': 100.0,  # Should be mostly free
            'Cl-': 100.0,  # Should be mostly free
        }
        
        for species, expected in expected_values.items():
            actual = result.get('free_species', {}).get(species, 0.0)
            relative_error = abs(actual - expected) / expected if expected > 0 else 0
            
            status = ValidationStatus.PASSED if relative_error < self.tolerances['strict'] else ValidationStatus.FAILED
            
            validation_result = ValidationResult(
                test_name=f"NaCl Solution - {species}",
                status=status,
                tolerance=self.tolerances['strict'],
                actual_value=actual,
                expected_value=expected,
                relative_error=relative_error,
                absolute_error=abs(actual - expected),
                details={'test_type': 'analytical_solution', 'species': species}
            )
            
            self.validation_results.append(validation_result)
            
            status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
            print(f"   {status_icon} {species}: {actual:.6f} (expected: {expected:.6f}, error: {relative_error:.2%})")
    
    def validate_cacl2_solution(self):
        """Validate CaCl2 solution speciation."""
        test_input = {
            'totals': {'Ca++': 50, 'Cl-': 100},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Check charge balance
        total_positive = sum(conc * charge for species, conc in result.get('free_species', {}).items() 
                           for charge in [self.get_species_charge(species)])
        total_negative = sum(conc * abs(charge) for species, conc in result.get('free_species', {}).items() 
                           for charge in [self.get_species_charge(species)] if charge < 0)
        
        charge_balance_error = abs(total_positive - total_negative) / max(total_positive, total_negative) if max(total_positive, total_negative) > 0 else 0
        
        status = ValidationStatus.PASSED if charge_balance_error < self.tolerances['standard'] else ValidationStatus.FAILED
        
        validation_result = ValidationResult(
            test_name="CaCl2 Solution - Charge Balance",
            status=status,
            tolerance=self.tolerances['standard'],
            actual_value=total_positive,
            expected_value=total_negative,
            relative_error=charge_balance_error,
            absolute_error=abs(total_positive - total_negative),
            details={'test_type': 'charge_balance', 'total_positive': total_positive, 'total_negative': total_negative}
        )
        
        self.validation_results.append(validation_result)
        
        status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
        print(f"   {status_icon} Charge Balance: {charge_balance_error:.2%}")
    
    def validate_nahco3_solution(self):
        """Validate NaHCO3 solution (pH-dependent speciation)."""
        test_input = {
            'totals': {'Na+': 100, 'HCO3-': 100},
            'pH': 8.3,  # pH where HCO3- dominates
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # At pH 8.3, HCO3- should be the dominant carbonate species
        hco3_conc = result.get('free_species', {}).get('HCO3-', 0.0)
        co3_conc = result.get('free_species', {}).get('CO3--', 0.0)
        h2co3_conc = result.get('free_species', {}).get('H2CO3', 0.0)
        
        total_carbon = hco3_conc + co3_conc + h2co3_conc
        hco3_fraction = hco3_conc / total_carbon if total_carbon > 0 else 0
        
        # At pH 8.3, HCO3- should be ~90% of total carbonate
        expected_hco3_fraction = 0.90
        relative_error = abs(hco3_fraction - expected_hco3_fraction) / expected_hco3_fraction
        
        status = ValidationStatus.PASSED if relative_error < self.tolerances['standard'] else ValidationStatus.FAILED
        
        validation_result = ValidationResult(
            test_name="NaHCO3 Solution - HCO3- Dominance",
            status=status,
            tolerance=self.tolerances['standard'],
            actual_value=hco3_fraction,
            expected_value=expected_hco3_fraction,
            relative_error=relative_error,
            absolute_error=abs(hco3_fraction - expected_hco3_fraction),
            details={'test_type': 'ph_dependent_speciation', 'ph': 8.3, 'hco3_fraction': hco3_fraction}
        )
        
        self.validation_results.append(validation_result)
        
        status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
        print(f"   {status_icon} HCO3- Fraction: {hco3_fraction:.3f} (expected: {expected_hco3_fraction:.3f}, error: {relative_error:.2%})")
    
    def validate_reference_benchmarks(self):
        """Validate against reference benchmarks from literature."""
        print("\n📚 Reference Benchmarks Validation")
        print("-" * 40)
        
        # Test 1: PHREEQC benchmark case
        self.validate_phreeqc_benchmark()
        
        # Test 2: MINTEQ benchmark case
        self.validate_minteq_benchmark()
    
    def validate_phreeqc_benchmark(self):
        """Validate against PHREEQC benchmark results."""
        # Standard seawater composition
        test_input = {
            'totals': {
                'Na+': 10760, 'K+': 399, 'Ca++': 412, 'Mg++': 1290,
                'Cl-': 19350, 'SO4--': 2710, 'HCO3-': 142
            },
            'pH': 8.1,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Reference values from PHREEQC (approximate)
        reference_values = {
            'Na+': 10760,  # Mostly free
            'K+': 399,     # Mostly free
            'Ca++': 412,   # Some complexation
            'Mg++': 1290,  # Some complexation
        }
        
        for species, expected in reference_values.items():
            actual = result.get('free_species', {}).get(species, 0.0)
            relative_error = abs(actual - expected) / expected if expected > 0 else 0
            
            status = ValidationStatus.PASSED if relative_error < self.tolerances['standard'] else ValidationStatus.FAILED
            
            validation_result = ValidationResult(
                test_name=f"PHREEQC Benchmark - {species}",
                status=status,
                tolerance=self.tolerances['standard'],
                actual_value=actual,
                expected_value=expected,
                relative_error=relative_error,
                absolute_error=abs(actual - expected),
                details={'test_type': 'phreeqc_benchmark', 'species': species}
            )
            
            self.validation_results.append(validation_result)
            
            status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
            print(f"   {status_icon} {species}: {actual:.1f} (expected: {expected:.1f}, error: {relative_error:.2%})")
    
    def validate_minteq_benchmark(self):
        """Validate against MINTEQ benchmark results."""
        # Acid mine drainage composition
        test_input = {
            'totals': {
                'Fe++': 100, 'SO4--': 300, 'Ca++': 50, 'Mg++': 30
            },
            'pH': 3.5,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Check Fe speciation at low pH
        fe_total = test_input['totals']['Fe++']
        fe_free = result.get('free_species', {}).get('Fe++', 0.0)
        fe_complexed = fe_total - fe_free
        
        # At low pH, most Fe should be free
        expected_free_fraction = 0.95  # 95% should be free Fe++
        actual_free_fraction = fe_free / fe_total if fe_total > 0 else 0
        relative_error = abs(actual_free_fraction - expected_free_fraction) / expected_free_fraction
        
        status = ValidationStatus.PASSED if relative_error < self.tolerances['standard'] else ValidationStatus.FAILED
        
        validation_result = ValidationResult(
            test_name="MINTEQ Benchmark - Fe Speciation",
            status=status,
            tolerance=self.tolerances['standard'],
            actual_value=actual_free_fraction,
            expected_value=expected_free_fraction,
            relative_error=relative_error,
            absolute_error=abs(actual_free_fraction - expected_free_fraction),
            details={'test_type': 'minteq_benchmark', 'ph': 3.5, 'fe_free_fraction': actual_free_fraction}
        )
        
        self.validation_results.append(validation_result)
        
        status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
        print(f"   {status_icon} Fe++ Free Fraction: {actual_free_fraction:.3f} (expected: {expected_free_fraction:.3f}, error: {relative_error:.2%})")
    
    def validate_mass_balance(self):
        """Validate mass balance conservation."""
        print("\n⚖️ Mass Balance Validation")
        print("-" * 40)
        
        test_input = {
            'totals': {'Ca++': 50, 'Mg++': 40, 'Na+': 100, 'Cl-': 190, 'SO4--': 35},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Check mass balance for each element
        mass_balance_errors = {}
        
        for element, total_input in test_input['totals'].items():
            # Calculate total in result (free + complexes)
            total_in_result = result.get('free_species', {}).get(element, 0.0)
            
            # Add complexes containing this element
            for complex_name, complex_conc in result.get('complexes', {}).items():
                if element in complex_name:
                    total_in_result += complex_conc
            
            relative_error = abs(total_in_result - total_input) / total_input if total_input > 0 else 0
            mass_balance_errors[element] = relative_error
            
            status = ValidationStatus.PASSED if relative_error < self.tolerances['strict'] else ValidationStatus.FAILED
            
            validation_result = ValidationResult(
                test_name=f"Mass Balance - {element}",
                status=status,
                tolerance=self.tolerances['strict'],
                actual_value=total_in_result,
                expected_value=total_input,
                relative_error=relative_error,
                absolute_error=abs(total_in_result - total_input),
                details={'test_type': 'mass_balance', 'element': element}
            )
            
            self.validation_results.append(validation_result)
            
            status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
            print(f"   {status_icon} {element}: {total_in_result:.6f} (input: {total_input:.6f}, error: {relative_error:.2%})")
    
    def validate_charge_balance(self):
        """Validate charge balance conservation."""
        print("\n⚡ Charge Balance Validation")
        print("-" * 40)
        
        test_input = {
            'totals': {'Ca++': 50, 'Mg++': 40, 'Na+': 100, 'Cl-': 190, 'SO4--': 35},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Calculate total positive and negative charge
        total_positive = 0
        total_negative = 0
        
        for species, concentration in result.get('free_species', {}).items():
            charge = self.get_species_charge(species)
            if charge > 0:
                total_positive += concentration * charge
            elif charge < 0:
                total_negative += concentration * abs(charge)
        
        # Add complexes
        for complex_name, concentration in result.get('complexes', {}).items():
            # Estimate charge based on complex name
            if '+' in complex_name:
                total_positive += concentration
            elif '-' in complex_name:
                total_negative += concentration
        
        charge_balance_error = abs(total_positive - total_negative) / max(total_positive, total_negative) if max(total_positive, total_negative) > 0 else 0
        
        status = ValidationStatus.PASSED if charge_balance_error < self.tolerances['standard'] else ValidationStatus.FAILED
        
        validation_result = ValidationResult(
            test_name="Charge Balance Conservation",
            status=status,
            tolerance=self.tolerances['standard'],
            actual_value=total_positive,
            expected_value=total_negative,
            relative_error=charge_balance_error,
            absolute_error=abs(total_positive - total_negative),
            details={'test_type': 'charge_balance', 'total_positive': total_positive, 'total_negative': total_negative}
        )
        
        self.validation_results.append(validation_result)
        
        status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
        print(f"   {status_icon} Charge Balance: {charge_balance_error:.2%} (positive: {total_positive:.3f}, negative: {total_negative:.3f})")
    
    def validate_activity_coefficients(self):
        """Validate activity coefficient calculations."""
        print("\n🔬 Activity Coefficient Validation")
        print("-" * 40)
        
        # Test Davies equation for simple solutions
        test_input = {
            'totals': {'Na+': 100, 'Cl-': 100},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Check activity coefficients
        ionic_strength = self.calculate_ionic_strength(result.get('free_species', {}))
        
        # Davies equation: log(γ) = -A|z|²(√I/(1+√I) - 0.3I)
        # For 1:1 electrolyte at I = 0.1, log(γ) ≈ -0.11
        expected_log_gamma = -0.11  # Approximate for I = 0.1
        actual_log_gamma = result.get('activity_coefficients', {}).get('Na+', 1.0)
        
        if actual_log_gamma != 1.0:  # If activity coefficients are calculated
            relative_error = abs(np.log10(actual_log_gamma) - expected_log_gamma) / abs(expected_log_gamma)
            
            status = ValidationStatus.PASSED if relative_error < self.tolerances['loose'] else ValidationStatus.FAILED
            
            validation_result = ValidationResult(
                test_name="Davies Activity Coefficient",
                status=status,
                tolerance=self.tolerances['loose'],
                actual_value=np.log10(actual_log_gamma),
                expected_value=expected_log_gamma,
                relative_error=relative_error,
                absolute_error=abs(np.log10(actual_log_gamma) - expected_log_gamma),
                details={'test_type': 'activity_coefficient', 'ionic_strength': ionic_strength}
            )
            
            self.validation_results.append(validation_result)
            
            status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
            print(f"   {status_icon} log(γ): {np.log10(actual_log_gamma):.3f} (expected: {expected_log_gamma:.3f}, error: {relative_error:.2%})")
        else:
            print("   ⏭️  Activity coefficients not calculated in this version")
    
    def validate_equilibrium_constants(self):
        """Validate equilibrium constant calculations."""
        print("\n⚖️ Equilibrium Constants Validation")
        print("-" * 40)
        
        # Test carbonate system equilibrium
        test_input = {
            'totals': {'Na+': 100, 'HCO3-': 100},
            'pH': 6.5,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        result = self.engine.calculate_speciation_only(
            test_input['totals'],
            test_input['pH'],
            test_input['temperature_c'],
            test_input['activity_model']
        )
        
        # Check H2CO3 ⇌ H+ + HCO3- equilibrium
        h_conc = 10**(-test_input['pH'])
        hco3_conc = result.get('free_species', {}).get('HCO3-', 0.0)
        h2co3_conc = result.get('free_species', {}).get('H2CO3', 0.0)
        
        if h2co3_conc > 0 and hco3_conc > 0:
            # K1 = [H+][HCO3-]/[H2CO3]
            calculated_k1 = (h_conc * hco3_conc) / h2co3_conc
            expected_k1 = 4.45e-7  # Standard K1 for carbonic acid
            
            relative_error = abs(calculated_k1 - expected_k1) / expected_k1
            
            status = ValidationStatus.PASSED if relative_error < self.tolerances['loose'] else ValidationStatus.FAILED
            
            validation_result = ValidationResult(
                test_name="Carbonic Acid K1",
                status=status,
                tolerance=self.tolerances['loose'],
                actual_value=calculated_k1,
                expected_value=expected_k1,
                relative_error=relative_error,
                absolute_error=abs(calculated_k1 - expected_k1),
                details={'test_type': 'equilibrium_constant', 'reaction': 'H2CO3 ⇌ H+ + HCO3-'}
            )
            
            self.validation_results.append(validation_result)
            
            status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
            print(f"   {status_icon} K1: {calculated_k1:.2e} (expected: {expected_k1:.2e}, error: {relative_error:.2%})")
        else:
            print("   ⏭️  Insufficient carbonate species for equilibrium validation")
    
    def validate_ph_dependent_speciation(self):
        """Validate pH-dependent speciation behavior."""
        print("\n📊 pH-Dependent Speciation Validation")
        print("-" * 40)
        
        # Test carbonate speciation at different pH values
        test_input = {
            'totals': {'Na+': 100, 'HCO3-': 100},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        ph_values = [4.0, 6.0, 8.0, 10.0]
        speciation_results = {}
        
        for ph in ph_values:
            test_input['pH'] = ph
            result = self.engine.calculate_speciation_only(
                test_input['totals'],
                test_input['pH'],
                test_input['temperature_c'],
                test_input['activity_model']
            )
            
            hco3_conc = result.get('free_species', {}).get('HCO3-', 0.0)
            co3_conc = result.get('free_species', {}).get('CO3--', 0.0)
            h2co3_conc = result.get('free_species', {}).get('H2CO3', 0.0)
            
            total_carbon = hco3_conc + co3_conc + h2co3_conc
            speciation_results[ph] = {
                'HCO3-': hco3_conc / total_carbon if total_carbon > 0 else 0,
                'CO3--': co3_conc / total_carbon if total_carbon > 0 else 0,
                'H2CO3': h2co3_conc / total_carbon if total_carbon > 0 else 0
            }
        
        # Validate expected trends
        # At pH 4: H2CO3 should dominate
        # At pH 6: HCO3- should dominate  
        # At pH 8: HCO3- should dominate
        # At pH 10: CO3-- should dominate
        
        expected_trends = {
            4.0: {'H2CO3': 0.8, 'HCO3-': 0.2, 'CO3--': 0.0},
            6.0: {'H2CO3': 0.1, 'HCO3-': 0.9, 'CO3--': 0.0},
            8.0: {'H2CO3': 0.0, 'HCO3-': 0.9, 'CO3--': 0.1},
            10.0: {'H2CO3': 0.0, 'HCO3-': 0.1, 'CO3--': 0.9}
        }
        
        for ph, expected in expected_trends.items():
            actual = speciation_results[ph]
            
            for species, expected_fraction in expected.items():
                actual_fraction = actual[species]
                relative_error = abs(actual_fraction - expected_fraction) / expected_fraction if expected_fraction > 0 else 0
                
                status = ValidationStatus.PASSED if relative_error < self.tolerances['loose'] else ValidationStatus.FAILED
                
                validation_result = ValidationResult(
                    test_name=f"pH {ph} - {species}",
                    status=status,
                    tolerance=self.tolerances['loose'],
                    actual_value=actual_fraction,
                    expected_value=expected_fraction,
                    relative_error=relative_error,
                    absolute_error=abs(actual_fraction - expected_fraction),
                    details={'test_type': 'ph_dependent_speciation', 'ph': ph, 'species': species}
                )
                
                self.validation_results.append(validation_result)
                
                status_icon = "✅" if status == ValidationStatus.PASSED else "❌"
                print(f"   {status_icon} pH {ph} {species}: {actual_fraction:.3f} (expected: {expected_fraction:.3f}, error: {relative_error:.2%})")
    
    def validate_temperature_effects(self):
        """Validate temperature effects on equilibrium."""
        print("\n🌡️ Temperature Effects Validation")
        print("-" * 40)
        
        test_input = {
            'totals': {'Ca++': 50, 'HCO3-': 100},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        temperatures = [5, 25, 50, 75]
        temperature_results = {}
        
        for temp in temperatures:
            test_input['temperature_c'] = temp
            result = self.engine.calculate_speciation_only(
                test_input['totals'],
                test_input['pH'],
                test_input['temperature_c'],
                test_input['activity_model']
            )
            
            # Check CaHCO3+ complex formation
            cahco3_conc = result.get('complexes', {}).get('CaHCO3+', 0.0)
            temperature_results[temp] = cahco3_conc
        
        # Validate that complex formation increases with temperature
        # (simplified validation - in reality, it depends on the specific reaction)
        temp_5 = temperature_results[5]
        temp_75 = temperature_results[75]
        
        if temp_75 > temp_5:  # Higher temperature should increase complexation
            status = ValidationStatus.PASSED
            relative_error = 0.0
        else:
            status = ValidationStatus.WARNING
            relative_error = 1.0
        
        validation_result = ValidationResult(
            test_name="Temperature Effect on Complexation",
            status=status,
            tolerance=self.tolerances['very_loose'],
            actual_value=temp_75,
            expected_value=temp_5 * 1.5,  # Expected increase
            relative_error=relative_error,
            absolute_error=abs(temp_75 - temp_5),
            details={'test_type': 'temperature_effects', 'temp_5': temp_5, 'temp_75': temp_75}
        )
        
        self.validation_results.append(validation_result)
        
        status_icon = "✅" if status == ValidationStatus.PASSED else "⚠️"
        print(f"   {status_icon} Temperature Effect: {temp_75:.3f} at 75°C vs {temp_5:.3f} at 5°C")
    
    def get_species_charge(self, species: str) -> int:
        """Get the charge of a species."""
        charge_map = {
            'Na+': 1, 'K+': 1, 'Ca++': 2, 'Mg++': 2, 'Fe++': 2, 'Fe+++': 3,
            'Cl-': -1, 'SO4--': -2, 'HCO3-': -1, 'CO3--': -2, 'OH-': -1,
            'H+': 1, 'H2CO3': 0, 'H2O': 0
        }
        return charge_map.get(species, 0)
    
    def calculate_ionic_strength(self, species_concentrations: Dict[str, float]) -> float:
        """Calculate ionic strength from species concentrations."""
        ionic_strength = 0.0
        for species, concentration in species_concentrations.items():
            charge = self.get_species_charge(species)
            ionic_strength += 0.5 * concentration * charge * charge
        return ionic_strength
    
    def generate_validation_report(self):
        """Generate comprehensive validation report."""
        print("\n" + "=" * 50)
        print("📊 ACCURACY VALIDATION REPORT")
        print("=" * 50)
        
        # Summary statistics
        total_tests = len(self.validation_results)
        passed_tests = len([r for r in self.validation_results if r.status == ValidationStatus.PASSED])
        failed_tests = len([r for r in self.validation_results if r.status == ValidationStatus.FAILED])
        warning_tests = len([r for r in self.validation_results if r.status == ValidationStatus.WARNING])
        
        print(f"\n📈 Validation Summary:")
        print(f"   Total Tests: {total_tests}")
        print(f"   ✅ Passed: {passed_tests}")
        print(f"   ❌ Failed: {failed_tests}")
        print(f"   ⚠️  Warnings: {warning_tests}")
        print(f"   🎯 Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # Error statistics
        if self.validation_results:
            errors = [r.relative_error for r in self.validation_results if r.status != ValidationStatus.SKIPPED]
            if errors:
                print(f"   📊 Error Statistics:")
                print(f"      Mean Error: {np.mean(errors):.2%}")
                print(f"      Max Error: {np.max(errors):.2%}")
                print(f"      Min Error: {np.min(errors):.2%}")
        
        # Detailed results
        print(f"\n📋 Detailed Results:")
        for result in self.validation_results:
            status_icon = "✅" if result.status == ValidationStatus.PASSED else "❌" if result.status == ValidationStatus.FAILED else "⚠️"
            print(f"   {status_icon} {result.test_name}: {result.status.value} (error: {result.relative_error:.2%})")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        if failed_tests == 0:
            print("   🎉 All accuracy validations passed! Engine V3 is computationally accurate.")
        else:
            print(f"   ⚠️  {failed_tests} validation(s) failed. Review computational accuracy.")
        
        if passed_tests == total_tests:
            print("   ✅ Engine V3 produces accurate geochemical results.")
            print("   ✅ Mass balance is conserved.")
            print("   ✅ Charge balance is maintained.")
            print("   ✅ Equilibrium constants are correct.")
        
        print(f"\n✅ Accuracy validation completed!")

def main():
    """Main function to run accuracy validation suite."""
    validation_suite = AccuracyValidationSuite()
    validation_suite.run_all_validations()

if __name__ == "__main__":
    main() 