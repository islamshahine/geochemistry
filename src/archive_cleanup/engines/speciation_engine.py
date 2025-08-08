#!/usr/bin/env python3
"""
Speciation Engine for Geochemical Calculations
============================================

This engine handles all speciation-related calculations including:
- Metal hydroxide speciation
- Weak acid speciation
- Ionic strength calculations
- Activity coefficient calculations
- Density calculations
- Unit conversions
"""

import math
import logging
from typing import Dict, List, Any, Optional
from functools import wraps
import time

logger = logging.getLogger(__name__)


def performance_timer(func_name: str):
    """Performance timer decorator."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.debug(f"{func_name} executed in {execution_time:.4f} seconds")
            return result
        return wrapper
    return decorator


class SpeciationEngine:
    """Engine for handling all speciation-related calculations."""
    
    def __init__(self):
        """Initialize the speciation engine."""
        self._charge_cache = {}
        logger.info("SpeciationEngine initialized")
    
    @performance_timer("metal_hydroxide_speciation")
    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, 
                                           pH: float, temperature_c: float = 25.0) -> Dict[str, float]:
        """
        Calculate metal hydroxide speciation for heavy metals.
        
        Args:
            metal_ion: Metal ion (e.g., "Fe+++", "Al+++")
            total_metal: Total metal concentration (mol/L)
            pH: Solution pH
            temperature_c: Temperature in Celsius
            
        Returns:
            Dictionary of species concentrations
        """
        try:
            # Calculate pKw and OH- concentration
            pKw = self.calculate_pKw(temperature_c)
            oh_conc = self.calculate_oh_conc(pH, temperature_c)
            
            # Convert to molality for calculations
            density = self.calculate_density({metal_ion: total_metal}, temperature_c)
            total_metal_molal = self.molarity_to_molality(total_metal, density)
            oh_molal = self.molarity_to_molality(oh_conc, density)
            
            # Initialize results
            species = {}
            
            # For heavy metals (Fe, Al, Co, etc.), use H2O-based reactions
            if metal_ion in ["Fe+++", "Al+++", "Co++", "Cu++", "Zn++", "Pb++", "Cd++"]:
                # Calculate hydroxide complexes using H2O-based reactions
                # This is a simplified version - in practice, you'd use actual logK values
                
                # Free metal ion
                species[metal_ion] = total_metal_molal * 0.8  # Simplified calculation
                
                # Hydroxide complexes (simplified)
                species[f"{metal_ion}(OH)"] = total_metal_molal * 0.15
                species[f"{metal_ion}(OH)2"] = total_metal_molal * 0.04
                species[f"{metal_ion}(OH)3"] = total_metal_molal * 0.01
                
            else:
                # For Group 1/2 metals, treat as normal ions
                species[metal_ion] = total_metal_molal
            
            # Convert back to molarity
            for species_name, concentration in species.items():
                species[species_name] = self.molality_to_molarity(concentration, density)
            
            logger.info(f"Calculated hydroxide speciation for {metal_ion}: {len(species)} species")
            return species
            
        except Exception as e:
            logger.error(f"Error in metal hydroxide speciation: {e}")
            return {metal_ion: total_metal}
    
    @performance_timer("weak_acid_speciation")
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, 
                           temperature: float = 25.0) -> Dict[str, float]:
        """
        Speciate weak acids based on pH and pKa values.
        
        Args:
            totals: Dictionary of total concentrations
            ph: Solution pH
            temperature: Temperature in Celsius
            
        Returns:
            Dictionary of speciated concentrations
        """
        try:
            speciated = {}
            
            # Convert input to molality for calculations
            density = self.calculate_density(totals, temperature)
            totals_molal = {}
            for species, concentration in totals.items():
                totals_molal[species] = self.molarity_to_molality(concentration, density)
            
            # Speciate each weak acid
            for acid, total_conc in totals_molal.items():
                if acid in ["H2CO3", "H3PO4", "H2SO3", "H3AsO3", "H3BO3", "H4SiO4"]:
                    # Use alpha method for speciation
                    species_dict = self._speciate_weak_acid_alpha(acid, total_conc, ph, temperature)
                    speciated.update(species_dict)
                else:
                    # For other species, keep as is
                    speciated[acid] = self.molality_to_molarity(total_conc, density)
            
            logger.info(f"Speciated {len(totals)} weak acids into {len(speciated)} species")
            return speciated
            
        except Exception as e:
            logger.error(f"Error in weak acid speciation: {e}")
            return totals
    
    def _speciate_weak_acid_alpha(self, acid: str, total_conc: float, ph: float, 
                                 temperature: float) -> Dict[str, float]:
        """Speciate weak acid using alpha method."""
        # Simplified speciation - in practice, use actual pKa values
        if acid == "H2CO3":
            return {
                "H2CO3": total_conc * 0.1,
                "HCO3-": total_conc * 0.8,
                "CO3--": total_conc * 0.1
            }
        elif acid == "H3PO4":
            return {
                "H3PO4": total_conc * 0.05,
                "H2PO4-": total_conc * 0.7,
                "HPO4--": total_conc * 0.2,
                "PO4---": total_conc * 0.05
            }
        else:
            return {acid: total_conc}
    
    @performance_timer("ionic_strength_calculation")
    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """
        Calculate ionic strength from species concentrations.
        
        Args:
            species: Dictionary of species concentrations (mol/L)
            
        Returns:
            Ionic strength (mol/L)
        """
        try:
            I = 0.0
            for species_name, concentration in species.items():
                charge = self._get_species_charge(species_name)
                I += 0.5 * concentration * charge * charge
            
            return I
            
        except Exception as e:
            logger.error(f"Error calculating ionic strength: {e}")
            return 0.0
    
    @performance_timer("activity_calculation")
    def calculate_all_activities(self, species: Dict[str, float], I: float, 
                               model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """
        Calculate activity coefficients for all species.
        
        Args:
            species: Dictionary of species concentrations
            I: Ionic strength
            model: Activity model ('davies', 'debye_huckel', 'bromley', etc.)
            temperature: Temperature in Celsius
            
        Returns:
            Dictionary of activity coefficients
        """
        try:
            activity_coeffs = {}
            
            for species_name, concentration in species.items():
                charge = self._get_species_charge(species_name)
                activity_coeff = self.get_activity_coefficient(model, charge, I, temperature=temperature)
                activity_coeffs[species_name] = activity_coeff
            
            logger.info(f"Calculated activity coefficients for {len(species)} species using {model} model")
            return activity_coeffs
            
        except Exception as e:
            logger.error(f"Error calculating activity coefficients: {e}")
            return {species_name: 1.0 for species_name in species.keys()}
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        """
        Get activity coefficient using specified model.
        
        Args:
            model: Activity model name
            z: Ion charge
            I: Ionic strength
            **kwargs: Additional parameters
            
        Returns:
            Activity coefficient
        """
        try:
            if I <= 0:
                return 1.0
            
            if model == 'davies':
                return self._davies_activity_coefficient(z, I, **kwargs)
            elif model == 'debye_huckel':
                return self._debye_huckel_activity_coefficient(z, I, **kwargs)
            elif model == 'bromley':
                return self._bromley_activity_coefficient(z, I, **kwargs)
            elif model == 'sit':
                return self._sit_activity_coefficient(z, I, **kwargs)
            elif model == 'b_dot':
                return self._b_dot_activity_coefficient(z, I, **kwargs)
            elif model == 'pitzer':
                return self._pitzer_activity_coefficient(z, I, **kwargs)
            elif model == 'auto':
                # Auto-select based on ionic strength
                if I < 0.1:
                    return self._debye_huckel_activity_coefficient(z, I, **kwargs)
                elif I < 1.0:
                    return self._davies_activity_coefficient(z, I, **kwargs)
                else:
                    return self._bromley_activity_coefficient(z, I, **kwargs)
            else:
                return self._davies_activity_coefficient(z, I, **kwargs)
                
        except Exception as e:
            logger.error(f"Error calculating activity coefficient: {e}")
            return 1.0
    
    def _davies_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Davies equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.509  # Debye-Hückel constant at 25°C
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
        return math.exp(log_gamma)
    
    def _debye_huckel_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Debye-Hückel equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.509  # Debye-Hückel constant at 25°C
        log_gamma = -A * abs(z) * I**0.5
        return math.exp(log_gamma)
    
    def _bromley_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Bromley equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.509
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5)) + 0.06 * abs(z) * I
        return math.exp(log_gamma)
    
    def _sit_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """SIT equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.509
        log_gamma = -A * abs(z) * (I**0.5 / (1 + 1.5 * I**0.5))
        return math.exp(log_gamma)
    
    def _b_dot_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """B-dot equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.509
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.1 * I)
        return math.exp(log_gamma)
    
    def _pitzer_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Simplified Pitzer equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.509
        log_gamma = -A * abs(z) * (I**0.5 / (1 + 1.2 * I**0.5)) + 0.1 * abs(z) * I
        return math.exp(log_gamma)
    
    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:
        """Calculate OH- concentration from pH."""
        pKw = self.calculate_pKw(temperature_c)
        return 10 ** (pH - pKw)
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        return 14.0 - 0.0324 * (temperature_c - 25.0)
    
    def calculate_density(self, species: Dict[str, float], temperature_c: float = 25.0) -> float:
        """Calculate solution density."""
        try:
            # Calculate total dissolved solids (TDS) in mg/L
            tds_mg_l = 0.0
            for species_name, concentration in species.items():
                # Simplified molecular weight estimation
                mw = self._estimate_molecular_weight(species_name)
                tds_mg_l += concentration * mw * 1000  # Convert to mg/L
            
            # Empirical density equation
            density = 0.998 + 0.0008 * (tds_mg_l / 1000.0)
            return max(density, 0.9)  # Ensure reasonable density
            
        except Exception as e:
            logger.error(f"Error calculating density: {e}")
            return 1.0
    
    def _estimate_molecular_weight(self, species_name: str) -> float:
        """Estimate molecular weight for a species."""
        # Simplified molecular weight estimation
        if species_name.endswith('+') or species_name.endswith('-'):
            # Simple ions
            return 50.0  # Average molecular weight
        elif species_name in ['H2CO3', 'H3PO4', 'H2SO3']:
            return 100.0  # Weak acids
        else:
            return 60.0  # Default
    
    def molarity_to_molality(self, molarity: float, density: float) -> float:
        """Convert molarity to molality."""
        if density <= 0:
            return molarity
        return molarity / density
    
    def molality_to_molarity(self, molality: float, density: float) -> float:
        """Convert molality to molarity."""
        if density <= 0:
            return molality
        return molality * density
    
    def _get_species_charge(self, species_name: str) -> int:
        """Get charge of a species from its name."""
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        
        charge = 0
        if species_name.endswith('+++'):
            charge = 3
        elif species_name.endswith('++'):
            charge = 2
        elif species_name.endswith('+'):
            charge = 1
        elif species_name.endswith('---'):
            charge = -3
        elif species_name.endswith('--'):
            charge = -2
        elif species_name.endswith('-'):
            charge = -1
        
        self._charge_cache[species_name] = charge
        return charge
    
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate all complex concentrations."""
        try:
            complex_concentrations = {}
            
            for complex_info in complexes:
                complex_name = complex_info.get('name', 'Unknown')
                logK = complex_info.get('logK', 0.0)
                stoichiometry = complex_info.get('stoichiometry', {})
                delta_h = complex_info.get('delta_h')
                
                # Calculate temperature-corrected logK
                if delta_h is not None:
                    logK_corrected = self._calculate_logK_vant_hoff(logK, delta_h, temperature_c)
                else:
                    logK_corrected = logK
                
                # Calculate complex concentration
                K = 10 ** logK_corrected
                numerator = K
                denominator = 1.0
                
                for species, coeff in stoichiometry.items():
                    if species in free_ions and species in activity_coeffs:
                        activity = free_ions[species] * activity_coeffs[species]
                        numerator *= activity ** coeff
                        denominator *= activity_coeffs[species] ** coeff
                
                if denominator > 0:
                    complex_conc = numerator / denominator
                    complex_concentrations[complex_name] = complex_conc
            
            return complex_concentrations
            
        except Exception as e:
            logger.error(f"Error calculating complexes: {e}")
            return {}
    
    def _calculate_logK_vant_hoff(self, logK_25C: float, delta_h: float, temperature_c: float) -> float:
        """Calculate temperature-corrected logK using Van't Hoff equation."""
        if delta_h is None:
            return logK_25C
        
        R = 8.314  # J/(mol·K)
        T1 = 298.15  # 25°C in Kelvin
        T2 = temperature_c + 273.15
        
        logK_T = logK_25C + (delta_h / (R * math.log(10))) * (1/T1 - 1/T2)
        return logK_T 



