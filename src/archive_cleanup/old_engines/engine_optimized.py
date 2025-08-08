#!/usr/bin/env python3
"""
Refactored Geochemical Engine - Clean Single Class Version
Maintains exact same workflow as original working engine
"""

import json
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import time
import math
import logging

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

# Performance monitoring decorator
def performance_timer(func_name):
    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            execution_time = end_time - start_time
            # Store performance data if available
            if hasattr(args[0], 'performance_stats'):
                args[0].performance_stats['total_execution_time'] += execution_time
                args[0].performance_stats['total_calculations'] += 1
            return result
        return wrapper
    return decorator

class OptimizedEngine:
    """
    Optimized geochemical engine with performance monitoring and caching.
    All methods maintain the same signatures and behavior as tested.
    """
    
    def __init__(self, complexes_json_path: Optional[str] = None):
        """Initialize the engine with databases."""
        # Get the directory where this engine file is located
        self.engine_dir = os.path.dirname(os.path.abspath(__file__))
        self.databases_dir = os.path.join(self.engine_dir, "databases")
        self.complexes_json_path = complexes_json_path or os.path.join(self.databases_dir, "complexes.json")
        self.species_db = self._load_species_db()
        self.complexes = self._load_complexes()
        self.solids = self._load_solids()
        self.pKas = self._load_pKas()
        self._charge_cache = {}  # Cache for species charges
        
        # Performance monitoring
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0
        }
        self.calculation_history = []
    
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
    
    def _load_species_db(self) -> Dict[str, Dict[str, Any]]:
        """Load species database."""
        try:
            species_path = os.path.join(self.databases_dir, "species_db.json")
            with open(species_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("species_db.json not found, using empty database")
            return {}
    
    def _load_complexes(self, path: str = None) -> List[Dict[str, Any]]:
        """Load complexes database."""
        try:
            with open(path or self.complexes_json_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("complexes.json not found, using empty list")
            return []
    
    def _load_solids(self, path: str = None) -> List[Dict[str, Any]]:
        """Load solids database."""
        try:
            solids_path = os.path.join(self.databases_dir, "solids.json")
            with open(path or solids_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning("solids.json not found, using empty list")
            return []
    
    def _load_pKas(self) -> Dict[str, Dict[str, Any]]:
        """Load pKa database with proper acid speciation and molecular weights for all species."""
        try:
            # Comprehensive pKa database following the rule: number of pKa = number of H atoms
            # All pKa values are within 0-14 range (except for very strong acids)
            pKas_data = {
                # Carbonic acid: H2CO3 (2 H atoms) -> 2 pKa values
                "H2CO3": {
                    "pKa1": 6.35,      # H2CO3 <-> H+ + HCO3-
                    "pKa2": 10.33,     # HCO3- <-> H+ + CO3--
                    "delta_h1": 7.0,
                    "delta_h2": 3.0,
                    "molar_mass": 62.025,
                    "species_mw": {
                        "H2CO3": 62.025,    # Carbonic acid
                        "HCO3-": 61.017,    # Bicarbonate
                        "CO3--": 60.009     # Carbonate
                    }
                },
                
                # Phosphoric acid: H3PO4 (3 H atoms) -> 3 pKa values
                "H3PO4": {
                    "pKa1": 2.15,      # H3PO4 <-> H+ + H2PO4-
                    "pKa2": 7.20,      # H2PO4- <-> H+ + HPO4--
                    "pKa3": 12.35,     # HPO4-- <-> H+ + PO4---
                    "delta_h1": 2.0,
                    "delta_h2": 4.0,
                    "delta_h3": 6.0,
                    "molar_mass": 97.994,
                    "species_mw": {
                        "H3PO4": 97.994,    # Phosphoric acid
                        "H2PO4-": 96.986,   # Dihydrogen phosphate
                        "HPO4--": 95.978,   # Monohydrogen phosphate
                        "PO4---": 94.970    # Phosphate
                    }
                },
                
                # Sulfuric acid: H2SO4 (2 H atoms) -> 2 pKa values
                "H2SO4": {
                    "pKa1": -3.0,      # H2SO4 -> H+ + HSO4- (fully dissociated)
                    "pKa2": 1.99,      # HSO4- -> H+ + SO4--
                    "delta_h1": 0.0,
                    "delta_h2": 0.0,
                    "molar_mass": 98.079,
                    "species_mw": {
                        "H2SO4": 98.079,    # Sulfuric acid (strong acid, fully dissociated)
                        "HSO4-": 97.071,    # Bisulfate
                        "SO4--": 96.063     # Sulfate
                    }
                },
                
                # Sulfurous acid: H2SO3 (2 H atoms) -> 2 pKa values
                "H2SO3": {
                    "pKa1": 1.77,      # H2SO3 <-> H+ + HSO3-
                    "pKa2": 7.20,      # HSO3- <-> H+ + SO3--
                    "delta_h1": 2.0,
                    "delta_h2": 4.0,
                    "molar_mass": 82.079,
                    "species_mw": {
                        "H2SO3": 82.079,    # Sulfurous acid
                        "HSO3-": 81.071,    # Bisulfite
                        "SO3--": 80.063     # Sulfite
                    }
                },
                
                # Silicic acid: H4SiO4 (4 H atoms) -> 4 pKa values
                "H4SiO4": {
                    "pKa1": 9.5,       # H4SiO4 <-> H+ + H3SiO4-
                    "pKa2": 12.7,      # H3SiO4- <-> H+ + H2SiO4--
                    "pKa3": 13.5,      # H2SiO4-- <-> H+ + HSiO4---
                    "pKa4": 14.0,      # HSiO4--- <-> H+ + SiO4----
                    "delta_h1": 5.0,
                    "delta_h2": 3.0,
                    "delta_h3": 2.0,
                    "delta_h4": 1.0,
                    "molar_mass": 96.115,
                    "species_mw": {
                        "H4SiO4": 96.115,   # Silicic acid
                        "H3SiO4-": 95.107,  # Monosilicic acid
                        "H2SiO4--": 94.099, # Disilicic acid
                        "HSiO4---": 93.091, # Trisilicic acid
                        "SiO4----": 92.083  # Orthosilicate
                    }
                },
                
                # Boric acid: H3BO3 (3 H atoms) -> 3 pKa values
                "H3BO3": {
                    "pKa1": 9.24,      # H3BO3 <-> H+ + H2BO3-
                    "pKa2": 12.7,      # H2BO3- <-> H+ + HBO3--
                    "pKa3": 13.8,      # HBO3-- <-> H+ + BO3---
                    "delta_h1": 4.0,
                    "delta_h2": 3.0,
                    "delta_h3": 2.0,
                    "molar_mass": 61.833,
                    "species_mw": {
                        "H3BO3": 61.833,    # Boric acid
                        "H2BO3-": 60.825,   # Dihydrogen borate
                        "HBO3--": 59.817,   # Monohydrogen borate
                        "BO3---": 58.809    # Borate
                    }
                },
                
                # Arsenic acid: H3AsO4 (3 H atoms) -> 3 pKa values
                "H3AsO4": {
                    "pKa1": 2.22,      # H3AsO4 <-> H+ + H2AsO4-
                    "pKa2": 6.98,      # H2AsO4- <-> H+ + HAsO4--
                    "pKa3": 11.50,     # HAsO4-- <-> H+ + AsO4---
                    "delta_h1": 2.0,
                    "delta_h2": 4.0,
                    "delta_h3": 6.0,
                    "molar_mass": 141.943,
                    "species_mw": {
                        "H3AsO4": 141.943,  # Arsenic acid
                        "H2AsO4-": 140.935, # Dihydrogen arsenate
                        "HAsO4--": 139.927, # Monohydrogen arsenate
                        "AsO4---": 138.919  # Arsenate
                    }
                },
                
                # Arsenous acid: H3AsO3 (3 H atoms) -> 3 pKa values
                "H3AsO3": {
                    "pKa1": 9.22,      # H3AsO3 <-> H+ + H2AsO3-
                    "pKa2": 12.10,     # H2AsO3- <-> H+ + HAsO3--
                    "pKa3": 13.40,     # HAsO3-- <-> H+ + AsO3---
                    "delta_h1": 4.0,
                    "delta_h2": 3.0,
                    "delta_h3": 2.0,
                    "molar_mass": 125.943,
                    "species_mw": {
                        "H3AsO3": 125.943,  # Arsenous acid
                        "H2AsO3-": 124.935, # Dihydrogen arsenite
                        "HAsO3--": 123.927, # Monohydrogen arsenite
                        "AsO3---": 122.919  # Arsenite
                    }
                },
                
                # Hydrogen sulfide: H2S (2 H atoms) -> 2 pKa values
                "H2S": {
                    "pKa1": 7.0,       # H2S <-> H+ + HS-
                    "pKa2": 12.9,      # HS- <-> H+ + S--
                    "delta_h1": 3.0,
                    "delta_h2": 2.0,
                    "molar_mass": 34.08,
                    "species_mw": {
                        "H2S": 34.08,       # Hydrogen sulfide
                        "HS-": 33.072,      # Hydrosulfide
                        "S--": 32.064       # Sulfide
                    }
                },
                
                # Hydrogen cyanide: HCN (1 H atom) -> 1 pKa value
                "HCN": {
                    "pKa1": 9.21,      # HCN <-> H+ + CN-
                    "delta_h1": 4.0,
                    "molar_mass": 27.026,
                    "species_mw": {
                        "HCN": 27.026,      # Hydrogen cyanide
                        "CN-": 26.018       # Cyanide
                    }
                },
                
                # Ammonium: NH4+ (1 H atom) -> 1 pKa value
                "NH4+": {
                    "pKa1": 9.25,      # NH4+ <-> H+ + NH3
                    "delta_h1": 52.0,
                    "molar_mass": 18.038,
                    "species_mw": {
                        "NH4+": 18.038,     # Ammonium
                        "NH3": 17.030       # Ammonia
                    }
                },
                
                # Hydrogen fluoride: HF (1 H atom) -> 1 pKa value
                "HF": {
                    "pKa1": 3.18,      # HF <-> H+ + F-
                    "delta_h1": 2.0,
                    "molar_mass": 20.006,
                    "species_mw": {
                        "HF": 20.006,       # Hydrogen fluoride
                        "F-": 18.998        # Fluoride
                    }
                }
            }
            return pKas_data
        except Exception:
            logging.warning("pKas database not found, using default values")
            return {}
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        """Get activity coefficient using specified model."""
        if model == 'davies':
            return self._davies_activity_coefficient(z, I, **kwargs)
        elif model == 'bromley':
            return self._bromley_activity_coefficient(z, I, **kwargs)
        elif model == 'sit':
            return self._sit_activity_coefficient(z, I, **kwargs)
        elif model == 'b-dot':
            return self._b_dot_activity_coefficient(z, I, **kwargs)
        elif model == 'pitzer':
            return self._pitzer_activity_coefficient(z, I, **kwargs)
        elif model == 'auto':
            # Auto-select based on ionic strength
            if I < 0.1:
                return self._davies_activity_coefficient(z, I, **kwargs)
            elif I < 1.0:
                return self._bromley_activity_coefficient(z, I, **kwargs)
            else:
                return self._pitzer_activity_coefficient(z, I, **kwargs)
        else:
            return 1.0  # Default to ideal solution
    
    def _davies_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Davies equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.5091
        sqrt_I = math.sqrt(I)
        term = sqrt_I / (1 + sqrt_I) - 0.3 * I
        log_gamma = -A * abs(z) * term
        return 10 ** log_gamma
    
    def _bromley_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Bromley equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.511
        sqrt_I = math.sqrt(I)
        B = 0.06 + 0.6 * abs(z)
        log_gamma = -A * abs(z) * sqrt_I / (1 + B * sqrt_I)
        return 10 ** log_gamma
    
    def _sit_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """SIT (Specific Ion Interaction Theory) activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.5091
        sqrt_I = math.sqrt(I)
        epsilon = kwargs.get('epsilon', 0.1)  # Interaction parameter
        log_gamma = -A * abs(z) * sqrt_I / (1 + 1.5 * sqrt_I) + epsilon * I
        return 10 ** log_gamma
    
    def _b_dot_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """B-dot equation for activity coefficient."""
        if I <= 0:
            return 1.0
        A = 0.5091
        sqrt_I = math.sqrt(I)
        B_dot = 0.3283
        log_gamma = -A * abs(z) * sqrt_I / (1 + B_dot * sqrt_I)
        return 10 ** log_gamma
    
    def _pitzer_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Pitzer equation for activity coefficient (simplified)."""
        if I <= 0:
            return 1.0
        A = 0.392
        sqrt_I = math.sqrt(I)
        beta = kwargs.get('beta', 0.064)
        log_gamma = -A * abs(z) * sqrt_I / (1 + 1.2 * sqrt_I) + beta * I
        return 10 ** log_gamma
    
    def _get_species_charge(self, species_name: str) -> Optional[int]:
        """Get charge of a species."""
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        
        # Extract charge from species name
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
    
    @performance_timer("ionic_strength_calculation")
    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength from species concentrations (molality-based)."""
        I = 0.0
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge is not None:
                I += 0.5 * concentration * charge ** 2
        return I
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        # Temperature dependence of water dissociation
        return 14.0 - 0.0324 * (temperature_c - 25.0)
    
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]:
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
        elif acid_name == "HF":
            return ["HF", "F-"]
        elif acid_name == "HBr":
            return ["HBr", "Br-"]
        elif acid_name == "HCl":
            return ["HCl", "Cl-"]
        elif acid_name == "HI":
            return ["HI", "I-"]
        elif acid_name == "HOCl":
            return ["HOCl", "OCl-"]
        elif acid_name == "H4EDTA":
            return ["H4EDTA", "H3EDTA-", "H2EDTA--", "HEDTA---", "EDTA----"]
        else:
            # Generic case - create species names based on acid pattern
            species_names = [acid_name]
            for i in range(pka_count):
                # Remove one H and add one negative charge for each deprotonation
                if i == 0:
                    species_names.append(acid_name.replace("H", "", 1) + "-")
                else:
                    # Add more negative charges
                    last_species = species_names[-1]
                    if last_species.endswith("-"):
                        species_names.append(last_species[:-1] + "--")
                    else:
                        species_names.append(last_species + "-")
            return species_names
    
    def calculate_all_activities(self, species: Dict[str, float], I: float, model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients for all species."""
        activities = {}
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge is not None:
                gamma = self.get_activity_coefficient(model, charge, I, temperature=temperature)
                activities[species_name] = gamma
            else:
                activities[species_name] = 1.0
        return activities
    
    def calculate_charge_balance(self, species: Dict[str, float]) -> Tuple[float, float, float]:
        """Calculate charge balance."""
        total_positive = 0.0
        total_negative = 0.0
        
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge is not None:
                if charge > 0:
                    total_positive += charge * concentration
                elif charge < 0:
                    total_negative += abs(charge) * concentration
        
        charge_balance = total_positive - total_negative
        return total_positive, total_negative, charge_balance
    
    def calculate_activity_coefficients(self, concentrations, pH, activity_model='auto', complexes=None):
        """Calculate activity coefficients for all species."""
        I = self.calculate_ionic_strength(concentrations)
        return self.calculate_all_activities(concentrations, I, activity_model)
    
    @performance_timer("complex_calculation")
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
    
    @performance_timer("precipitation_calculation")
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
    
    def calculate_density(self, species: Dict[str, float], temperature_c: float = 25.0) -> float:
        """Calculate empirical solution density using TDS with molecular weights from pKa database."""
        # Calculate TDS (Total Dissolved Solids) in mg/L
        tds_mg_l = 0.0
        for name, conc in species.items():
            molar_mass = None
            
            # First check if it's a speciated form from pKa database
            for acid_name, acid_data in self.pKas.items():
                if 'species_mw' in acid_data and name in acid_data['species_mw']:
                    molar_mass = acid_data['species_mw'][name]
                    break
            
            # If not found in pKa database, check species database
            if molar_mass is None and name in self.species_db:
                molar_mass = self.species_db[name].get('molar_mass', 50.0)
            
            # If still not found, estimate based on charge
            if molar_mass is None:
                if name.endswith('+++'):
                    molar_mass = 56.0  # Typical for Fe, Al, etc.
                elif name.endswith('++'):
                    molar_mass = 40.0  # Typical for Ca, Mg, etc.
                elif name.endswith('+'):
                    molar_mass = 23.0  # Typical for Na, K, etc.
                elif name.endswith('--'):
                    molar_mass = 96.0  # Typical for SO4, etc.
                elif name.endswith('-'):
                    molar_mass = 35.5  # Typical for Cl, etc.
                else:
                    molar_mass = 50.0  # Default
            
            tds_mg_l += conc * molar_mass * 1000  # Convert mol/L to mg/L
        
        # Empirical formula: density = 0.998 + 0.0008 * (TDS / 1000)
        density = 0.998 + 0.0008 * (tds_mg_l / 1000.0)  # kg/L
        return density
    
    def molarity_to_molality(self, molarity: float, density: float) -> float:
        """Convert molarity (mol/L) to molality (mol/kg solvent) using solution density (kg/L)."""
        # molality = molarity / density (approximate, for dilute solutions)
        return molarity / density if density > 0 else 0.0
    
    def molality_to_molarity(self, molality: float, density: float) -> float:
        """Convert molality (mol/kg solvent) to molarity (mol/L) using solution density (kg/L)."""
        # molarity = molality * density (approximate, for dilute solutions)
        return molality * density
    
    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        """Calculate metal hydroxide speciation for transition metals using molality."""
        pH = float(pH)
        temperature_c = float(temperature_c)

        # Convert input molarity to molality
        # Create a simple species dict for density calculation
        species_dict = {metal_ion: total_metal}
        density = self.calculate_density(species_dict, temperature_c)
        total_metal_molality = self.molarity_to_molality(total_metal, density)

        hydroxide_complexes = []
        seen = set()
        
        # Calculate OH- concentration in molality
        OH_minus_molality = self.calculate_oh_conc(pH, temperature_c)

        # Define Group 1 and Group 2 metals that should NOT use H2O → OH- conversion
        group1_group2_metals = {
            'Li+', 'Na+', 'K+', 'Rb+', 'Cs+',  # Group 1
            'Be++', 'Mg++', 'Ca++', 'Sr++', 'Ba++'  # Group 2
        }
        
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
                    
                    # For Group 1 and Group 2 metals, the logK is already for OH- reaction
                    # For heavy metals, convert H2O-based logK to OH--based logK
                    if metal_ion in group1_group2_metals:
                        # Group 1 & 2: logK is already for M + OH- = M(OH)
                        logK_oh = logK_h2o
                    else:
                        # Heavy metals: convert H2O-based logK to OH--based logK
                        # Reaction: M + n*H2O = M(OH)n + n*H+
                        # This is equivalent to: M + n*OH- = M(OH)n
                        # The conversion is: logK_OH = logK_H2O + n*pKw
                        pKw = self.calculate_pKw(temperature_c)
                        logK_oh = logK_h2o + n_h2o * pKw
                    
                    hydroxide_complexes.append((n_h2o, cplx['product'], logK_oh))
                        
                elif 'OH-' in reactants:
                    # Direct OH- reaction: M + n*OH- = M(OH)n
                    n_oh = reactants['OH-']
                    logK_oh = cplx['logK']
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
        
        # Calculate alpha terms using OH- concentration (molality-based)
        import numpy as np
        alpha_terms = [1.0]
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            # log_alpha = logK + n_oh * log10([OH-])
            log_alpha = logK + n_oh * np.log10(OH_minus_molality)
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
        
        if len(hydroxide_complexes) > 4:
            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:4]
        
        return concentrations_molarity
    
    def solve_speciation_mass_conserving(self, totals, pH, temperature_c=25.0):
        """Solve speciation with mass conservation."""
        # Step 1: Speciate weak acids
        speciated = self.speciate_weak_acids(totals, pH, temperature_c)
        
        # Step 2: Calculate hydroxide speciation for metals
        hydroxide_results = {}
        for metal in ['Fe+++', 'Al+++', 'Cu++', 'Zn++', 'Co++']:
            if metal in totals:
                hydroxide_species = self.calculate_metal_hydroxide_speciation(
                    metal, totals[metal], pH, temperature_c
                )
                hydroxide_results.update(hydroxide_species)
        
        # Step 3: Combine all species
        all_species = {**speciated, **hydroxide_results}
        
        # Step 4: Calculate ionic strength and activities
        I = self.calculate_ionic_strength(all_species)
        activities = self.calculate_all_activities(all_species, I, 'davies', temperature_c)
        
        return all_species, activities, I
    
    @performance_timer("precipitation_amount_calculation")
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


# ========================================
# SOLVER FUNCTIONS - Exact same as original
# ========================================

@performance_timer("phreeqc_matched_solver")
def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=100, activity_model='auto', balancing_cations=None, balancing_anions=None, redox_config=None, temperature_c=25.0):
    """
    PHREEQC-matched speciation solver with charge balancing and redox support.
    Uses molality internally as per original workflow.
    """
    
    pH = float(pH)
    temperature_c = float(temperature_c)
    
    # Apply charge balance before speciation
    balanced_totals, balancing_ion, balancing_amount = apply_charge_balance(dict(all_species_totals), balancing_cations, balancing_anions)
    
    # Redox partitioning
    if redox_config is not None:
        balanced_totals = partition_redox_pairs(balanced_totals, redox_config)
    
    # Use balanced_totals for the rest of the calculation
    all_species_totals = balanced_totals
    
    # Step 1: Speciate weak acids first (e.g., HCO3- → H2CO3, HCO3-, CO3--)
    print(f"🔧 SOLVER DEBUG: Step 1 - Weak acid speciation")
    speciated_totals = engine.speciate_weak_acids(all_species_totals, pH, temperature_c)
    print(f"🔧 SOLVER DEBUG: After weak acid speciation: {list(speciated_totals.keys())}")
    
    # Convert input from molarity to molality
    density = engine.calculate_density(speciated_totals, temperature_c)
    all_species_molality = {}
    for species, conc in speciated_totals.items():
        all_species_molality[species] = engine.molarity_to_molality(conc, density)
    
    # Initialize with total concentrations (in molality)
    free_concs = all_species_molality.copy()
    
    # Add pH-dependent species (H+ and OH-) for proper hydroxide complexation
    H_conc = 10**(-pH)
    pKw = engine.calculate_pKw(temperature_c)
    OH_conc = 10**(-(pKw - pH))
    
    # Add H+ and OH- to the system for pH dependence
    free_concs['H+'] = H_conc
    free_concs['OH-'] = OH_conc
    
    # Calculate initial ionic strength (using molality)
    I = engine.calculate_ionic_strength(free_concs)
    
    # Calculate initial activity coefficients
    activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
    
    # Use the mass-conserving solver approach instead of the problematic root solver
    print(f"🔧 SOLVER DEBUG: Using mass-conserving iterative approach")
    print(f"🔧 SOLVER DEBUG: Target totals = {all_species_totals}")
    
    # Initialize free concentrations as totals (but with small adjustment to allow complexation)
    # Keep H+ and OH- that were already added
    free_concs = {species: all_species_molality[species] * 0.95 for species in all_species_molality}
    # Ensure H+ and OH- are preserved
    free_concs['H+'] = H_conc
    free_concs['OH-'] = OH_conc
    
    # Iterative solution with mass conservation
    max_iterations = 50
    tolerance = 1e-12
    
    for iteration in range(max_iterations):
        old_free_concs = free_concs.copy()
        
        # Calculate complex formation
        I = engine.calculate_ionic_strength(free_concs)
        activities = engine.calculate_all_activities(free_concs, I, model=activity_model, temperature=temperature_c)
        complex_concs = engine.calculate_all_complexes(free_concs, activities, complexes)
        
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
        for complex_info in complexes:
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
    free_concs_molarity = {}
    for species, molality in free_concs.items():
        free_concs_molarity[species] = engine.molality_to_molarity(molality, density)
    
    # IMPORTANT: Recalculate complexes using final free concentrations
    # This ensures all complexes are calculated correctly with the converged free concentrations
    I = engine.calculate_ionic_strength(free_concs)
    activities = engine.calculate_all_activities(free_concs, I, model=activity_model, temperature=temperature_c)
    final_complex_concs = engine.calculate_all_complexes(free_concs, activities, complexes)
    
    complex_concs_molarity = {}
    for species, complex_data in final_complex_concs.items():
        if isinstance(complex_data, tuple):
            complex_conc = complex_data[0] if len(complex_data) > 0 else 0.0
        else:
            complex_conc = complex_data
        complex_concs_molarity[species] = engine.molality_to_molarity(complex_conc, density)
    
    # Calculate hydroxide speciation for heavy metals (separate from regular complexation)
    hydroxide_species_report = {}
    for species_name, total in all_species_totals.items():
        # Check if this is a metal with positive charge
        charge = 0
        if species_name.endswith('+++'):
            charge = 3
        elif species_name.endswith('++'):
            charge = 2
        elif species_name.endswith('+'):
            charge = 1
        if charge > 0 and hasattr(engine, 'calculate_metal_hydroxide_speciation'):
            # Use the current free concentration for hydroxide speciation (not total)
            current_free = free_concs_molarity.get(species_name, total)
            hydroxide_species = engine.calculate_metal_hydroxide_speciation(
                species_name, current_free, pH, temperature_c
            )
            hydroxide_species_report[species_name] = hydroxide_species
            
            # IMPORTANT: Use the residual free concentration from hydroxide speciation
            # The hydroxide speciation method returns the correct free concentration
            if species_name in hydroxide_species:
                # Replace the free concentration with the residual from hydroxide speciation
                free_concs_molarity[species_name] = hydroxide_species[species_name]
    
    # Calculate precipitation results
    precipitation_results = engine.calculate_precipitation(free_concs_molarity, activity_coeffs, solids, temperature_c)
    
    # Calculate final mass balances (in molarity)
    mass_balances = {}
    for species_name in all_species_totals:
        if species_name in free_concs_molarity:
            mass_balances[species_name] = {
                'total': all_species_totals[species_name],
                'free': free_concs_molarity[species_name],
                'complexed': all_species_totals[species_name] - free_concs_molarity[species_name]
            }
    
    return free_concs_molarity, complex_concs_molarity, mass_balances, hydroxide_species_report, density


def simple_phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=10, temperature_c=25.0, activity_model='davies'):
    """
    Simplified PHREEQC-matched speciation solver.
    Uses molality internally as per original workflow.
    """
    
    # Convert input molarity to molality for internal calculations
    density = engine.calculate_density(all_species_totals, temperature_c)
    all_species_molality = {}
    for species, conc in all_species_totals.items():
        all_species_molality[species] = engine.molarity_to_molality(conc, density)
    
    # Initialize with total concentrations (in molality)
    free_concs = all_species_molality.copy()
    
    # Calculate initial ionic strength (using molality)
    I = engine.calculate_ionic_strength(free_concs)
    
    # Calculate initial activity coefficients
    activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
    
    # Iterative solution using molality (simplified)
    for iteration in range(max_iter):
        # Calculate complexes (using molality)
        complex_concs = engine.calculate_all_complexes(free_concs, activity_coeffs, complexes, temperature_c)
        
        # Update free concentrations (mass balance in molality)
        new_free_concs = all_species_molality.copy()
        for complex_name, complex_conc in complex_concs.items():
            complex_info = next((c for c in complexes if c['product'] == complex_name), None)
            if complex_info:
                for reactant, stoichiometry in complex_info['reactants'].items():
                    if reactant in new_free_concs:
                        new_free_concs[reactant] -= stoichiometry * complex_conc
        
        # Check convergence
        max_change = 0.0
        for species in free_concs:
            if species in new_free_concs:
                change = abs(new_free_concs[species] - free_concs[species])
                max_change = max(max_change, change)
        
        free_concs = new_free_concs
        
        # Recalculate ionic strength and activity coefficients
        I = engine.calculate_ionic_strength(free_concs)
        activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
        
        if max_change < tol:
            break
    
    # Convert results back to molarity for output
    free_concs_molarity = {}
    for species, molality in free_concs.items():
        free_concs_molarity[species] = engine.molality_to_molarity(molality, density)
    
    complex_concs_molarity = {}
    for species, complex_data in complex_concs.items():
        if isinstance(complex_data, tuple):
            complex_conc = complex_data[0] if len(complex_data) > 0 else 0.0
        else:
            complex_conc = complex_data
        complex_concs_molarity[species] = engine.molality_to_molarity(complex_conc, density)
    
    # Calculate final mass balances (in molarity)
    mass_balances = {}
    for species_name in all_species_totals:
        if species_name in free_concs_molarity:
            mass_balances[species_name] = {
                'total': all_species_totals[species_name],
                'free': free_concs_molarity[species_name],
                'complexed': all_species_totals[species_name] - free_concs_molarity[species_name]
            }
    
    return free_concs_molarity, complex_concs_molarity, mass_balances, {}, density


