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

class Engine:
    """
    Clean, single-class geochemical engine with exact same workflow as original.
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
                    "pKa1": 1.99,      # HSO4- <-> H+ + SO4-- (only second dissociation)
                    "delta_h1": 2.0,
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
                alpha_terms = [1.0]  # First term is always 1 (fully protonated form)
                
                for i, pka in enumerate(pka_values):
                    # Calculate alpha term for this deprotonation step
                    # alpha = 10^(i*pH - sum of pKa values up to this step)
                    sum_pka = sum(pka_values[:i+1])
                    log_alpha = i * ph - sum_pka
                    alpha_terms.append(10 ** log_alpha)
                
                # Normalize alpha terms
                total_alpha = sum(alpha_terms)
                alpha_fractions = [term / total_alpha for term in alpha_terms]
                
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
    
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate complex formation using activities (molality × activity coefficient)."""
        complex_concentrations = {}
        
        for complex_info in complexes:
            product = complex_info['product']
            reactants = complex_info['reactants']
            logK = complex_info['logK']
            
            # Temperature adjustment
            if 'delta_h' in complex_info and complex_info['delta_h'] is not None:
                logK = self.calculate_logK_vant_hoff(logK, complex_info['delta_h'], temperature_c)
            
            # Calculate complex concentration using activities
            K = 10 ** logK
            complex_conc = K
            
            # Multiply by reactant activities (concentration × activity coefficient)
            for reactant, stoichiometry in reactants.items():
                if reactant in free_ions and reactant in activity_coeffs:
                    # Use activity = concentration × activity coefficient
                    activity = free_ions[reactant] * activity_coeffs[reactant]
                    
                    # Protect against overflow in power calculation
                    try:
                        if stoichiometry > 0 and activity > 0:
                            # Use log-space calculation to avoid overflow
                            log_activity = math.log(activity)
                            log_power = log_activity * stoichiometry
                            if log_power > 700:  # Prevent overflow (e^700 is very large)
                                complex_conc = 0
                                break
                            complex_conc *= math.exp(log_power)
                        else:
                            complex_conc = 0
                            break
                    except (OverflowError, ValueError):
                        complex_conc = 0
                        break
                else:
                    complex_conc = 0
                    break
            
            if complex_conc > 0:
                complex_concentrations[product] = complex_conc
        
        return complex_concentrations
    
    def calculate_precipitation(self, free_ions, activity_coeffs, solids):
        """Calculate solid precipitation."""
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
            for ion, stoichiometry in ions.items():
                if ion in free_ions and ion in activity_coeffs:
                    iap *= (free_ions[ion] * activity_coeffs[ion]) ** stoichiometry
                else:
                    iap = 0
                    break
            
            if iap > 0:
                ksp = 10 ** solubility_product
                if iap > ksp:
                    # Precipitation occurs
                    precipitation_results[solid_name] = {
                        'saturated': True,
                        'iap': iap,
                        'ksp': ksp,
                        'saturation_index': math.log10(iap / ksp)
                    }
                else:
                    precipitation_results[solid_name] = {
                        'saturated': False,
                        'iap': iap,
                        'ksp': ksp,
                        'saturation_index': math.log10(iap / ksp)
                    }
        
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
            
            # Check for hydroxide complexes (metal + H2O reactions)
            if metal_ion in reactants and 'H2O' in reactants and len(reactants) == 2:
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


# ========================================
# SOLVER FUNCTIONS - Exact same as original
# ========================================

def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=100, activity_model='auto', balancing_cations=None, balancing_anions=None, redox_config=None, temperature_c=25.0):
    """
    PHREEQC-matched speciation solver with mass conservation.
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
    
    # Iterative solution using molality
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
    for species, molality in complex_concs.items():
        complex_concs_molarity[species] = engine.molality_to_molarity(molality, density)
    
    # Calculate final mass balances (in molarity)
    mass_balances = {}
    for species_name in all_species_totals:
        if species_name in free_concs_molarity:
            mass_balances[species_name] = {
                'total': all_species_totals[species_name],
                'free': free_concs_molarity[species_name],
                'complexed': all_species_totals[species_name] - free_concs_molarity[species_name]
            }
    
    return free_concs_molarity, complex_concs_molarity, mass_balances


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
    for species, molality in complex_concs.items():
        complex_concs_molarity[species] = engine.molality_to_molarity(molality, density)
    
    # Calculate final mass balances (in molarity)
    mass_balances = {}
    for species_name in all_species_totals:
        if species_name in free_concs_molarity:
            mass_balances[species_name] = {
                'total': all_species_totals[species_name],
                'free': free_concs_molarity[species_name],
                'complexed': all_species_totals[species_name] - free_concs_molarity[species_name]
            }
    
    return free_concs_molarity, complex_concs_molarity, mass_balances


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
    
    # Apply charge balance if needed
    if abs(charge_imbalance) > 1e-12:
        if charge_imbalance > 0 and balancing_anions:
            # Need negative charge
            for anion in balancing_anions:
                if anion in totals:
                    totals[anion] += charge_imbalance
                    break
        elif charge_imbalance < 0 and balancing_cations:
            # Need positive charge
            for cation in balancing_cations:
                if cation in totals:
                    totals[cation] += abs(charge_imbalance)
                    break
    
    return totals


def partition_redox_pairs(totals, redox_config=None):
    """Partition redox pairs based on configuration."""
    if not redox_config:
        return totals
    
    partitioned = totals.copy()
    
    for redox_pair in redox_config:
        oxidized = redox_pair['oxidized']
        reduced = redox_pair['reduced']
        ratio = redox_pair.get('ratio', 0.5)
        
        if oxidized in totals and reduced in totals:
            total_concentration = totals[oxidized] + totals[reduced]
            partitioned[oxidized] = total_concentration * ratio
            partitioned[reduced] = total_concentration * (1 - ratio)
    
    return partitioned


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
    """Coupled precipitation and speciation solver."""
    # Apply charge balance
    balanced_totals = apply_charge_balance(totals)
    
    # Partition redox pairs
    redox_totals = partition_redox_pairs(balanced_totals, redox_config)
    
    # Solve speciation
    free_concs, complex_concs, mass_balances = phreeqc_matched_speciation_solver(
        engine, redox_totals, pH, complexes, solids, tol, max_iter, activity_model, 
        temperature_c=temperature_c
    )
    
    # Calculate precipitation
    I = engine.calculate_ionic_strength(free_concs)
    activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
    precipitation_results = engine.calculate_precipitation(free_concs, activity_coeffs, solids)
    
    return {
        'free_concentrations': free_concs,
        'complex_concentrations': complex_concs,
        'mass_balances': mass_balances,
        'precipitation_results': precipitation_results,
        'ionic_strength': I,
        'activity_coefficients': activity_coeffs
    } 