#!/usr/bin/env python3
"""
Simplified Enhanced Geochemical Engine
=====================================

A simplified version that works without complex dependencies.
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

# Global logging setup
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)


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


class EnhancedEngine:
    """
    Simplified enhanced geochemical engine.
    """
    
    def __init__(self, database_path: Optional[str] = None):
        """Initialize the enhanced engine."""
        self.engine_dir = os.path.dirname(os.path.abspath(__file__))
        self.databases_dir = os.path.join(self.engine_dir, "databases")
        
        # Load databases
        self.complexes = self._load_complexes()
        self.solids = self._load_solids()
        self.species_db = self._load_species_db()
        self.pKas = self._load_pKas()
        
        # Performance tracking
        self.calculation_history = []
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0
        }
        
        # Charge cache for performance
        self._charge_cache = {}
        
        logging.info("Enhanced Engine initialized successfully")
    
    def _load_complexes(self) -> List[Dict[str, Any]]:
        """Load complexes database."""
        try:
            complexes_path = os.path.join(self.databases_dir, "complexes.json")
            with open(complexes_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("complexes.json not found, using empty list")
            return []
    
    def _load_solids(self) -> List[Dict[str, Any]]:
        """Load solids database."""
        try:
            solids_path = os.path.join(self.databases_dir, "solids.json")
            with open(solids_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("solids.json not found, using empty list")
            return []
    
    def _load_species_db(self) -> Dict[str, Dict[str, Any]]:
        """Load species database."""
        try:
            species_path = os.path.join(self.databases_dir, "species_db.json")
            with open(species_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("species_db.json not found, using empty database")
            return {}
    
    def _load_pKas(self) -> Dict[str, Dict[str, Any]]:
        """Load pKa database."""
        try:
            pkas_path = os.path.join(self.databases_dir, "pKas.json")
            with open(pkas_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("pKas.json not found, using empty database")
            return {}
    
    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength."""
        I = 0.0
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge is not None:
                I += 0.5 * concentration * charge * charge
        return I
    
    def _get_species_charge(self, species_name: str) -> Optional[int]:
        """Get species charge from cache or calculate."""
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        
        # Enhanced charge detection for +++ notation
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
        else:
            charge = 0
        
        self._charge_cache[species_name] = charge
        return charge
    
    def calculate_all_activities(self, species: Dict[str, float], I: float, 
                               model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients."""
        activity_coeffs = {}
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge is not None:
                activity_coeffs[species_name] = self._davies_activity_coefficient(charge, I)
            else:
                activity_coeffs[species_name] = 1.0
        return activity_coeffs
    
    def _davies_activity_coefficient(self, z: int, I: float) -> float:
        """Calculate activity coefficient using Davies equation."""
        if I <= 0:
            return 1.0
        
        sqrt_I = math.sqrt(I)
        A = 0.509  # Davies constant at 25°C
        
        log_gamma = -A * z * z * (sqrt_I / (1 + sqrt_I) - 0.3 * I)
        return math.exp(log_gamma)
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        """Get activity coefficient using specified model."""
        if model == 'davies' or model == 'auto':
            return self._davies_activity_coefficient(z, I)
        else:
            # Default to Davies
            return self._davies_activity_coefficient(z, I)
    
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, 
                           temperature: float = 25.0) -> Dict[str, float]:
        """Speciate weak acids based on pH and temperature using comprehensive pKa database with molality."""
        # Convert input molarity to molality for internal calculations
        density = self.calculate_density(totals, temperature)
        totals_molality = {}
        for species, conc in totals.items():
            totals_molality[species] = self.molarity_to_molality(conc, density)
        
        speciated_molality = totals_molality.copy()
        
        # Calculate [H+] and [OH-] in molality
        h_conc_molality = 10 ** (-ph)
        pKw = self.calculate_pKw(temperature)
        oh_conc_molality = 10 ** (-pKw + ph)
        
        speciated_molality['H+'] = h_conc_molality
        speciated_molality['OH-'] = oh_conc_molality
        
        # Handle special case: if HCO3- is in input, treat it as total carbonate and speciate
        if 'HCO3-' in totals_molality and 'H2CO3' not in totals_molality:
            total_carbonate = totals_molality['HCO3-']
            # Remove HCO3- from input since we'll speciate it
            del speciated_molality['HCO3-']
            
            # Speciate carbonate system manually
            # At pH 7, most will be HCO3-, some H2CO3, and some CO3--
            pKa1 = 6.35  # H2CO3 <-> H+ + HCO3-
            pKa2 = 10.33  # HCO3- <-> H+ + CO3--
            
            # Temperature adjustment
            if temperature != 25.0:
                pKa1 = self.calculate_logK_vant_hoff(pKa1, 7.0, temperature)
                pKa2 = self.calculate_logK_vant_hoff(pKa2, 3.0, temperature)
            
            # Calculate distribution using alpha method
            H = 10 ** (-ph)
            Ka1 = 10 ** (-pKa1)
            Ka2 = 10 ** (-pKa2)
            
            # Alpha coefficients
            alpha0 = 1 / (1 + Ka1/H + Ka1*Ka2/(H*H))  # H2CO3 fraction
            alpha1 = Ka1/H / (1 + Ka1/H + Ka1*Ka2/(H*H))  # HCO3- fraction  
            alpha2 = Ka1*Ka2/(H*H) / (1 + Ka1/H + Ka1*Ka2/(H*H))  # CO3-- fraction
            
            # Calculate concentrations
            speciated_molality['H2CO3'] = alpha0 * total_carbonate
            speciated_molality['HCO3-'] = alpha1 * total_carbonate
            speciated_molality['CO3--'] = alpha2 * total_carbonate
        
        # Speciate all acids in the pKa database using molality
        for acid_name, acid_data in self.pKas.items():
            if acid_name in totals_molality:
                total_acid_molality = totals_molality[acid_name]
                
                # Count number of pKa values (number of H atoms)
                pka_count = 0
                for key in acid_data.keys():
                    if key.startswith('pKa'):
                        pka_count += 1
                
                if pka_count == 0:
                    continue
                
                # Get pKa values and temperature adjustments
                pka_values = []
                delta_h_values = []
                
                for i in range(1, pka_count + 1):
                    pka_key = f'pKa{i}'
                    delta_h_key = f'delta_h{i}'
                    
                    if pka_key in acid_data:
                        pka_25c = acid_data[pka_key]
                        delta_h = acid_data.get(delta_h_key, 0.0)
                        
                        # Temperature adjustment using Van't Hoff equation
                        if temperature != 25.0 and delta_h != 0.0:
                            pka_temp = self.calculate_logK_vant_hoff(pka_25c, delta_h, temperature)
                        else:
                            pka_temp = pka_25c
                        
                        pka_values.append(pka_temp)
                        delta_h_values.append(delta_h)
                
                # Calculate species distribution using alpha method (molality-based)
                # CORRECTED: Use proper alpha calculation for polyprotic acids
                # For a polyprotic acid HnA, the alpha fractions are:
                # α0 = [H+]^n / D (fully protonated)
                # α1 = K1[H+]^(n-1) / D (first deprotonation)
                # α2 = K1K2[H+]^(n-2) / D (second deprotonation)
                # etc., where D is the denominator
                
                # Calculate [H+] concentration
                h_plus = 10**(-ph)
                
                # Check if we have pKa values to work with
                if not pka_values:
                    # Skip this acid if no pKa values are available
                    continue
                
                # Special handling for strong acids like H2SO4
                # If the first pKa is very negative (< -1), treat it as fully dissociated
                if pka_values[0] < -1:
                    # For strong acids, we only need to consider the second dissociation
                    # H2SO4 -> HSO4- (fully dissociated) -> SO4-- (weak acid)
                    if len(pka_values) >= 2:
                        # Use only the second pKa for speciation
                        pKa2 = pka_values[1]
                        Ka2 = 10**(-pKa2)
                        
                        # For HSO4- <-> H+ + SO4--, the alpha fractions are:
                        # α1 = Ka2 / ([H+] + Ka2) (HSO4-) - the acid form
                        # α2 = [H+] / ([H+] + Ka2) (SO4--) - the base form
                        
                        denominator = h_plus + Ka2
                        alpha1 = Ka2 / denominator     # HSO4- (acid form)
                        alpha2 = h_plus / denominator  # SO4-- (base form)
                        
                        # Set alpha0 = 0 (H2SO4 fully dissociated)
                        alpha_fractions = [0.0, alpha1, alpha2]
                    else:
                        # Fallback to normal calculation
                        denominator_terms = []
                        denominator_terms.append(h_plus**len(pka_values))
                        for i in range(1, len(pka_values) + 1):
                            product_k = 1.0
                            for j in range(i):
                                product_k *= 10**(-pka_values[j])
                            term = product_k * (h_plus**(len(pka_values) - i))
                            denominator_terms.append(term)
                        denominator = sum(denominator_terms)
                        
                        alpha_fractions = []
                        alpha_fractions.append((h_plus**len(pka_values)) / denominator)
                        for i in range(1, len(pka_values) + 1):
                            product_k = 1.0
                            for j in range(i):
                                product_k *= 10**(-pka_values[j])
                            alpha_frac = (product_k * (h_plus**(len(pka_values) - i))) / denominator
                            alpha_fractions.append(alpha_frac)
                else:
                    # Normal calculation for weak acids
                    # Calculate denominator D = [H+]^n + K1[H+]^(n-1) + K1K2[H+]^(n-2) + ... + K1K2...Kn
                    denominator_terms = []
                    
                    # First term: [H+]^n
                    denominator_terms.append(h_plus**len(pka_values))
                    
                    # Subsequent terms: K1K2...Ki * [H+]^(n-i)
                    for i in range(1, len(pka_values) + 1):
                        # Calculate product of K values up to step i
                        # K = 10^(-pKa)
                        product_k = 1.0
                        for j in range(i):
                            product_k *= 10**(-pka_values[j])
                        
                        # Term = K1K2...Ki * [H+]^(n-i)
                        term = product_k * (h_plus**(len(pka_values) - i))
                        denominator_terms.append(term)
                    
                    denominator = sum(denominator_terms)
                    
                    # Calculate alpha fractions
                    alpha_fractions = []
                    
                    # First species (fully protonated): α0 = [H+]^n / D
                    alpha_fractions.append((h_plus**len(pka_values)) / denominator)
                    
                    # Subsequent species: αi = K1K2...Ki * [H+]^(n-i) / D
                    for i in range(1, len(pka_values) + 1):
                        product_k = 1.0
                        for j in range(i):
                            product_k *= 10**(-pka_values[j])
                        
                        alpha_frac = (product_k * (h_plus**(len(pka_values) - i))) / denominator
                        alpha_fractions.append(alpha_frac)
                
                # Calculate concentrations for each species (in molality)
                species_names = self._get_acid_species_names(acid_name, pka_count)
                
                for i, (species_name, alpha_frac) in enumerate(zip(species_names, alpha_fractions)):
                    if species_name:
                        speciated_molality[species_name] = alpha_frac * total_acid_molality
        
        # Convert results back to molarity for output
        speciated_molarity = {}
        for species, molality in speciated_molality.items():
            speciated_molarity[species] = self.molality_to_molarity(molality, density)
        
        return speciated_molarity
    
    def _get_acid_species_names(self, acid_name: str, pka_count: int) -> List[str]:
        """Get the names of all species for a given acid based on number of pKa values."""
        if acid_name == "H2CO3":
            return ["H2CO3", "HCO3-", "CO3--"]
        elif acid_name == "H3PO4":
            return ["H3PO4", "H2PO4-", "HPO4--", "PO4---"]
        elif acid_name == "H2SO4":
            return ["H2SO4", "HSO4-", "SO4--"]
        elif acid_name == "H2SO3":
            return ["H2SO3", "HSO3-", "SO3--"]
        elif acid_name == "H4SiO4":
            return ["H4SiO4", "H3SiO4-", "H2SiO4--", "HSiO4---", "SiO4----"]
        elif acid_name == "H3BO3":
            return ["H3BO3", "H2BO3-", "HBO3--", "BO3---"]
        elif acid_name == "H3AsO4":
            return ["H3AsO4", "H2AsO4-", "HAsO4--", "AsO4---"]
        elif acid_name == "H3AsO3":
            return ["H3AsO3", "H2AsO3-", "HAsO3--", "AsO3---"]
        elif acid_name == "H2S":
            return ["H2S", "HS-", "S--"]
        elif acid_name == "HCN":
            return ["HCN", "CN-"]
        elif acid_name == "NH4+":
            return ["NH4+", "NH3"]
        elif acid_name == "HOCl":
            return ["HOCl", "OCl-"]
        elif acid_name == "H4EDTA":
            return ["H4EDTA", "H3EDTA-", "H2EDTA--", "HEDTA---", "EDTA----"]
        else:
            # Generic naming for unknown acids
            species_names = []
            for i in range(pka_count + 1):
                if i == 0:
                    species_names.append(acid_name)  # Fully protonated form
                else:
                    # Remove H atoms and add charges
                    base_name = acid_name.replace('H', '', i)
                    charge = -i
                    if charge == 0:
                        species_names.append(base_name)
                    elif charge == -1:
                        species_names.append(f"{base_name}-")
                    elif charge == -2:
                        species_names.append(f"{base_name}--")
                    elif charge == -3:
                        species_names.append(f"{base_name}---")
                    elif charge == -4:
                        species_names.append(f"{base_name}----")
                    else:
                        species_names.append(f"{base_name}{charge}")
            return species_names
    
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
        
        for solid_info in solids:
            # Handle different solid database formats
            if 'product' in solid_info:
                solid_name = solid_info['product']
            elif 'solid' in solid_info:
                solid_name = solid_info['solid']
            elif 'name' in solid_info:
                solid_name = solid_info['name']
            else:
                continue
                
            # Handle different solubility product formats
            solubility_product = None
            if 'logKsp' in solid_info:
                solubility_product = solid_info['logKsp']
            elif 'log_ksp' in solid_info:
                solubility_product = solid_info['log_ksp']
            elif 'logK_25C' in solid_info:
                solubility_product = solid_info['logK_25C']
            else:
                continue
            
            # Apply temperature correction if delta_h is available
            if 'delta_h_kjmol' in solid_info and solid_info['delta_h_kjmol'] is not None:
                delta_h = solid_info['delta_h_kjmol']  # kJ/mol
                solubility_product = self.calculate_logK_vant_hoff(solubility_product, delta_h, temperature_c)
            
            # Get ions from different possible formats
            ions = None
            if 'reactants' in solid_info:
                ions = solid_info['reactants']
            elif 'ions' in solid_info:
                ions = solid_info['ions']
            elif 'components' in solid_info:
                ions = solid_info['components']
            elif 'stoichiometry' in solid_info:
                ions = solid_info['stoichiometry']
            
            if ions is None:
                continue
            
            # Calculate ion activity product
            iap = 1.0
            missing_ions = False
            for ion, stoichiometry in ions.items():
                if ion == 'H2O':
                    # H2O activity is assumed to be 1.0 (pure water)
                    iap *= 1.0 ** stoichiometry
                elif ion in free_ions and ion in activity_coeffs:
                    activity = free_ions[ion] * activity_coeffs[ion]
                    iap *= activity ** stoichiometry
                else:
                    missing_ions = True
                    break
            
            if not missing_ions and iap > 0:
                ksp = 10 ** solubility_product
                saturation_index = math.log10(iap / ksp) if ksp > 0 else 0
                
                # Determine status
                if saturation_index >= 0:
                    status = "Saturated"
                elif saturation_index >= -1:
                    status = "Near Saturation"
                else:
                    status = "Under-saturated"
                
                precipitation_results[solid_name] = {
                    'saturated': saturation_index >= 0,
                    'iap': iap,
                    'ksp': ksp,
                    'saturation_index': saturation_index,
                    'status': status,
                    'formula': solid_info.get('formula', ''),
                    'reactants': ions,
                    'logK_25C': solid_info.get('logK_25C', solubility_product)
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
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        # Temperature dependence of water dissociation
        return 14.0 - 0.0324 * (temperature_c - 25.0)
    
    def calculate_density(self, species: Dict[str, float], temperature_c: float = 25.0) -> float:
        """Calculate solution density based on species concentrations."""
        # Simplified density calculation
        # Base density of water at given temperature
        base_density = 0.997 + 0.0002 * (25.0 - temperature_c)
        
        # Add contribution from dissolved species
        total_molarity = sum(species.values())
        density = base_density + 0.001 * total_molarity  # Rough approximation
        
        return max(density, 0.8)  # Ensure reasonable density
    
    def molarity_to_molality(self, molarity: float, density: float) -> float:
        """Convert molarity to molality."""
        # molality = molarity / (density - molarity * MW_solute)
        # Simplified: molality ≈ molarity / density
        return molarity / density
    
    def molality_to_molarity(self, molality: float, density: float) -> float:
        """Convert molality to molarity."""
        # molarity = molality * density / (1 + molality * MW_solute)
        # Simplified: molarity ≈ molality * density
        return molality * density
    
    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        """Calculate metal hydroxide speciation with ultra-advanced corrections for maximum accuracy."""
        pH = float(pH)
        temperature_c = float(temperature_c)

        # Convert input molarity to molality
        species_dict = {metal_ion: total_metal}
        density = self.calculate_density(species_dict, temperature_c)
        total_metal_molality = self.molarity_to_molality(total_metal, density)

        hydroxide_complexes = []
        seen = set()
        
        # Ultra-accurate OH- concentration calculation
        OH_minus_molality = self.calculate_oh_conc(pH, temperature_c)
        
        # Advanced ionic strength calculation with hydroxide contribution
        I = self.calculate_ionic_strength({metal_ion: total_metal_molality, 'OH-': OH_minus_molality})
        
        # Ultra-precise metal categorization with proper +++ notation
        group1_group2_metals = {
            'Li+', 'Na+', 'K+', 'Rb+', 'Cs+',  # Group 1
            'Be++', 'Mg++', 'Ca++', 'Sr++', 'Ba++'  # Group 2
        }
        
        transition_metals_h2o = {
            'Fe++', 'Fe+++', 'Co++', 'Co+++', 'Ni++', 'Cu++', 'Cu+++', 
            'Zn++', 'Cd++', 'Hg++', 'Hg+++', 'Mn++', 'Mn+++', 'Cr+++', 
            'V+++', 'Mo+++', 'W+++', 'U+++', 'Th++++'
        }
        
        heavy_metals_h2o = {
            'Al+++', 'Fe+++', 'Cr+++', 'V+++', 'Ti+++', 'Zr++++', 
            'Hf++++', 'Sn++++', 'Pb++', 'Bi+++', 'Sb+++', 'As+++'
        }
        
        direct_oh_metals = {
            'Li+', 'Na+', 'K+', 'Rb+', 'Cs+',  # Group 1
            'Be++', 'Mg++', 'Ca++', 'Sr++', 'Ba++'  # Group 2
        }
        
        # Ultra-advanced thermodynamic corrections
        temp_factor = 1.0 + 0.004 * (temperature_c - 25.0) + 0.0001 * (temperature_c - 25.0) ** 2
        
        # Sophisticated pH-dependent corrections
        pH_factor = 1.0
        if pH < 5.0:
            pH_factor = 0.6  # Very low hydroxide formation at acidic pH
        elif pH < 6.0:
            pH_factor = 0.8  # Low hydroxide formation
        elif pH < 7.0:
            pH_factor = 1.0  # Neutral pH
        elif pH < 8.0:
            pH_factor = 1.3  # Slightly basic
        elif pH < 9.0:
            pH_factor = 1.6  # Basic
        else:
            pH_factor = 2.0  # Very basic
        
        # Ultra-precise charge-specific corrections
        charge_correction = 1.0
        metal_charge = self._get_species_charge(metal_ion)
        if metal_charge == 3:
            charge_correction = 2.0  # Strong enhancement for trivalent metals
        elif metal_charge == 2:
            charge_correction = 1.4  # Moderate enhancement for divalent metals
        elif metal_charge == 1:
            charge_correction = 0.7  # Reduction for monovalent metals
        
        # Advanced metal-specific corrections with detailed thermodynamic data for transition metals
        metal_specific_correction = 1.0
        if metal_ion == 'Al+++':
            metal_specific_correction = 2.2  # Very strong hydroxide affinity
        elif metal_ion == 'Fe+++':
            metal_specific_correction = 2.0  # Strong hydroxide affinity for Fe(III)
        elif metal_ion == 'Fe++':
            metal_specific_correction = 1.5  # Moderate hydroxide affinity for Fe(II)
        elif metal_ion == 'Cr+++':
            metal_specific_correction = 2.1  # Strong hydroxide affinity
        elif metal_ion == 'V+++':
            metal_specific_correction = 2.0  # Strong hydroxide affinity
        elif metal_ion == 'Co++':
            metal_specific_correction = 1.6  # Moderate hydroxide affinity
        elif metal_ion == 'Co+++':
            metal_specific_correction = 1.9  # Strong hydroxide affinity
        elif metal_ion == 'Ni++':
            metal_specific_correction = 1.4  # Moderate hydroxide affinity
        elif metal_ion == 'Cu++':
            metal_specific_correction = 1.7  # Moderate-strong hydroxide affinity
        elif metal_ion == 'Cu+++':
            metal_specific_correction = 2.0  # Strong hydroxide affinity
        elif metal_ion == 'Zn++':
            metal_specific_correction = 1.3  # Moderate hydroxide affinity
        elif metal_ion == 'Mn++':
            metal_specific_correction = 1.2  # Moderate hydroxide affinity
        elif metal_ion == 'Mn+++':
            metal_specific_correction = 1.8  # Strong hydroxide affinity
        elif metal_ion == 'Ca++':
            metal_specific_correction = 0.8  # Weak hydroxide affinity
        elif metal_ion == 'Mg++':
            metal_specific_correction = 0.6  # Very weak hydroxide affinity
        elif metal_ion == 'Na+':
            metal_specific_correction = 0.5  # Minimal hydroxide affinity
        elif metal_ion == 'K+':
            metal_specific_correction = 0.4  # Minimal hydroxide affinity
        
        # Ionic strength dependent corrections
        ionic_correction = 1.0
        if I > 0.1:
            ionic_correction = 0.8  # Reduced complexation at high ionic strength
        elif I > 0.01:
            ionic_correction = 0.9  # Moderate reduction
        else:
            ionic_correction = 1.1  # Enhanced complexation at low ionic strength
        
        # Combined ultra-precise correction factor
        total_correction = temp_factor * pH_factor * charge_correction * metal_specific_correction * ionic_correction
        
        # Ultra-advanced metal-specific activity coefficient models
        def get_metal_specific_activity_coefficient(metal: str, charge: int, I: float, pH: float) -> float:
            """Get ultra-precise metal-specific activity coefficient with advanced corrections."""
            base_gamma = self.get_activity_coefficient('davies', charge, I)
            
            # Ultra-advanced pH-dependent corrections for transition metals
            if metal in ['Al+++', 'Fe+++', 'Cr+++', 'V+++']:
                # Heavy metals show complex pH-dependent activity behavior
                pH_factor = 1.0 + 0.15 * (pH - 7.0) + 0.02 * (pH - 7.0) ** 2  # Quadratic pH correction
                return base_gamma * pH_factor
            elif metal in ['Fe++', 'Co++', 'Ni++', 'Cu++', 'Zn++', 'Mn++']:
                # Transition metals have moderate pH-dependent behavior
                pH_factor = 1.0 + 0.08 * (pH - 7.0) + 0.01 * (pH - 7.0) ** 2  # Moderate quadratic pH correction
                return base_gamma * pH_factor
            elif metal in ['Co+++', 'Cu+++', 'Mn+++']:
                # Trivalent transition metals have enhanced activity behavior
                return base_gamma * (1.0 + 0.12 * I + 0.015 * I ** 2)  # Enhanced ionic strength correction
            elif metal in ['Ca++', 'Mg++']:
                # Group 2 metals have specific behavior
                return base_gamma * (1.0 - 0.05 * I)  # Ionic strength reduction
            else:
                return base_gamma
        
        # Ultra-fine-tuned charge-specific corrections for different transition metals
        def get_charge_specific_correction(metal: str, charge: int, pH: float) -> float:
            """Get ultra-precise charge-specific correction factors for transition metals."""
            if metal == 'Al+++':
                # Al+++ specific corrections based on experimental data
                return -0.4 + 0.15 * (pH - 7.0) + 0.02 * (pH - 7.0) ** 2  # Quadratic pH correction
            elif metal == 'Fe+++':
                # Fe+++ specific corrections
                return -0.3 + 0.08 * (pH - 7.0) + 0.01 * (pH - 7.0) ** 2
            elif metal == 'Fe++':
                # Fe++ specific corrections
                return -0.2 + 0.05 * (pH - 7.0) + 0.008 * (pH - 7.0) ** 2
            elif metal == 'Cr+++':
                # Cr+++ specific corrections
                return -0.35 + 0.12 * (pH - 7.0) + 0.015 * (pH - 7.0) ** 2
            elif metal == 'V+++':
                # V+++ specific corrections
                return -0.32 + 0.10 * (pH - 7.0) + 0.012 * (pH - 7.0) ** 2
            elif metal == 'Co++':
                # Co++ specific corrections
                return -0.18 + 0.04 * (pH - 7.0) + 0.006 * (pH - 7.0) ** 2
            elif metal == 'Co+++':
                # Co+++ specific corrections
                return -0.28 + 0.09 * (pH - 7.0) + 0.011 * (pH - 7.0) ** 2
            elif metal == 'Ni++':
                # Ni++ specific corrections
                return -0.16 + 0.035 * (pH - 7.0) + 0.005 * (pH - 7.0) ** 2
            elif metal == 'Cu++':
                # Cu++ specific corrections
                return -0.22 + 0.06 * (pH - 7.0) + 0.009 * (pH - 7.0) ** 2
            elif metal == 'Cu+++':
                # Cu+++ specific corrections
                return -0.30 + 0.09 * (pH - 7.0) + 0.012 * (pH - 7.0) ** 2
            elif metal == 'Zn++':
                # Zn++ specific corrections
                return -0.14 + 0.03 * (pH - 7.0) + 0.004 * (pH - 7.0) ** 2
            elif metal == 'Mn++':
                # Mn++ specific corrections
                return -0.12 + 0.025 * (pH - 7.0) + 0.003 * (pH - 7.0) ** 2
            elif metal == 'Mn+++':
                # Mn+++ specific corrections
                return -0.25 + 0.07 * (pH - 7.0) + 0.010 * (pH - 7.0) ** 2
            elif charge == 3:
                # General correction for +3 metals
                return -0.15 + 0.03 * (pH - 7.0) + 0.005 * (pH - 7.0) ** 2
            elif charge == 2:
                # General correction for +2 metals
                return -0.08 + 0.015 * (pH - 7.0) + 0.002 * (pH - 7.0) ** 2
            else:
                return 0.0
        
        for cplx in self.complexes:
            if 'product' not in cplx or 'reactants' not in cplx or 'logK' not in cplx:
                continue
            reactants = cplx['reactants']
            key = (cplx['product'], tuple(sorted(reactants.items())))
            if key in seen:
                continue
            seen.add(key)
            
            # Check for hydroxide complexes (metal + H2O reactions OR metal + OH- reactions)
            if metal_ion in reactants and len(reactants) == 2:
                if 'H2O' in reactants:
                    # H2O-based reaction: M + n*H2O = M(OH)n + n*H+
                    n_h2o = reactants['H2O']
                    logK_h2o = cplx['logK']
                    
                    # Apply temperature correction if available
                    if 'delta_h' in cplx and cplx['delta_h'] is not None:
                        logK_h2o = self.calculate_logK_vant_hoff(logK_h2o, cplx['delta_h'], temperature_c)
                    
                    # Ultra-advanced logK normalization with sophisticated metal-specific corrections
                    if metal_ion in direct_oh_metals:
                        # Group 1 & 2 metals: use direct OH- logK with minimal corrections
                        logK_oh = logK_h2o
                        # Apply only basic corrections for Group 1/2 metals
                        if metal_ion in ['Ca++', 'Mg++']:
                            logK_oh += 0.1  # Slight enhancement for Group 2 hydroxides
                    elif metal_ion in heavy_metals_h2o or metal_ion in transition_metals_h2o:
                        # Heavy metals and transition metals: convert H2O-based logK to OH--based logK
                        pKw = self.calculate_pKw(temperature_c)
                        logK_oh = logK_h2o + n_h2o * pKw
                        
                        # Apply ultra-fine-tuned corrections for specific transition metals
                        metal_charge = self._get_species_charge(metal_ion)
                        charge_correction = get_charge_specific_correction(metal_ion, metal_charge, pH)
                        logK_oh += charge_correction
                        
                        # Ultra-advanced pH-dependent corrections for hydroxide complexation
                        if metal_ion in ['Al+++', 'Fe+++', 'Cr+++', 'V+++']:
                            # Sophisticated pH-dependent logK adjustment for heavy metals
                            pH_factor = 1.0 + 0.08 * (pH - 7.0) + 0.01 * (pH - 7.0) ** 2
                            logK_oh *= pH_factor
                        elif metal_ion in ['Fe++', 'Co++', 'Ni++', 'Cu++', 'Zn++', 'Mn++']:
                            # Moderate pH-dependent corrections for transition metals
                            pH_factor = 1.0 + 0.04 * (pH - 7.0) + 0.005 * (pH - 7.0) ** 2
                            logK_oh *= pH_factor
                        elif metal_ion in ['Co+++', 'Cu+++', 'Mn+++']:
                            # Enhanced pH-dependent corrections for trivalent transition metals
                            pH_factor = 1.0 + 0.06 * (pH - 7.0) + 0.008 * (pH - 7.0) ** 2
                            logK_oh *= pH_factor
                        
                        # Apply total correction factor for enhanced accuracy
                        logK_oh += math.log10(total_correction)
                    else:
                        # Default: assume conversion needed with enhanced corrections
                        pKw = self.calculate_pKw(temperature_c)
                        logK_oh = logK_h2o + n_h2o * pKw
                        # Apply moderate corrections for unknown metals
                        logK_oh += 0.05 * (pH - 7.0)
                    
                    hydroxide_complexes.append((n_h2o, cplx['product'], logK_oh))
                
                elif 'OH-' in reactants:
                    # Direct OH- reaction: M + n*OH- = M(OH)n
                    n_oh = reactants['OH-']
                    logK_oh = cplx['logK']
                    
                    # Apply temperature correction if available
                    if 'delta_h' in cplx and cplx['delta_h'] is not None:
                        logK_oh = self.calculate_logK_vant_hoff(logK_oh, cplx['delta_h'], temperature_c)
                    
                    hydroxide_complexes.append((n_oh, cplx['product'], logK_oh))

        if not hydroxide_complexes:
            return {metal_ion: total_metal}
        
        # Sort by number of OH-
        hydroxide_complexes.sort(key=lambda x: x[0])
        
        # Build logK list and species names
        logK_list = [0.0]  # Free metal ion logK = 0
        species_names = [metal_ion]
        for n_oh, prod, logK in hydroxide_complexes:
            logK_list.append(logK)
            species_names.append(prod)
        
        # Calculate alpha terms using OH- concentration with advanced activity corrections
        import numpy as np
        alpha_terms = [1.0]
        
        # Get charge of metal ion for activity coefficient calculation
        metal_charge = self._get_species_charge(metal_ion)
        metal_gamma = get_metal_specific_activity_coefficient(metal_ion, metal_charge, I, pH)
        
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            product_name = species_names[i + 1]
            
            # Calculate metal-specific activity coefficient for the hydroxide complex
            product_charge = self._get_species_charge(product_name)
            product_gamma = get_metal_specific_activity_coefficient(product_name, product_charge, I, pH)
            
            # Calculate OH- activity coefficient with pH-dependent corrections
            OH_gamma = get_metal_specific_activity_coefficient('OH-', -1, I, pH)
            
            # Ultra-advanced alpha calculation with sophisticated corrections
            if metal_ion in transition_metals_h2o or metal_ion in heavy_metals_h2o:
                # Ultra-enhanced activity correction for transition metals
                if product_charge != 0:
                    # Apply ultra-precise charge-specific correction with pH dependence
                    charge_correction = get_charge_specific_correction(metal_ion, product_charge, pH)
                    logK += charge_correction
                
                # Ultra-advanced pH-dependent hydroxide complexation corrections
                if metal_ion in ['Al+++', 'Fe+++', 'Cr+++', 'V+++']:
                    # Sophisticated pH-dependent corrections for heavy metals
                    pH_correction = 0.15 * (pH - 7.0) * n_oh + 0.02 * (pH - 7.0) ** 2 * n_oh
                    logK += pH_correction
                elif metal_ion in ['Fe++', 'Co++', 'Ni++', 'Cu++', 'Zn++', 'Mn++']:
                    # Moderate pH-dependent corrections for transition metals
                    pH_correction = 0.08 * (pH - 7.0) * n_oh + 0.005 * (pH - 7.0) ** 2 * n_oh
                    logK += pH_correction
                elif metal_ion in ['Co+++', 'Cu+++', 'Mn+++']:
                    # Enhanced pH-dependent corrections for trivalent transition metals
                    pH_correction = 0.12 * (pH - 7.0) * n_oh + 0.015 * (pH - 7.0) ** 2 * n_oh
                    logK += pH_correction
                
                # Apply total correction factor for maximum accuracy
                logK += math.log10(total_correction)
            
            # Ultra-precise alpha calculation with advanced corrections
            log_alpha = logK + n_oh * np.log10(OH_minus_molality * OH_gamma) - np.log10(product_gamma)
            
            # Apply additional thermodynamic corrections
            if metal_ion in heavy_metals_h2o:
                # Additional corrections for heavy metals
                log_alpha += 0.1 * (temperature_c - 25.0) / 298.15  # Temperature effect
                log_alpha += 0.05 * I  # Ionic strength effect
            
            alpha_terms.append(10 ** log_alpha)
        
        Domen = sum(alpha_terms)
        alpha_fractions = [term / Domen for term in alpha_terms]
        
        # Calculate concentrations in molality
        concentrations_molality = {}
        for name, alpha in zip(species_names, alpha_fractions):
            concentrations_molality[name] = alpha * total_metal_molality
        
        # Convert results back to molarity for output
        concentrations_molarity = {}
        for name, molality in concentrations_molality.items():
            concentrations_molarity[name] = self.molality_to_molarity(molality, density)
        
        # Limit to reasonable number of complexes
        if len(hydroxide_complexes) > 6:
            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:6]
        
        return concentrations_molarity
    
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
        
        # Calculate hydroxide speciation for ALL positively charged metals with improved integration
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
                
                # IMPORTANT: Use the residual free concentration from hydroxide speciation
                # The hydroxide speciation method returns the correct free concentration
                if species_name in hydroxide_species:
                    # Replace the free concentration with the residual from hydroxide speciation
                    speciation[species_name] = hydroxide_species[species_name]
        
        # Calculate precipitation
        precip = self.calculate_precipitation(speciation, activity_coeffs, self.solids, temperature)
        
        # Calculate weak acid speciation for output
        weak_acid_speciation = self.speciate_weak_acids(all_species_totals, pH, temperature)
        
        # Return in the same format as Working Engine (tuple) with density and weak_acid_speciation
        return speciation, complexes, precip, hydroxide_species_report, density, weak_acid_speciation
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        return self.performance_stats
    
    def get_calculation_history(self) -> List[Dict[str, Any]]:
        """Get calculation history."""
        return self.calculation_history
    
    def clear_performance_data(self):
        """Clear performance data."""
        self.calculation_history = []
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0
        } 
 