# ========================================
# UTILITY FUNCTIONS - Exact same as original
# ========================================

def apply_charge_balance(totals, balancing_cations=None, balancing_anions=None):
    """Apply charge balance to totals."""
    # Calculate current charge balance
    total_positive = 0.0
    total_negative = 0.0
    
    for species, concentration in totals.items():
        # Simple charge detection
        if species.endswith('+++'):
            total_positive += 3 * concentration
        elif species.endswith('++'):
            total_positive += 2 * concentration
        elif species.endswith('+'):
            total_positive += concentration
        elif species.endswith('---'):
            total_negative += 3 * concentration
        elif species.endswith('--'):
            total_negative += 2 * concentration
        elif species.endswith('-'):
            total_negative += concentration
    
    charge_imbalance = total_positive - total_negative
    
    # If charge is already balanced, return as is
    if abs(charge_imbalance) < 1e-8:
        return totals, None, 0.0
    
    # Apply charge balance
    if charge_imbalance > 0:  # Need more anions
        if balancing_anions:
            for anion in balancing_anions:
                if anion in totals:
                    totals[anion] += charge_imbalance / anion.count('-')
                    return totals, anion, charge_imbalance / anion.count('-')
                else:
                    totals[anion] = charge_imbalance / anion.count('-')
                    return totals, anion, charge_imbalance / anion.count('-')
        else:
            # Default balancing anion
            totals['Cl-'] = totals.get('Cl-', 0.0) + charge_imbalance
            return totals, 'Cl-', charge_imbalance
    else:  # Need more cations
        if balancing_cations:
            for cation in balancing_cations:
                if cation in totals:
                    totals[cation] += abs(charge_imbalance) / cation.count('+')
                    return totals, cation, abs(charge_imbalance) / cation.count('+')
                else:
                    totals[cation] = abs(charge_imbalance) / cation.count('+')
                    return totals, cation, abs(charge_imbalance) / cation.count('+')
        else:
            # Default balancing cation
            totals['Na+'] = totals.get('Na+', 0.0) + abs(charge_imbalance)
            return totals, 'Na+', abs(charge_imbalance)


