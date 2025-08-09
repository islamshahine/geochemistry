#!/usr/bin/env python3
"""
Unified Enhanced Engine - Inherits from BaseEngine
=================================================

This is the refactored Enhanced Engine that inherits from BaseEngine to eliminate
code duplication while maintaining the exact same functionality and accuracy.
"""

import json
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import time
import math
import logging
from dataclasses import dataclass
from datetime import datetime

# Import the base engine
from base_engine import BaseEngine

# Global logging setup
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)

# Numba optimization (optional)
try:
    from numba import njit
    NUMBA_AVAILABLE = True
except ImportError:
    NUMBA_AVAILABLE = False


@dataclass
class EnhancedCalculationResult:
    """Enhanced data class for calculation results."""
    free_ions: Dict[str, float]
    complex_concentrations: Dict[str, float]
    precipitation_results: Dict[str, float]
    mass_balances: Dict[str, float]
    performance_metrics: Dict[str, Any]
    execution_time: float
    memory_usage_mb: float
    convergence: bool
    solver_used: str
    optimization_level: str
    error_count: int = 0


class EnhancedEngine(BaseEngine):
    """
    Unified Enhanced Engine - inherits all common methods from BaseEngine.
    
    This engine maintains the exact same functionality as the original enhanced engine
    but eliminates code duplication by inheriting from BaseEngine.
    """
    
    def __init__(self, database_path: Optional[str] = None):
        """Initialize the enhanced engine."""
        super().__init__()
        
        # Performance tracking
        self.calculation_history = []
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0
        }
        
        logging.info("Enhanced Engine initialized successfully")
    
    # ============================================================================
    # ENGINE-SPECIFIC IMPLEMENTATIONS (2 abstract methods remaining)
    # ============================================================================
    
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate all complex concentrations (optimized with caching)."""
        # Cache reactant indices and stoichiometries for each complex
        if not hasattr(self, '_complex_cache'):
            self._complex_cache = {}
        complex_results = {}
        
        # Calculate ionic strength for complex activity coefficients
        I = self.calculate_ionic_strength(free_ions)
        
        for complex_info in complexes:
            if 'reactants' not in complex_info or 'product' not in complex_info:
                continue
            try:
                product = complex_info['product']
                reactants = complex_info['reactants']
                
                # FIXED: Skip identity complexes (product == reactant) and self-complexes
                # Also skip complexes where product is the only reactant (self-complexes)
                if product in reactants or (len(reactants) == 1 and product in list(reactants.keys())):
                    continue
                    
                logK_25C = complex_info.get('logK', 0.0)
                delta_h = complex_info.get('delta_h', None)
                
                # Apply temperature correction if delta_h is available
                if delta_h is not None:
                    logK = self.calculate_logK_vant_hoff(logK_25C, delta_h, temperature_c)
                else:
                    logK = logK_25C
                    
                # Cache reactant names and stoichiometries
                cache_key = product
                if cache_key not in self._complex_cache:
                    self._complex_cache[cache_key] = list(reactants.items())
                reactant_list = self._complex_cache[cache_key]
                
                # Check if all reactants are present
                all_present = True
                for reactant, _ in reactant_list:
                    if reactant not in free_ions or free_ions[reactant] <= 0:
                        all_present = False
                        break
                if not all_present:
                    continue
                
                # Calculate complex concentration using activities (correct approach)
                # K = [complex] / ([reactant₁]^a × [reactant₂]^b × ...)
                # So [complex] = K × ([reactant₁]^a × [reactant₂]^b × ...)
                complex_conc = 10 ** logK
                for reactant, stoichiometry in reactant_list:
                    free_ion_conc = free_ions.get(reactant, 0.0)
                    try:
                        # Use concentration (not activity) in the equilibrium calculation
                        complex_conc *= (free_ion_conc ** stoichiometry)
                    except Exception:
                        continue
                if complex_conc > 1e-18:
                    # Calculate activity coefficient for the complex
                    complex_charge = self._get_species_charge(product)
                    if complex_charge is not None:
                        # Use the same activity model as free ions
                        complex_gamma = self.get_activity_coefficient('auto', complex_charge, I)
                    else:
                        complex_gamma = 1.0  # Neutral species
                    complex_results[product] = complex_conc
            except Exception:
                continue
        return complex_results
    
    def calculate_precipitation(self, free_ions, activity_coeffs, solids, temperature_c=25.0):
        """Calculate solid precipitation with temperature corrections."""
        precipitation_results = {}
        
        for solid_data in solids:
            # Use simple logic like Working engine
            solid_name = solid_data.get('product', '')
            reactants = solid_data.get('reactants', {})
            logK = solid_data.get('logK_25C', 0.0)
            delta_h = solid_data.get('delta_h_kjmol', 0.0)
            
            # Temperature correction
            logK_corrected = self.calculate_logK_vant_hoff(logK, delta_h, temperature_c)
            Ksp = 10 ** logK_corrected
            
            # Calculate IAP (Ion Activity Product)
            iap = 1.0
            for reactant, stoichiometry in reactants.items():
                if reactant == 'H2O':
                    # H2O activity is assumed to be 1.0 (pure water)
                    iap *= 1.0 ** stoichiometry
                elif reactant in free_ions and reactant in activity_coeffs:
                    activity = free_ions[reactant] * activity_coeffs[reactant]
                    iap *= activity ** stoichiometry
                else:
                    iap = 0.0
                    break
            
            if iap > 0:
                saturation_index = math.log10(iap / Ksp) if Ksp > 0 else -999.0
            else:
                saturation_index = -999.0
            
            # Determine status (use Working engine logic for consistency)
            if saturation_index > 0.1:
                status = "saturated"
            elif saturation_index < -0.1:
                status = "undersaturated"
            else:
                status = "near_saturation"
            
            precipitation_results[solid_name] = {
                'saturated': saturation_index >= 0,
                'iap': iap,
                'ksp': Ksp,
                'saturation_index': saturation_index,
                'status': status,
                'formula': solid_data.get('formula', ''),
                'reactants': reactants,
                'logK_25C': logK
            }
        
        # Calculate estimated precipitation amounts for saturated minerals
        estimated_amounts = self.calculate_estimated_precipitation_amounts(
            precipitation_results, free_ions, activity_coeffs, temperature_c
        )
        
        # Add estimated amounts to precipitation results
        for solid_name, amount in estimated_amounts.items():
            if solid_name in precipitation_results:
                precipitation_results[solid_name]['estimated_amount_mg_l'] = amount
        
        return precipitation_results
    
    # ============================================================================
    # ENHANCED ENGINE SPECIFIC METHODS (Unique to Enhanced Engine)
    # ============================================================================
    
    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        """Calculate metal hydroxide speciation - Enhanced Engine uses base implementation."""
        # Use the base engine implementation
        return super().calculate_metal_hydroxide_speciation(metal_ion, total_metal, pH, temperature_c)
    
    def calculate_estimated_precipitation_amounts(self, precipitation_results, free_ions, activity_coeffs, temperature_c=25.0):
        """
        Calculate estimated precipitation amounts for saturated minerals at fixed pH.
        This is a separate calculation that shows what would precipitate without affecting mass balance.
        
        TODO: This is a simplified estimation. A more sophisticated precipitation model 
        will be implemented later for precipitation/softening/settling calculations.
        """
        estimated_amounts = {}
        
        for solid_name, solid_data in precipitation_results.items():
            if not solid_data.get('saturated', False):
                # Only calculate for saturated minerals
                estimated_amounts[solid_name] = 0.0
                continue
            
            # Get the stoichiometry from the solid data
            reactants = solid_data.get('reactants', {})
            if not reactants:
                estimated_amounts[solid_name] = 0.0
                continue
            
            # Calculate how much would precipitate based on the limiting ion
            # For a mineral like CaCO3: Ca++ + CO3-- -> CaCO3
            # We need to find which ion is limiting the precipitation
            
            limiting_amount = float('inf')
            limiting_ion = None
            
            for ion, stoichiometry in reactants.items():
                if ion == 'H2O':
                    continue
                
                if ion in free_ions:
                    # Convert from molality to molarity for amount calculation
                    ion_concentration = free_ions[ion]  # molality
                    
                    # Calculate how much of this ion could be used for precipitation
                    # For stoichiometry > 1, we need more of this ion
                    available_amount = ion_concentration / stoichiometry
                    
                    if available_amount < limiting_amount:
                        limiting_amount = available_amount
                        limiting_ion = ion
                else:
                    # Ion not present, no precipitation possible
                    limiting_amount = 0.0
                    limiting_ion = ion
                    break
            
            if limiting_amount == float('inf') or limiting_amount <= 0:
                estimated_amounts[solid_name] = 0.0
            else:
                # Convert to mg/L for display (approximate)
                # This is a simplified conversion - in practice, you'd use the actual molecular weight
                molecular_weight = self._estimate_molecular_weight(solid_name, reactants)
                amount_mg_l = limiting_amount * molecular_weight * 1000  # mg/L
                
                estimated_amounts[solid_name] = amount_mg_l
        
        return estimated_amounts
    
    def _estimate_molecular_weight(self, solid_name, reactants):
        """Estimate molecular weight of a solid based on its reactants."""
        # Common molecular weights (g/mol)
        atomic_weights = {
            'Ca': 40.08, 'Mg': 24.31, 'Fe': 55.85, 'Al': 26.98,
            'Na': 22.99, 'K': 39.10, 'CO3': 60.01, 'SO4': 96.06,
            'OH': 17.01, 'Cl': 35.45, 'NO3': 62.00, 'PO4': 94.97,
            'SiO4': 92.08, 'H2O': 18.02
        }
        
        # Calculate molecular weight from reactants
        total_weight = 0.0
        for ion, stoichiometry in reactants.items():
            if ion == 'H2O':
                total_weight += atomic_weights.get('H2O', 18.02) * stoichiometry
            else:
                # Extract element from ion (e.g., 'Ca++' -> 'Ca', 'CO3--' -> 'CO3')
                element = ''.join(c for c in ion if c.isalpha())
                total_weight += atomic_weights.get(element, 50.0) * stoichiometry
        
        return total_weight if total_weight > 0 else 100.0  # Default fallback
    
    def calculate_logK_vant_hoff(self, logK_25C, delta_h_kjmol, temperature_c):
        """Calculate temperature-adjusted logK using Van't Hoff equation."""
        R = 8.314  # J/mol/K
        T_ref = 298.15  # 25°C in Kelvin
        T = temperature_c + 273.15
        
        delta_h_jmol = delta_h_kjmol * 1000
        logK_T = logK_25C - (delta_h_jmol / (2.303 * R)) * (1/T - 1/T_ref)
        
        return logK_T
    
    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:
        """Calculate hydroxide concentration in molality."""
        pKw = self.calculate_pKw(temperature_c)
        return 10 ** (pH - pKw)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics - Enhanced Engine specific method."""
        return self.performance_stats
    
    def get_calculation_history(self) -> List[Dict[str, Any]]:
        """Get calculation history - Enhanced Engine specific method."""
        return self.calculation_history
    
    def clear_performance_data(self):
        """Clear performance data - Enhanced Engine specific method."""
        self.calculation_history = []
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0
        }
    
    def phreeqc_matched_speciation_solver(self, all_species_totals, pH, temperature=25.0, 
                                        activity_model='davies', **kwargs):
        """PHREEQC-matched speciation solver with hydroxide speciation."""
        
        # Step 1: Speciate weak acids first (e.g., HCO3- → H2CO3, HCO3-, CO3--)
        print(f"🔧 SOLVER DEBUG: Step 1 - Weak acid speciation")
        speciated_totals = self.speciate_weak_acids(all_species_totals, pH, temperature)
        print(f"🔧 SOLVER DEBUG: After weak acid speciation: {list(speciated_totals.keys())}")
        
        # Convert input from molarity to molality
        density = self.calculate_density(speciated_totals, temperature)
        all_species_molality = {}
        for species, conc in speciated_totals.items():
            all_species_molality[species] = self.molarity_to_molality(conc, density)
        
        # Add pH-dependent species (H+ and OH-) for proper hydroxide complexation
        H_conc = 10**(-pH)
        pKw = self.calculate_pKw(temperature)
        OH_conc = 10**(-(pKw - pH))
        
        # Add H+ and OH- to the system for pH dependence
        all_species_molality['H+'] = H_conc
        all_species_molality['OH-'] = OH_conc
        
        # Calculate conductivity using all_species_molality (after weak acid speciation, before complexation)
        conductivity_result = self.calculate_conductivity(
            all_species_molality, 
            temperature=temperature,
            model='phreeqc',
            activity_coefficients=None,  # Will be calculated later
            pH=pH
        )
        
        # Use the mass-conserving solver approach
        print(f"🔧 SOLVER DEBUG: Using mass-conserving iterative approach")
        print(f"🔧 SOLVER DEBUG: Target totals = {all_species_totals}")
        
        # Initialize free concentrations as totals (but with small adjustment to allow complexation)
        free_concs = {species: all_species_molality[species] * 0.95 for species in all_species_molality}
        
        # Iterative solution with mass conservation
        max_iterations = 50
        tolerance = 1e-12
        
        for iteration in range(max_iterations):
            old_free_concs = free_concs.copy()
            
            # Calculate complex formation
            I = self.calculate_ionic_strength(free_concs)
            activities = self.calculate_all_activities(free_concs, I, model=activity_model, temperature=temperature)
            complex_concs = self.calculate_all_complexes(free_concs, activities, self.complexes)
            
            # Debug: Check what complexes are being formed
            if iteration < 2:
                print(f"  DEBUG: Ionic strength = {I:.6f}")
                print(f"  DEBUG: Complexes found: {list(complex_concs.keys())}")
                for complex_name, conc in complex_concs.items():
                    # Handle both tuple and single value formats
                    if isinstance(conc, tuple):
                        conc_value = conc[0] if len(conc) > 0 else 0.0
                    else:
                        conc_value = conc
                        
                    if conc_value is not None and conc_value > 1e-10:
                        print(f"    {complex_name}: {conc_value:.6e}")
            
            # Calculate total consumption of each species
            consumption = {species: 0.0 for species in all_species_molality}
            for complex_info in self.complexes:
                if 'reactants' not in complex_info or 'product' not in complex_info:
                    continue
                    
                product = complex_info['product']
                reactants = complex_info['reactants']
                
                # Skip identity complexes and self-complexes
                if product in reactants or (len(reactants) == 1 and product in list(reactants.keys())):
                    continue
                
                if product in complex_concs:
                    complex_conc = complex_concs[product]
                    # Ensure complex_conc is a valid number
                    if complex_conc is None or np.isnan(complex_conc) or np.isinf(complex_conc):
                        complex_conc = 0.0
                        
                    for reactant, stoichiometry in reactants.items():
                        if reactant in consumption and stoichiometry > 0:
                            consumption[reactant] += complex_conc * stoichiometry
            
            # Update free concentrations with mass conservation
            converged = True
            for species in all_species_molality:
                total = all_species_molality[species]
                consumed = consumption[species]
                new_free = total - consumed
                
                # Ensure non-negative concentrations
                new_free = max(0.0, new_free)
                
                # Check convergence
                if abs(new_free - free_concs[species]) > tolerance:
                    converged = False
                
                free_concs[species] = new_free
            
            if iteration < 3:
                print(f"  Iteration {iteration + 1}: Ca++ free = {free_concs.get('Ca++', 0):.6f}, Mg++ free = {free_concs.get('Mg++', 0):.6f}")
            
            if converged:
                print(f"🔧 SOLVER DEBUG: Converged after {iteration + 1} iterations")
                break
        
        # Convert results back to molarity for output
        speciation = {}
        for species, molality in free_concs.items():
            speciation[species] = self.molality_to_molarity(molality, density)
        
        # Calculate activity coefficients for output
        I = self.calculate_ionic_strength(speciation)
        activity_coeffs = self.calculate_all_activities(speciation, I, activity_model, temperature)
        
        # Calculate complexes for output
        complexes = self.calculate_all_complexes(speciation, activity_coeffs, self.complexes, temperature)
        
        # Calculate hydroxide speciation for ALL positively charged metals (for reporting only)
        hydroxide_species_report = {}
        for species_name, total in all_species_totals.items():
            # Check if this is a metal with positive charge using proper charge detection
            charge = self._get_species_charge(species_name)
            if charge is not None and charge > 0 and hasattr(self, 'calculate_metal_hydroxide_speciation'):
                # Use the current free concentration for hydroxide speciation (not total)
                current_free = speciation.get(species_name, total)
                hydroxide_species = self.calculate_metal_hydroxide_speciation(
                    species_name, current_free, pH, temperature
                )
                hydroxide_species_report[species_name] = hydroxide_species
                
                # NOTE: Do NOT replace the free concentration with hydroxide speciation
                # This would interfere with precipitation calculations
                # Keep the original speciation for precipitation calculations
        
        # Calculate precipitation
        precip = self.calculate_precipitation(speciation, activity_coeffs, self.solids, temperature)
        
        # Calculate weak acid speciation for output
        weak_acid_speciation = self.speciate_weak_acids(all_species_totals, pH, temperature)
        
        # Calculate conductivity using final speciation after complexation
        # This includes all species: original ions + charged complexes + neutral complexes
        final_speciation = speciation.copy()
        
        # Add charged complexes to speciation for conductivity calculation
        for complex_name, complex_concentration in complexes.items():
            if complex_concentration > 0:  # Only complexes with concentration > 0
                # Get charge for this complex
                charge = self._get_species_charge(complex_name)
                if charge is not None and charge != 0:  # Only charged complexes contribute to conductivity
                    final_speciation[complex_name] = complex_concentration
        
        conductivity_result = self.calculate_conductivity(
            final_speciation,
            temperature=temperature,
            model='phreeqc',
            activity_coefficients=activity_coeffs,  # Use calculated activity coefficients
            pH=pH
        )
        
        # Return in the same format as Working Engine (tuple) with density and weak_acid_speciation
        # Also include activity coefficients for consistency with GUI expectations
        # Include conductivity result calculated from all_species_molality (after weak acid speciation, before complexation)
        return speciation, complexes, precip, hydroxide_species_report, density, weak_acid_speciation, activity_coeffs, conductivity_result 
        return speciation, complexes, precip, hydroxide_species_report, density, weak_acid_speciation, activity_coeffs


# ============================================================================
# STANDALONE FUNCTIONS (from original enhanced engine)
# ============================================================================

def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, temperature=25.0, 
                                    activity_model='davies', **kwargs):
    """
    PHREEQC-matched speciation solver - Enhanced Engine implementation.
    
    This function maintains the exact same interface and behavior as the original
    enhanced engine's solver function.
    """
    # Step 1: Speciate weak acids first (e.g., HCO3- → H2CO3, HCO3-, CO3--)
    print(f"🔧 SOLVER DEBUG: Step 1 - Weak acid speciation")
    speciated_totals = engine.speciate_weak_acids(all_species_totals, pH, temperature)
    print(f"🔧 SOLVER DEBUG: After weak acid speciation: {list(speciated_totals.keys())}")
    
    # Convert input from molarity to molality
    density = engine.calculate_density(speciated_totals, temperature)
    all_species_molality = {}
    for species, conc in speciated_totals.items():
        all_species_molality[species] = engine.molarity_to_molality(conc, density)
    
    # Add pH-dependent species (H+ and OH-) for proper hydroxide complexation
    H_conc = 10**(-pH)
    pKw = engine.calculate_pKw(temperature)
    OH_conc = 10**(-(pKw - pH))
    
    # Add H+ and OH- to the system for pH dependence
    all_species_molality['H+'] = H_conc
    all_species_molality['OH-'] = OH_conc
    
    # Use the mass-conserving solver approach
    print(f"🔧 SOLVER DEBUG: Using mass-conserving iterative approach")
    print(f"🔧 SOLVER DEBUG: Target totals = {all_species_totals}")
    
    # Initialize free concentrations as totals (but with small adjustment to allow complexation)
    free_concs = {species: all_species_molality[species] * 0.95 for species in all_species_molality}
    
    # Iterative solution with mass conservation
    max_iterations = 50
    tolerance = 1e-12
    
    for iteration in range(max_iterations):
        old_free_concs = free_concs.copy()
        
        # Calculate complex formation
        I = engine.calculate_ionic_strength(free_concs)
        activities = engine.calculate_all_activities(free_concs, I, model=activity_model, temperature=temperature)
        complex_concs = engine.calculate_all_complexes(free_concs, activities, engine.complexes)
        
        # Debug: Check what complexes are being formed
        if iteration < 2:
            print(f"  DEBUG: Ionic strength = {I:.6f}")
            print(f"  DEBUG: Complexes found: {list(complex_concs.keys())}")
            for complex_name, conc in complex_concs.items():
                # Handle both tuple and single value formats
                if isinstance(conc, tuple):
                    conc_value = conc[0] if len(conc) > 0 else 0.0
                else:
                    conc_value = conc
                    
                if conc_value is not None and conc_value > 1e-10:
                    print(f"    {complex_name}: {conc_value:.6e}")
        
        # Calculate total consumption of each species
        consumption = {species: 0.0 for species in all_species_molality}
        for complex_info in engine.complexes:
            if 'reactants' not in complex_info or 'product' not in complex_info:
                continue
                
            product = complex_info['product']
            reactants = complex_info['reactants']
            
            # Skip identity complexes and self-complexes
            if product in reactants or (len(reactants) == 1 and product in list(reactants.keys())):
                continue
            
            if product in complex_concs:
                complex_conc = complex_concs[product]
                # Ensure complex_conc is a valid number
                if complex_conc is None or np.isnan(complex_conc) or np.isinf(complex_conc):
                    complex_conc = 0.0
                    
                for reactant, stoichiometry in reactants.items():
                    if reactant in consumption and stoichiometry > 0:
                        consumption[reactant] += complex_conc * stoichiometry
        
        # Update free concentrations with mass conservation
        converged = True
        for species in all_species_molality:
            total = all_species_molality[species]
            consumed = consumption[species]
            new_free = total - consumed
            
            # Ensure non-negative concentrations
            new_free = max(0.0, new_free)
            
            # Check convergence
            if abs(new_free - free_concs[species]) > tolerance:
                converged = False
            
            free_concs[species] = new_free
        
        if iteration < 3:
            print(f"  Iteration {iteration + 1}: Ca++ free = {free_concs.get('Ca++', 0):.6f}, Mg++ free = {free_concs.get('Mg++', 0):.6f}")
        
        if converged:
            print(f"🔧 SOLVER DEBUG: Converged after {iteration + 1} iterations")
            break
    
    # Convert results back to molarity for output
    speciation = {}
    for species, molality in free_concs.items():
        speciation[species] = engine.molality_to_molarity(molality, density)
    
    # Calculate activity coefficients for output
    I = engine.calculate_ionic_strength(speciation)
    activity_coeffs = engine.calculate_all_activities(speciation, I, activity_model, temperature)
    
    # Calculate complexes for output
    complexes = engine.calculate_all_complexes(speciation, activity_coeffs, engine.complexes, temperature)
    
    # Calculate hydroxide speciation for ALL positively charged metals with improved integration
    hydroxide_species_report = {}
    for species_name, total in all_species_totals.items():
        # Check if this is a metal with positive charge using proper charge detection
        charge = engine._get_species_charge(species_name)
        if charge is not None and charge > 0 and hasattr(engine, 'calculate_metal_hydroxide_speciation'):
            # Use the current free concentration for hydroxide speciation (not total)
            current_free = speciation.get(species_name, total)
            hydroxide_species = engine.calculate_metal_hydroxide_speciation(
                species_name, current_free, pH, temperature
            )
            hydroxide_species_report[species_name] = hydroxide_species
            
            # IMPORTANT: Use the residual free concentration from hydroxide speciation
            # The hydroxide speciation method returns the correct free concentration
            if species_name in hydroxide_species:
                # Replace the free concentration with the residual from hydroxide speciation
                speciation[species_name] = hydroxide_species[species_name]
    
    # Calculate precipitation
    precip = engine.calculate_precipitation(speciation, activity_coeffs, engine.solids, temperature)
    
    # Calculate weak acid speciation for output
    weak_acid_speciation = engine.speciate_weak_acids(all_species_totals, pH, temperature)
    
    # Return in the same format as Working Engine (tuple) with density and weak_acid_speciation
    # Also include activity coefficients for consistency with GUI expectations
    return speciation, complexes, precip, hydroxide_species_report, density, weak_acid_speciation, activity_coeffs 