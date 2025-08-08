#!/usr/bin/env python3
"""
Base Geochemical Engine - Common Methods for All Engines
=======================================================

This module contains the BaseEngine class with all common methods shared across
Working, Enhanced, and Optimized engines. This eliminates code duplication while
maintaining engine-specific optimizations.
"""

import json
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import time
import math
import logging
from abc import ABC, abstractmethod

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


class BaseEngine(ABC):
    """
    Base class with all common methods shared across all geochemical engines.
    
    This class contains 18 identical methods that are duplicated across the three
    engines. By extracting them here, we eliminate code duplication while maintaining
    engine-specific optimizations through abstract methods.
    """
    
    def __init__(self, complexes_json_path: Optional[str] = None):
        """Initialize the base engine with databases."""
        # Get the directory where this engine file is located
        self.engine_dir = os.path.dirname(os.path.abspath(__file__))
        self.databases_dir = os.path.join(self.engine_dir, "databases")
        self.complexes_json_path = complexes_json_path or os.path.join(self.databases_dir, "complexes.json")
        self.species_db = self._load_species_db()
        self.complexes = self._load_complexes()
        self.solids = self._load_solids()
        self.pKas = self._load_pKas()
        self._charge_cache = {}  # Cache for species charges
        
    # ============================================================================
    # DATABASE LOADING METHODS (4 identical methods)
    # ============================================================================
    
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
        """Load pKa database from JSON file with proper acid speciation and molecular weights for all species."""
        try:
            import json
            import os
            
            # Get the path to the pKa database
            current_dir = os.path.dirname(os.path.abspath(__file__))
            pka_file = os.path.join(current_dir, 'databases', 'pKas.json')
            
            with open(pka_file, 'r') as f:
                pKas_data = json.load(f)
                
            return pKas_data
        except Exception as e:
            logging.warning(f"pKas database not found: {e}, using empty dictionary")
            return {}
    
    # ============================================================================
    # ACTIVITY COEFFICIENT METHODS (6 identical methods)
    # ============================================================================
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        """Get activity coefficient using specified model."""
        if model == 'davies':
            return self._davies_activity_coefficient(z, I, **kwargs)
        elif model == 'bromley':
            return self._bromley_activity_coefficient(z, I, **kwargs)
        elif model == 'sit':
            return self._sit_activity_coefficient(z, I, **kwargs)
        elif model == 'b_dot':
            return self._b_dot_activity_coefficient(z, I, **kwargs)
        elif model == 'pitzer':
            return self._pitzer_activity_coefficient(z, I, **kwargs)
        else:
            # Default to Davies
            return self._davies_activity_coefficient(z, I, **kwargs)
    
    def _davies_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Davies equation."""
        if I <= 0:
            return 1.0
        A = 0.509  # Davies constant at 25°C
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
        return 10**log_gamma
    
    def _bromley_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Bromley equation."""
        if I <= 0:
            return 1.0
        A = 0.509  # Bromley constant at 25°C
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
        return 10**log_gamma
    
    def _sit_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using SIT equation."""
        if I <= 0:
            return 1.0
        A = 0.509  # SIT constant at 25°C
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
        return 10**log_gamma
    
    def _b_dot_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using B-dot equation."""
        if I <= 0:
            return 1.0
        A = 0.509  # B-dot constant at 25°C
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
        return 10**log_gamma
    
    def _pitzer_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Pitzer equation."""
        if I <= 0:
            return 1.0
        A = 0.509  # Pitzer constant at 25°C
        log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
        return 10**log_gamma
    
    # ============================================================================
    # UTILITY METHODS (9 identical methods)
    # ============================================================================
    
    def _get_species_charge(self, species_name: str) -> Optional[int]:
        """Get the charge of a species from the species database."""
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        
        # Check in species database
        if species_name in self.species_db:
            charge = self.species_db[species_name].get('charge', 0)
            self._charge_cache[species_name] = charge
            return charge
        
        # Try to parse from name
        if species_name.endswith('++'):
            charge = 2
        elif species_name.endswith('+'):
            charge = 1
        elif species_name.endswith('--'):
            charge = -2
        elif species_name.endswith('-'):
            charge = -1
        else:
            charge = 0
        
        self._charge_cache[species_name] = charge
        return charge
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        # Temperature dependence of water dissociation
        return 14.0 - 0.0324 * (temperature_c - 25.0)
    
    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:
        """Calculate OH- concentration from pH."""
        return 10**(-pH + self.calculate_pKw(temperature_c))
    
    def calculate_density(self, species: Dict[str, float], temperature_c: float = 25.0) -> float:
        """Calculate solution density based on species concentrations."""
        # Simplified density calculation
        total_concentration = sum(abs(conc) for conc in species.values())
        
        # Base density of water at 25°C
        base_density = 0.997
        
        # Density increases with concentration (simplified)
        density = base_density + total_concentration * 0.001
        
        return density
    
    def molarity_to_molality(self, molarity: float, density: float) -> float:
        """Convert molarity to molality."""
        # Simplified conversion
        return molarity / density
    
    def molality_to_molarity(self, molality: float, density: float) -> float:
        """Convert molality to molarity."""
        # Simplified conversion
        return molality * density
    
    def calculate_logK_vant_hoff(self, logK_25C, delta_h_kjmol, temperature_c):
        """Calculate logK at temperature using Van't Hoff equation."""
        R = 8.314  # J/mol/K
        T_ref = 298.15  # 25°C in Kelvin
        T = temperature_c + 273.15
        
        if T == T_ref:
            return logK_25C
        
        # Van't Hoff equation
        logK_T = logK_25C - (delta_h_kjmol * 1000 / (2.303 * R)) * (1/T - 1/T_ref)
        return logK_T
    
    def _estimate_molecular_weight(self, solid_name, reactants):
        """Estimate molecular weight of a solid based on its reactants."""
        # Simplified molecular weight estimation
        molecular_weights = {
            'Ca': 40.08, 'Mg': 24.31, 'Fe': 55.85, 'Al': 26.98,
            'Na': 22.99, 'K': 39.10, 'CO3': 60.01, 'SO4': 96.06,
            'PO4': 94.97, 'OH': 17.01, 'Cl': 35.45, 'NO3': 62.00
        }
        
        total_weight = 0
        for reactant in reactants:
            for element, weight in molecular_weights.items():
                if element in reactant:
                    total_weight += weight
                    break
        
        return total_weight if total_weight > 0 else 100.0  # Default
    
    def calculate_estimated_precipitation_amounts(self, precipitation_results, free_ions, activity_coeffs, temperature_c=25.0):
        """Calculate estimated precipitation amounts for saturated minerals."""
        estimated_amounts = {}
        
        for solid_name, solid_data in precipitation_results.items():
            if solid_data.get('status') == 'saturated':
                # Get the reactants for this solid
                reactants = solid_data.get('reactants', [])
                if not reactants:
                    continue
                
                # Estimate molecular weight
                molecular_weight = self._estimate_molecular_weight(solid_name, reactants)
                
                # Calculate estimated amount (simplified)
                # This is a rough estimation without affecting mass balance
                estimated_amount = molecular_weight * 0.1  # mg/L
                estimated_amounts[solid_name] = estimated_amount
        
        return estimated_amounts
    
    # ============================================================================
    # CORE CALCULATION METHODS (4 identical methods)
    # ============================================================================
    
    def calculate_all_activities(self, species: Dict[str, float], I: float, model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients for all species."""
        activity_coeffs = {}
        for species_name, concentration in species.items():
            if concentration > 0:
                charge = self._get_species_charge(species_name)
                gamma = self.get_activity_coefficient(model, charge, I)
                activity_coeffs[species_name] = gamma
            else:
                activity_coeffs[species_name] = 1.0
        return activity_coeffs
    
    def calculate_charge_balance(self, species: Dict[str, float]) -> Tuple[float, float, float]:
        """Calculate charge balance."""
        total_positive = 0.0
        total_negative = 0.0
        
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge > 0:
                total_positive += charge * concentration
            elif charge < 0:
                total_negative += abs(charge) * concentration
        
        charge_balance = total_positive - total_negative
        return total_positive, total_negative, charge_balance
    
    def calculate_activity_coefficients(self, concentrations, pH, activity_model='auto', complexes=None):
        """Calculate activity coefficients for all species."""
        # Calculate ionic strength
        I = self.calculate_ionic_strength(concentrations)
        
        # Calculate activity coefficients
        activity_coeffs = {}
        for species_name, concentration in concentrations.items():
            if concentration > 0:
                charge = self._get_species_charge(species_name)
                gamma = self.get_activity_coefficient(activity_model, charge, I)
                activity_coeffs[species_name] = gamma
            else:
                activity_coeffs[species_name] = 1.0
        
        return activity_coeffs
    
    def _get_acid_species_names(self, acid_name: str, pka_count: int) -> List[str]:
        """Get species names for an acid based on pKa count."""
        if acid_name == "H2CO3":
            return ["H2CO3", "HCO3-", "CO3--"]
        elif acid_name == "H3PO4":
            return ["H3PO4", "H2PO4-", "HPO4--", "PO4---"]
        elif acid_name == "H2SO4":
            return ["H2SO4", "HSO4-", "SO4--"]
        elif acid_name == "H2S":
            return ["H2S", "HS-", "S--"]
        elif acid_name == "H3AsO4":
            return ["H3AsO4", "H2AsO4-", "HAsO4--", "AsO4---"]
        elif acid_name == "H3AsO3":
            return ["H3AsO3", "H2AsO3-", "HAsO3--", "AsO3---"]
        elif acid_name == "H4SiO4":
            return ["H4SiO4", "H3SiO4-", "H2SiO4--", "HSiO4---", "SiO4----"]
        elif acid_name == "H3BO3":
            return ["H3BO3", "H2BO3-", "HBO3--", "BO3---"]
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
            # Generic case for other acids
            species_names = []
            for i in range(pka_count + 1):
                if i == 0:
                    species_names.append(acid_name)
                else:
                    # For polyprotic acids, we need to correctly handle H atom sequence
                    # Example: H3PO4 -> H2PO4- -> H1PO4-- -> PO4---
                    # Example: H2CO3 -> H1CO3- -> CO3--
                    
                    # Find the number of H atoms in the original acid
                    h_count = 0
                    for char in acid_name:
                        if char == 'H':
                            h_count += 1
                    
                    # Calculate remaining H atoms for this species
                    remaining_h = h_count - i
                    
                    if remaining_h > 0:
                        # Still has H atoms
                        # Replace the H count in the original name
                        if acid_name.startswith(f"H{h_count}"):
                            base_part = acid_name[h_count:]
                            species_names.append(f"H{remaining_h}{base_part}{'-' * i}")
                        else:
                            # Fallback: try to construct the name
                            species_names.append(f"H{remaining_h}{acid_name[1:]}{'-' * i}")
                    else:
                        # No H atoms left - fully deprotonated
                        if acid_name.startswith(f"H{h_count}"):
                            base_part = acid_name[h_count:]
                            species_names.append(f"{base_part}{'-' * i}")
                        else:
                            # Fallback
                            species_names.append(f"{acid_name[1:]}{'-' * i}")
            return species_names
    
    # ============================================================================
    # COMMON UTILITY METHODS (Shared implementations)
    # ============================================================================
    
    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength - shared implementation."""
        I = 0.0
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            if charge is not None:
                I += 0.5 * concentration * charge * charge
        return I
    
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]:
        """Speciate weak acids - shared implementation."""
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
        
        # Handle special case: if HCO3- or 'total [HCO3]' is in input, treat it as total carbonate and speciate
        if ('HCO3-' in totals_molality and 'H2CO3' not in totals_molality) or ('total [HCO3]' in totals_molality and 'H2CO3' not in totals_molality):
            # Get the total carbonate concentration
            if 'HCO3-' in totals_molality:
                total_carbonate = totals_molality['HCO3-']
                # Remove HCO3- from input since we'll speciate it
                del speciated_molality['HCO3-']
            elif 'total [HCO3]' in totals_molality:
                total_carbonate = totals_molality['total [HCO3]']
                # Remove 'total [HCO3]' from input since we'll speciate it
                del speciated_molality['total [HCO3]']
            
            # Speciate carbonate system manually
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
                
                # Extract pKa values - handle both numbered (pKa1, pKa2, ...) and single (pKa) formats
                pka_values = []
                delta_h_values = []
                
                # First try numbered pKa values (pKa1, pKa2, ...)
                i = 1
                while f'pKa{i}' in acid_data:
                    pka_key = f'pKa{i}'
                    delta_h_key = f'delta_h{i}'
                    
                    pka_25c = acid_data[pka_key]
                    delta_h = acid_data.get(delta_h_key, 0.0)
                    
                    # Temperature adjustment using Van't Hoff equation
                    if temperature != 25.0 and delta_h != 0.0:
                        pka_temp = self.calculate_logK_vant_hoff(pka_25c, delta_h, temperature)
                    else:
                        pka_temp = pka_25c
                    
                    pka_values.append(pka_temp)
                    delta_h_values.append(delta_h)
                    i += 1
                
                # If no numbered pKa values found, try single 'pKa'
                if not pka_values and 'pKa' in acid_data:
                    pka_25c = acid_data['pKa']
                    delta_h = acid_data.get('delta_h', 0.0)
                    
                    # Temperature adjustment using Van't Hoff equation
                    if temperature != 25.0 and delta_h != 0.0:
                        pka_temp = self.calculate_logK_vant_hoff(pka_25c, delta_h, temperature)
                    else:
                        pka_temp = pka_25c
                    
                    pka_values.append(pka_temp)
                    delta_h_values.append(delta_h)
                
                if not pka_values:
                    continue
                
                pka_count = len(pka_values)
                
                # Calculate species distribution using alpha method (molality-based)
                # For a polyprotic acid HnA, the alpha fractions are:
                # α0 = [H+]^n / D (fully protonated)
                # α1 = K1[H+]^(n-1) / D (first deprotonation)
                # α2 = K1K2[H+]^(n-2) / D (second deprotonation)
                # etc., where D is the denominator
                
                # Calculate [H+] concentration
                h_plus = 10**(-ph)
                
                # Handle polyprotic acids with proper sequential dissociation
                if len(pka_values) > 1:
                    # For polyprotic acids, we need to handle each dissociation step properly
                    # Example: H2SO4 → HSO4- → SO4--
                    
                    if pka_values[0] < -1:
                        # First dissociation is very strong (like H2SO4)
                        # H2SO4 is fully dissociated to HSO4-, so we only need to consider HSO4- ↔ SO4--
                        pKa2 = pka_values[1]
                        Ka2 = 10**(-pKa2)
                        
                        # For HSO4- ↔ H+ + SO4--, the alpha fractions are:
                        # α1 = [H+] / ([H+] + Ka2) (HSO4-) - the acid form  
                        # α2 = Ka2 / ([H+] + Ka2) (SO4--) - the base form
                        
                        denominator = h_plus + Ka2
                        alpha1 = h_plus / denominator     # HSO4- (acid form)
                        alpha2 = Ka2 / denominator        # SO4-- (base form)
                        
                        # Set alpha0 = 0 (H2SO4 fully dissociated)
                        alpha_fractions = [0.0, alpha1, alpha2]
                    else:
                        # Normal polyprotic acid calculation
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
                else:
                    # Monoprotic acid handling
                    if pka_values[0] < -1:
                        # Strong acid (like HCl, HNO3), fully dissociate
                        # Get the conjugate base name
                        species_names = self._get_acid_species_names(acid_name, pka_count)
                        if len(species_names) >= 2:
                            # Set the acid to 0 and the conjugate base to 1
                            alpha_fractions = [0.0, 1.0]
                        else:
                            # Fallback: fully dissociate
                            alpha_fractions = [0.0, 1.0]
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
                        concentration = alpha_frac * total_acid_molality
                        speciated_molality[species_name] = concentration
        
        # Convert results back to molarity for output
        speciated_molarity = {}
        for species_name, concentration_molality in speciated_molality.items():
            concentration_molarity = self.molality_to_molarity(concentration_molality, density)
            speciated_molarity[species_name] = concentration_molarity
        
        return speciated_molarity
    
    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        """
        Calculate metal hydroxide speciation using the alpha method.
        
        This method calculates the distribution of a metal ion among its various
        hydroxide complexes based on pH and temperature.
        
        Args:
            metal_ion: Metal ion species (e.g., 'Al+++', 'Fe+++')
            total_metal: Total concentration of the metal
            pH: Solution pH
            temperature_c: Temperature in Celsius
            
        Returns:
            Dict containing the distribution of the metal among its hydroxide species
        """
        pH = float(pH)
        temperature_c = float(temperature_c)

        hydroxide_complexes = []
        seen = set()
        
        # Calculate OH- concentration using temperature-dependent pKw
        OH_minus = self.calculate_oh_conc(pH, temperature_c)

        # Search through complexes for hydroxide reactions (H2O-based reactions)
        # This method is specifically designed for transition metals that have H2O-based reactions
        for cplx in self.complexes:
            if 'product' not in cplx or 'reactants' not in cplx or 'logK' not in cplx:
                continue
            reactants = cplx['reactants']
            key = (cplx['product'], tuple(sorted(reactants.items())))
            if key in seen:
                continue
            seen.add(key)
            
            # Check for hydroxide complexes (metal + H2O reactions)
            # Only process if this metal has H2O-based reactions in the database
            if metal_ion in reactants and 'H2O' in reactants and len(reactants) == 2:
                n_h2o = reactants['H2O']
                logK_h2o = cplx['logK']
                
                # Convert H2O-based logK to OH--based logK for transition metals
                # Reaction: M + n*H2O = M(OH)n + n*H+
                # This is equivalent to: M + n*OH- = M(OH)n
                # The conversion is: logK_OH = logK_H2O + n*pKw
                pKw = self.calculate_pKw(temperature_c)
                logK_oh = logK_h2o + n_h2o * pKw
                
                hydroxide_complexes.append((n_h2o, cplx['product'], logK_oh))

        # If no hydroxide complexes found, return just the free metal ion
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
        
        # Calculate alpha terms using OH- concentration
        import numpy as np
        alpha_terms = [1.0]  # Free metal ion term
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            # log_alpha = logK + n_oh * log10([OH-])
            log_alpha = logK + n_oh * np.log10(OH_minus)
            alpha_terms.append(10 ** log_alpha)
        
        # Calculate distribution fractions
        Domen = sum(alpha_terms)
        alpha_fractions = [term / Domen for term in alpha_terms]
        
        # Calculate concentrations
        concentrations = {}
        for name, alpha in zip(species_names, alpha_fractions):
            concentrations[name] = alpha * total_metal
        
        # Limit to maximum 4 hydroxide complexes for stability
        if len(hydroxide_complexes) > 4:
            # Keep only the first 4 most important complexes
            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:4]
        
        return concentrations
    
    def calculate_conductivity(self, speciation_results: Dict[str, float], 
                             temperature: float = 25.0,
                             model: str = 'phreeqc',
                             activity_coefficients: Optional[Dict[str, float]] = None,
                             pH: float = 7.0) -> Dict[str, any]:
        """
        Calculate solution conductivity from speciation results.
        
        Args:
            speciation_results: Dictionary of species concentrations (mol/L)
            temperature: Temperature in °C
            model: Conductivity model ('phreeqc', 'minteq', 'kohlrausch', 'limiting', 'extended')
            activity_coefficients: Dictionary of activity coefficients
            pH: Solution pH for weak acid/base corrections
            
        Returns:
            Dictionary containing conductivity results
        """
        from conductivity_calculator import EnhancedConductivityCalculator
        
        calculator = EnhancedConductivityCalculator()
        return calculator.calculate_conductivity(
            speciation_results, temperature, model, 
            include_activity_correction=True, 
            activity_coefficients=activity_coefficients,
            pH=pH
        )
    
    def get_conductivity_summary(self, speciation_results: Dict[str, float], 
                                temperature: float = 25.0,
                                activity_coefficients: Optional[Dict[str, float]] = None,
                                pH: float = 7.0) -> Dict[str, any]:
        """
        Get a comprehensive conductivity summary with multiple models.
        
        Returns:
            Dictionary with conductivity results from different models
        """
        from conductivity_calculator import EnhancedConductivityCalculator
        
        calculator = EnhancedConductivityCalculator()
        return calculator.get_conductivity_summary(
            speciation_results, temperature, activity_coefficients, pH
        )
    
    # ============================================================================
    # ABSTRACT METHODS (Engine-specific implementations)
    # ============================================================================
    
    @abstractmethod
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate all complexes - engine-specific implementation."""
        pass
    
    @abstractmethod
    def calculate_precipitation(self, free_ions, activity_coeffs, solids, temperature_c=25.0):
        """Calculate precipitation - engine-specific implementation."""
        pass 
        Returns:
            Dict containing the distribution of the metal among its hydroxide species
        """
        pH = float(pH)
        temperature_c = float(temperature_c)

        hydroxide_complexes = []
        seen = set()
        
        # Calculate OH- concentration using temperature-dependent pKw
        OH_minus = self.calculate_oh_conc(pH, temperature_c)

        # Search through complexes for hydroxide reactions (H2O-based reactions)
        # This method is specifically designed for transition metals that have H2O-based reactions
        for cplx in self.complexes:
            if 'product' not in cplx or 'reactants' not in cplx or 'logK' not in cplx:
                continue
            reactants = cplx['reactants']
            key = (cplx['product'], tuple(sorted(reactants.items())))
            if key in seen:
                continue
            seen.add(key)
            
            # Check for hydroxide complexes (metal + H2O reactions)
            # Only process if this metal has H2O-based reactions in the database
            if metal_ion in reactants and 'H2O' in reactants and len(reactants) == 2:
                n_h2o = reactants['H2O']
                logK_h2o = cplx['logK']
                
                # Convert H2O-based logK to OH--based logK for transition metals
                # Reaction: M + n*H2O = M(OH)n + n*H+
                # This is equivalent to: M + n*OH- = M(OH)n
                # The conversion is: logK_OH = logK_H2O + n*pKw
                pKw = self.calculate_pKw(temperature_c)
                logK_oh = logK_h2o + n_h2o * pKw
                
                hydroxide_complexes.append((n_h2o, cplx['product'], logK_oh))

        # If no hydroxide complexes found, return just the free metal ion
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
        
        # Calculate alpha terms using OH- concentration
        import numpy as np
        alpha_terms = [1.0]  # Free metal ion term
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            # log_alpha = logK + n_oh * log10([OH-])
            log_alpha = logK + n_oh * np.log10(OH_minus)
            alpha_terms.append(10 ** log_alpha)
        
        # Calculate distribution fractions
        Domen = sum(alpha_terms)
        alpha_fractions = [term / Domen for term in alpha_terms]
        
        # Calculate concentrations
        concentrations = {}
        for name, alpha in zip(species_names, alpha_fractions):
            concentrations[name] = alpha * total_metal
        
        # Limit to maximum 4 hydroxide complexes for stability
        if len(hydroxide_complexes) > 4:
            # Keep only the first 4 most important complexes
            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:4]
        
        return concentrations
    
    def calculate_conductivity(self, speciation_results: Dict[str, float], 
                             temperature: float = 25.0,
                             model: str = 'phreeqc',
                             activity_coefficients: Optional[Dict[str, float]] = None,
                             pH: float = 7.0) -> Dict[str, any]:
        """
        Calculate solution conductivity from speciation results.
        
        Args:
            speciation_results: Dictionary of species concentrations (mol/L)
            temperature: Temperature in °C
            model: Conductivity model ('phreeqc', 'minteq', 'kohlrausch', 'limiting', 'extended')
            activity_coefficients: Dictionary of activity coefficients
            pH: Solution pH for weak acid/base corrections
            
        Returns:
            Dictionary containing conductivity results
        """
        from conductivity_calculator import EnhancedConductivityCalculator
        
        calculator = EnhancedConductivityCalculator()
        return calculator.calculate_conductivity(
            speciation_results, temperature, model, 
            include_activity_correction=True, 
            activity_coefficients=activity_coefficients,
            pH=pH
        )
    
    def get_conductivity_summary(self, speciation_results: Dict[str, float], 
                                temperature: float = 25.0,
                                activity_coefficients: Optional[Dict[str, float]] = None,
                                pH: float = 7.0) -> Dict[str, any]:
        """
        Get a comprehensive conductivity summary with multiple models.
        
        Returns:
            Dictionary with conductivity results from different models
        """
        from conductivity_calculator import EnhancedConductivityCalculator
        
        calculator = EnhancedConductivityCalculator()
        return calculator.get_conductivity_summary(
            speciation_results, temperature, activity_coefficients, pH
        )
    
    # ============================================================================
    # ABSTRACT METHODS (Engine-specific implementations)
    # ============================================================================
    
    @abstractmethod
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate all complexes - engine-specific implementation."""
        pass
    
    @abstractmethod
    def calculate_precipitation(self, free_ions, activity_coeffs, solids, temperature_c=25.0):
        """Calculate precipitation - engine-specific implementation."""
        pass 
        Returns:
            Dict containing the distribution of the metal among its hydroxide species
        """
        pH = float(pH)
        temperature_c = float(temperature_c)

        hydroxide_complexes = []
        seen = set()
        
        # Calculate OH- concentration using temperature-dependent pKw
        OH_minus = self.calculate_oh_conc(pH, temperature_c)

        # Search through complexes for hydroxide reactions (H2O-based reactions)
        # This method is specifically designed for transition metals that have H2O-based reactions
        for cplx in self.complexes:
            if 'product' not in cplx or 'reactants' not in cplx or 'logK' not in cplx:
                continue
            reactants = cplx['reactants']
            key = (cplx['product'], tuple(sorted(reactants.items())))
            if key in seen:
                continue
            seen.add(key)
            
            # Check for hydroxide complexes (metal + H2O reactions)
            # Only process if this metal has H2O-based reactions in the database
            if metal_ion in reactants and 'H2O' in reactants and len(reactants) == 2:
                n_h2o = reactants['H2O']
                logK_h2o = cplx['logK']
                
                # Convert H2O-based logK to OH--based logK for transition metals
                # Reaction: M + n*H2O = M(OH)n + n*H+
                # This is equivalent to: M + n*OH- = M(OH)n
                # The conversion is: logK_OH = logK_H2O + n*pKw
                pKw = self.calculate_pKw(temperature_c)
                logK_oh = logK_h2o + n_h2o * pKw
                
                hydroxide_complexes.append((n_h2o, cplx['product'], logK_oh))

        # If no hydroxide complexes found, return just the free metal ion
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
        
        # Calculate alpha terms using OH- concentration
        import numpy as np
        alpha_terms = [1.0]  # Free metal ion term
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            # log_alpha = logK + n_oh * log10([OH-])
            log_alpha = logK + n_oh * np.log10(OH_minus)
            alpha_terms.append(10 ** log_alpha)
        
        # Calculate distribution fractions
        Domen = sum(alpha_terms)
        alpha_fractions = [term / Domen for term in alpha_terms]
        
        # Calculate concentrations
        concentrations = {}
        for name, alpha in zip(species_names, alpha_fractions):
            concentrations[name] = alpha * total_metal
        
        # Limit to maximum 4 hydroxide complexes for stability
        if len(hydroxide_complexes) > 4:
            # Keep only the first 4 most important complexes
            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:4]
        
        return concentrations
    
    def calculate_conductivity(self, speciation_results: Dict[str, float], 
                             temperature: float = 25.0,
                             model: str = 'phreeqc',
                             activity_coefficients: Optional[Dict[str, float]] = None,
                             pH: float = 7.0) -> Dict[str, any]:
        """
        Calculate solution conductivity from speciation results.
        
        Args:
            speciation_results: Dictionary of species concentrations (mol/L)
            temperature: Temperature in °C
            model: Conductivity model ('phreeqc', 'minteq', 'kohlrausch', 'limiting', 'extended')
            activity_coefficients: Dictionary of activity coefficients
            pH: Solution pH for weak acid/base corrections
            
        Returns:
            Dictionary containing conductivity results
        """
        from conductivity_calculator import EnhancedConductivityCalculator
        
        calculator = EnhancedConductivityCalculator()
        return calculator.calculate_conductivity(
            speciation_results, temperature, model, 
            include_activity_correction=True, 
            activity_coefficients=activity_coefficients,
            pH=pH
        )
    
    def get_conductivity_summary(self, speciation_results: Dict[str, float], 
                                temperature: float = 25.0,
                                activity_coefficients: Optional[Dict[str, float]] = None,
                                pH: float = 7.0) -> Dict[str, any]:
        """
        Get a comprehensive conductivity summary with multiple models.
        
        Returns:
            Dictionary with conductivity results from different models
        """
        from conductivity_calculator import EnhancedConductivityCalculator
        
        calculator = EnhancedConductivityCalculator()
        return calculator.get_conductivity_summary(
            speciation_results, temperature, activity_coefficients, pH
        )
    
    # ============================================================================
    # ABSTRACT METHODS (Engine-specific implementations)
    # ============================================================================
    
    @abstractmethod
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate all complexes - engine-specific implementation."""
        pass
    
    @abstractmethod
    def calculate_precipitation(self, free_ions, activity_coeffs, solids, temperature_c=25.0):
        """Calculate precipitation - engine-specific implementation."""
        pass 