def partition_redox_pairs(totals, redox_config=None):
    """Partition redox pairs (e.g., Fe++/Fe+++, NO3-/NO2-) using Eh/pe or fixed ratio/total."""
    if redox_config is None:
        return totals
    
    # Example: Fe++/Fe+++ partitioning
    if 'Fe_total' in redox_config:
        Fe_total = redox_config['Fe_total']
        if 'Fe_ratio' in redox_config:
            ratio = redox_config['Fe_ratio']  # Fe++/Fe+++
            Fe2 = Fe_total * ratio / (1 + ratio)
            Fe3 = Fe_total / (1 + ratio)
            totals['Fe++'] = Fe2
            totals['Fe+++'] = Fe3
        elif 'Eh' in redox_config:
            # Use Nernst equation: Eh = E0 + (RT/nF) * ln([Fe+++]/[Fe++])
            E0 = 0.77  # V, standard for Fe++/Fe+++ at 25C
            n = 1
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            Fe3 = Fe_total * ratio / (1 + ratio)
            Fe2 = Fe_total / (1 + ratio)
            totals['Fe++'] = Fe2
            totals['Fe+++'] = Fe3
    
    return totals


def report_mass_and_charge_balance(results):
    """Report mass and charge balance results."""
    print("=== MASS AND CHARGE BALANCE REPORT ===")
    
    if 'free_concentrations' in results:
        free_concs = results['free_concentrations']
        total_positive = 0.0
        total_negative = 0.0
        
        for species, concentration in free_concs.items():
            if species.endswith('+++'):
                total_positive += 3 * concentration
            elif species.endswith('++'):
                total_positive += 2 * concentration
            elif species.endswith('+'):
                total_positive += concentration
            elif species.endswith('---'):
                total_negative += 3 * concentration
            elif species.endswith('--'):
                total_negative += 2 * concentration
            elif species.endswith('-'):
                total_negative += concentration
        
        print(f"Total positive charge: {total_positive:.6e}")
        print(f"Total negative charge: {total_negative:.6e}")
        print(f"Charge balance: {total_positive - total_negative:.6e}")
    
    if 'mass_balances' in results:
        print("\n=== MASS BALANCES ===")
        for species, balance in results['mass_balances'].items():
            print(f"{species}: Total={balance['total']:.6e}, Free={balance['free']:.6e}, Complexed={balance['complexed']:.6e}")


def precipitation_speciation_coupled_solver(engine, totals, pH, complexes, solids, activity_model='auto', max_iter=100, tol=1e-12, redox_config=None, temperature_c=25.0):
    """
    Coupled precipitation and speciation solver.
    
    Args:
        engine: Engine instance
        totals: Total concentrations
        pH: pH value
        complexes: Complex definitions
        solids: Solid definitions
        activity_model: Activity coefficient model
        max_iter: Maximum iterations
        tol: Tolerance
        redox_config: Redox configuration
        temperature_c: Temperature in Celsius
    
    Returns:
        Tuple of (free_concentrations, complex_concentrations, precipitation_results, mass_balances)
    """
    
    # Apply charge balance
    balanced_totals = apply_charge_balance(totals)
    
    # Partition redox pairs
    redox_totals = partition_redox_pairs(balanced_totals, redox_config)
    
    # Initialize
    free_concs = redox_totals.copy()
    
    for iteration in range(max_iter):
        # Calculate ionic strength and activity coefficients
        I = engine.calculate_ionic_strength(free_concs)
        activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
        
        # Calculate complexes
        complex_concs = engine.calculate_all_complexes(free_concs, activity_coeffs, complexes, temperature_c)
        
        # Calculate precipitation
        precipitation_results = engine.calculate_precipitation(free_concs, activity_coeffs, solids, temperature_c)
        
        # Update free concentrations
        new_free_concs = redox_totals.copy()
        
        # Subtract complexed species
        for complex_name, complex_conc in complex_concs.items():
            complex_info = next((c for c in complexes if c['product'] == complex_name), None)
            if complex_info:
                for reactant, stoichiometry in complex_info['reactants'].items():
                    if reactant in new_free_concs:
                        new_free_concs[reactant] -= stoichiometry * complex_conc
        
        # Subtract precipitated species
        for solid_name, precip_info in precipitation_results.items():
            if precip_info['saturated']:
                solid_info = next((s for s in solids if s['product'] == solid_name), None)
                if solid_info:
                    for reactant, stoichiometry in solid_info['reactants'].items():
                        if reactant in new_free_concs:
                            # Calculate precipitation amount based on stoichiometry
                            precip_amount = precip_info['iap'] / precip_info['ksp']
                            new_free_concs[reactant] -= stoichiometry * precip_amount
        
        # Check convergence
        max_change = 0.0
        for species in free_concs:
            if species in new_free_concs:
                change = abs(new_free_concs[species] - free_concs[species])
                max_change = max(max_change, change)
        
        free_concs = new_free_concs
        
        if max_change < tol:
            break
    
    # Calculate mass balances
    mass_balances = {}
    for species_name in redox_totals:
        if species_name in free_concs:
            mass_balances[species_name] = {
                'total': redox_totals[species_name],
                'free': free_concs[species_name],
                'complexed': redox_totals[species_name] - free_concs[species_name]
            }
    
    return free_concs, complex_concs, precipitation_results, mass_balances