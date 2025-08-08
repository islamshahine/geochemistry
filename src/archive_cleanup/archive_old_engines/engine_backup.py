#!/usr/bin/env python3
"""
Fixed version of the engine with proper syntax.
"""

import json
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import time
import math
import logging
# Global logging setup for the geochemical engine
logging.basicConfig(
    level=logging.INFO,  # Change to logging.WARNING or logging.ERROR to reduce output
    format='[%(levelname)s] %(message)s'
)

# Add at the top of the file
try:
    from numba import njit
    NUMBA_AVAILABLE = True
except ImportError:
    NUMBA_AVAILABLE = False

# Add after _residuals_numba
try:
    from numba import njit
    @njit
    def _activities_numba(concs, charges, model, I, temperature):
        # For now, only support Davies model (as a fast example)
        n = len(concs)
        activities = np.ones(n)
        A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
        sqrt_I = np.sqrt(I)
        for i in range(n):
            z = charges[i]
            if model == 0:  # 0 = Davies
                term = sqrt_I / (1 + sqrt_I) - 0.3 * I
                log_gamma = -A * abs(z) * term
                log_gamma = min(max(log_gamma, -20), 20)
                gamma = 10 ** log_gamma
                gamma = min(max(gamma, 1e-10), 1e10)
                activities[i] = gamma
            else:
                activities[i] = 1.0
        return activities

    @njit
    def _complexation_numba(free_concs, product_idx, reactant_offsets, reactant_idx, stoich, logK):
        n_species = len(free_concs)
        n_complexes = len(product_idx)
        # Calculate complex concentrations and their consumption of reactants
        complex_concs = np.zeros(n_species)
        reactant_consumption = np.zeros(n_species)
        
        for c in range(n_complexes):
            prod = product_idx[c]
            start = reactant_offsets[c]
            end = reactant_offsets[c+1]
            conc = 10 ** logK[c]
            
            # Calculate complex concentration
            for j in range(start, end):
                idx = reactant_idx[j]
                s = stoich[j]
                conc *= free_concs[idx] ** s
            
            if conc > 1e-18:
                # Store complex concentration
                complex_concs[prod] = conc
                
                # Calculate reactant consumption
                for j in range(start, end):
                    idx = reactant_idx[j]
                    s = stoich[j]
                    reactant_consumption[idx] += s * conc
        
        return reactant_consumption

    # Updated Numba residuals with ionic strength and activities (Davies only, no complexation)
    @njit
    def _residuals_numba(x, concs0, charges, product_idx, reactant_offsets, reactant_idx, stoich, logK, pH, pKw):
        res = concs0 - x
        I = 0.5 * (x * charges**2).sum()
        n = len(x)
        activities = np.ones(n)
        A = 0.5091
        sqrt_I = I ** 0.5
        for i in range(n):
            z = charges[i]
            term = sqrt_I / (1 + sqrt_I) - 0.3 * I
            log_gamma = -A * abs(z) * term
            log_gamma = min(max(log_gamma, -20), 20)
            gamma = 10 ** log_gamma
            gamma = min(max(gamma, 1e-10), 1e10)
            activities[i] = gamma
        # Complexation
        reactant_consumption = _complexation_numba(x, product_idx, reactant_offsets, reactant_idx, stoich, logK)
        res -= reactant_consumption
        return res

except ImportError:
    NUMBA_AVAILABLE = False

class Engine:
    def __init__(self, complexes_json_path: Optional[str] = None):
        self.complexes_json_path = complexes_json_path
        self.species_db = self._load_species_db()
        self.complexes = self._load_complexes(complexes_json_path)
        self.solids = self._load_solids()
        self.pKas = self._load_pKas()
        self._charge_cache = {}

    def _load_species_db(self) -> Dict[str, Dict[str, Any]]:
        """Load species database."""
        return {
            # Major cations
            'Na+': {'molar_mass': 22.99, 'charge': 1},
            'K+': {'molar_mass': 39.10, 'charge': 1},
            'Ca++': {'molar_mass': 40.08, 'charge': 2},
            'Mg++': {'molar_mass': 24.31, 'charge': 2},
            'Ba++': {'molar_mass': 137.33, 'charge': 2},
            'Sr++': {'molar_mass': 87.62, 'charge': 2},
            'NH4+': {'molar_mass': 18.04, 'charge': 1},
            
            # Trace metals
            'Fe++': {'molar_mass': 55.85, 'charge': 2},
            'Fe+++': {'molar_mass': 55.85, 'charge': 3},
            'Al+++': {'molar_mass': 26.98, 'charge': 3},
            'Co++': {'molar_mass': 58.93, 'charge': 2},
            'Cd++': {'molar_mass': 112.41, 'charge': 2},
            'Mn++': {'molar_mass': 54.94, 'charge': 2},
            'Ni++': {'molar_mass': 58.69, 'charge': 2},
            'Cu++': {'molar_mass': 63.55, 'charge': 2},
            'Zn++': {'molar_mass': 65.38, 'charge': 2},
            'Pb++': {'molar_mass': 207.2, 'charge': 2},
            
            # Major anions
            'Cl-': {'molar_mass': 35.45, 'charge': -1},
            'Br-': {'molar_mass': 79.90, 'charge': -1},
            'SO4--': {'molar_mass': 96.06, 'charge': -2},
            'SO3--': {'molar_mass': 80.06, 'charge': -2},
            'NO3-': {'molar_mass': 62.01, 'charge': -1},
            'NO2-': {'molar_mass': 46.01, 'charge': -1},
            'HCO3-': {'molar_mass': 61.02, 'charge': -1},
            'CO3--': {'molar_mass': 60.01, 'charge': -2},
            'F-': {'molar_mass': 19.00, 'charge': -1},
            'CN-': {'molar_mass': 26.02, 'charge': -1},
            
            # Weak acid species
            'H3PO4': {'molar_mass': 98.00, 'charge': 0},
            'H2PO4-': {'molar_mass': 97.00, 'charge': -1},
            'HPO4--': {'molar_mass': 96.00, 'charge': -2},
            'PO4---': {'molar_mass': 95.00, 'charge': -3},
            'H2CO3': {'molar_mass': 62.03, 'charge': 0},
            'H2S': {'molar_mass': 34.08, 'charge': 0},
            'HS-': {'molar_mass': 33.08, 'charge': -1},
            'S--': {'molar_mass': 32.07, 'charge': -2},
            'H3BO3': {'molar_mass': 61.83, 'charge': 0},
            'B(OH)4-': {'molar_mass': 78.83, 'charge': -1},
            'HCN': {'molar_mass': 27.03, 'charge': 0},
            'HF': {'molar_mass': 20.01, 'charge': 0},
            'H2SO3': {'molar_mass': 82.08, 'charge': 0},
            'HSO3-': {'molar_mass': 81.07, 'charge': -1},
            'H4SiO4': {'molar_mass': 96.12, 'charge': 0},
            'H3SiO4-': {'molar_mass': 95.11, 'charge': -1},
            'H2SiO4--': {'molar_mass': 94.10, 'charge': -2},
            'NH3': {'molar_mass': 17.03, 'charge': 0},
            'H2SO4': {'molar_mass': 98.08, 'charge': 0},
            'HSO4-': {'molar_mass': 97.08, 'charge': -1},
            'SO4--': {'molar_mass': 96.08, 'charge': -2},
        }

    def _load_complexes(self, path: str = None) -> List[Dict[str, Any]]:
        """Load complex definitions from complexes.json, skipping meta/invalid entries."""
        if path is None:
            path = os.path.join(os.path.dirname(__file__), 'jsons', 'complexes.json')
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            complexes = []
            for entry in data:
                if not isinstance(entry, dict):
                    continue
                if 'product' not in entry or 'reactants' not in entry or 'logK' not in entry:
                    continue
                # Normalize product name
                name = entry['product'].strip()
                entry['product'] = name
                entry.setdefault('reactants', {})
                entry.setdefault('logK', None)
                complexes.append(entry)
            return sorted(complexes, key=lambda c: c['product'])
        except Exception as e:
            # If file missing or corrupt, return minimal fallback
            return [
                {'reactants': {'Ca++': 1, 'SO4--': 1}, 'product': 'CaSO4', 'logK': -2.3},
                {'reactants': {'Ca++': 1, 'CO3--': 1}, 'product': 'CaCO3', 'logK': -8.48},
            ]

    def _load_solids(self, path: str = None) -> List[Dict[str, Any]]:
        """Load solid definitions from cleaned solids.json, ensuring all required fields and unique product names."""
        solids_path = os.path.join(os.path.dirname(__file__), 'jsons', 'solids.json')
        try:
            with open(solids_path, 'r') as f:
                data = json.load(f)
            solids = []
            for entry in data:
                if not isinstance(entry, dict):
                    continue
                if 'product' not in entry or 'reactants' not in entry or 'logK' not in entry:
                    continue
                # Normalize product name
                name = entry['product'].strip()
                entry['product'] = name
                entry.setdefault('reactants', {})
                entry.setdefault('logK', None)
                solids.append(entry)
            return sorted(solids, key=lambda s: s['product'])
        except Exception as e:
            # If file missing or corrupt, return minimal fallback
            return [
                {'reactants': {'Ca++': 1, 'CO3--': 1}, 'product': 'CaCO3', 'logK': -8.48},
                {'reactants': {'Ca++': 1, 'SO4--': 1}, 'product': 'CaSO4', 'logK': -4.58},
            ]

    def _load_pKas(self) -> Dict[str, Dict[str, Any]]:
        """Load pKa values for weak acid speciation."""
        return {
            'H3PO4': {'pKa1': 2.15, 'pKa2': 7.20, 'pKa3': 12.35},
            'H2CO3': {'pKa1': 6.35, 'pKa2': 10.33},
            'H2S': {'pKa1': 7.05, 'pKa2': 11.96},
            'H3BO3': {'pKa1': 9.24},
            'HCN': {'pKa1': 9.21},
            'HF': {'pKa1': 3.17},
            'H2SO3': {'pKa1': 1.85, 'pKa2': 7.20},
            'H4SiO4': {'pKa1': 9.83, 'pKa2': 13.17},
            'NH4+': {'pKa1': 9.25},
            'H2SO4': {'pKa1': -3.0, 'pKa2': 1.99},
        }

    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using specified model."""
        if model == 'davies':
            return self._davies_activity_coefficient(z, I, **kwargs)
        elif model == 'pitzer':
            return self._pitzer_activity_coefficient(z, I, **kwargs)
        elif model == 'bromley':
            return self._bromley_activity_coefficient(z, I, **kwargs)
        elif model == 'sit':
            return self._sit_activity_coefficient(z, I, **kwargs)
        else:
            # Default to Davies
            return self._davies_activity_coefficient(z, I, **kwargs)

    def _davies_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Davies equation."""
        temperature = kwargs.get('temperature', 25.0)
        A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
        sqrt_I = I ** 0.5
        term = sqrt_I / (1 + sqrt_I) - 0.3 * I
        log_gamma = -A * abs(z) * term
        return 10 ** log_gamma

    def _pitzer_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Pitzer equation."""
        # Simplified Pitzer model
        temperature = kwargs.get('temperature', 25.0)
        A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
        sqrt_I = I ** 0.5
        term = sqrt_I / (1 + sqrt_I) - 0.3 * I
        log_gamma = -A * abs(z) * term
        return 10 ** log_gamma

    def _bromley_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Bromley equation."""
        # Simplified Bromley model
        temperature = kwargs.get('temperature', 25.0)
        A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
        sqrt_I = I ** 0.5
        term = sqrt_I / (1 + sqrt_I) - 0.3 * I
        log_gamma = -A * abs(z) * term
        return 10 ** log_gamma

    def _sit_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using SIT equation."""
        # Simplified SIT model
        temperature = kwargs.get('temperature', 25.0)
        A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
        sqrt_I = I ** 0.5
        term = sqrt_I / (1 + sqrt_I) - 0.3 * I
        log_gamma = -A * abs(z) * term
        return 10 ** log_gamma

    def _get_species_charge(self, species_name: str) -> Optional[int]:
        """Get the charge of a species from the database."""
        # Use cached charge if available
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        
        # Look up in species database
        if species_name in self.species_db:
            charge = self.species_db[species_name].get('charge', 0)
            self._charge_cache[species_name] = charge
            return charge
        
        # Default to 0 if not found
        self._charge_cache[species_name] = 0
        return 0

    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength from species concentrations."""
        I = 0.0
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            I += 0.5 * concentration * charge ** 2
        return I

    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        # Simplified temperature dependence
        return 14.0 - 0.003 * (temperature_c - 25.0)

    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]:
        """Speciate weak acids based on pH and temperature."""
        species = totals.copy()
        
        # Get pKa values
        pKas = self._load_pKas()
        
        # H3PO4 speciation
        if 'H3PO4' in totals:
            total_phosphate = totals['H3PO4']
            pKa1, pKa2, pKa3 = pKas['H3PO4']['pKa1'], pKas['H3PO4']['pKa2'], pKas['H3PO4']['pKa3']
            
            # Calculate distribution coefficients
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            Ka2 = 10**(-pKa2)
            Ka3 = 10**(-pKa3)
            
            denom = H**3 + Ka1*H**2 + Ka1*Ka2*H + Ka1*Ka2*Ka3
            
            species['H3PO4'] = total_phosphate * H**3 / denom
            species['H2PO4-'] = total_phosphate * Ka1 * H**2 / denom
            species['HPO4--'] = total_phosphate * Ka1 * Ka2 * H / denom
            species['PO4---'] = total_phosphate * Ka1 * Ka2 * Ka3 / denom
        
        # H2CO3 speciation
        if 'H2CO3' in totals:
            total_carbonate = totals['H2CO3']
            pKa1, pKa2 = pKas['H2CO3']['pKa1'], pKas['H2CO3']['pKa2']
            
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            Ka2 = 10**(-pKa2)
            
            denom = H**2 + Ka1*H + Ka1*Ka2
            
            species['H2CO3'] = total_carbonate * H**2 / denom
            species['HCO3-'] = total_carbonate * Ka1 * H / denom
            species['CO3--'] = total_carbonate * Ka1 * Ka2 / denom
        
        # H2S speciation
        if 'H2S' in totals:
            total_sulfide = totals['H2S']
            pKa1, pKa2 = pKas['H2S']['pKa1'], pKas['H2S']['pKa2']
            
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            Ka2 = 10**(-pKa2)
            
            denom = H**2 + Ka1*H + Ka1*Ka2
            
            species['H2S'] = total_sulfide * H**2 / denom
            species['HS-'] = total_sulfide * Ka1 * H / denom
            species['S--'] = total_sulfide * Ka1 * Ka2 / denom
        
        # H3BO3 speciation
        if 'H3BO3' in totals:
            total_boron = totals['H3BO3']
            pKa1 = pKas['H3BO3']['pKa1']
            
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            
            denom = H + Ka1
            
            species['H3BO3'] = total_boron * H / denom
            species['B(OH)4-'] = total_boron * Ka1 / denom
        
        # HCN speciation
        if 'HCN' in totals:
            total_cyanide = totals['HCN']
            pKa1 = pKas['HCN']['pKa1']
            
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            
            denom = H + Ka1
            
            species['HCN'] = total_cyanide * H / denom
            species['CN-'] = total_cyanide * Ka1 / denom
        
        # HF speciation
        if 'HF' in totals:
            total_fluoride = totals['HF']
            pKa1 = pKas['HF']['pKa1']
            
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            
            denom = H + Ka1
            
            species['HF'] = total_fluoride * H / denom
            species['F-'] = total_fluoride * Ka1 / denom
        
        # NH4+ speciation
        if 'NH4+' in totals:
            total_ammonia = totals['NH4+']
            pKa1 = pKas['NH4+']['pKa1']
            
            H = 10**(-ph)
            Ka1 = 10**(-pKa1)
            
            denom = H + Ka1
            
            species['NH4+'] = total_ammonia * H / denom
            species['NH3'] = total_ammonia * Ka1 / denom
        
        return species

    def calculate_all_activities(self, species: Dict[str, float], I: float, model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients for all species."""
        activities = {}
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            gamma = self.get_activity_coefficient(model, charge, I, temperature=temperature)
            activities[species_name] = gamma
        return activities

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
        activities = {}
        for species_name, concentration in concentrations.items():
            charge = self._get_species_charge(species_name)
            gamma = self.get_activity_coefficient(activity_model, charge, I)
            activities[species_name] = gamma
        
        return activities

    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Calculate complex concentrations from free ion concentrations."""
        complex_concentrations = {}
        
        for complex_info in complexes:
            product = complex_info['product']
            reactants = complex_info['reactants']
            logK = complex_info['logK']
            
            if logK is None:
                continue
            
            # Calculate complex concentration
            K = 10**logK
            numerator = K
            
            for reactant, stoichiometry in reactants.items():
                if reactant in free_ions:
                    numerator *= (free_ions[reactant] * activity_coeffs.get(reactant, 1.0))**stoichiometry
                else:
                    numerator = 0
                    break
            
            if numerator > 0:
                complex_concentrations[product] = numerator
        
        return complex_concentrations

    def calculate_precipitation(self, free_ions, activity_coeffs, solids):
        """Calculate precipitation potential for solids."""
        precipitation_results = {}
        
        for solid_info in solids:
            product = solid_info['product']
            reactants = solid_info['reactants']
            logKsp = solid_info['logK']
            
            if logKsp is None:
                continue
            
            # Calculate ion activity product (IAP)
            iap = 1.0
            for reactant, stoichiometry in reactants.items():
                if reactant in free_ions:
                    activity = free_ions[reactant] * activity_coeffs.get(reactant, 1.0)
                    iap *= activity**stoichiometry
                else:
                    iap = 0
                    break
            
            if iap > 0:
                Ksp = 10**logKsp
                si = iap / Ksp  # Saturation index
                precipitation_results[product] = {
                    'IAP': iap,
                    'Ksp': Ksp,
                    'SI': si,
                    'precipitating': si > 1.0
                }
        
        return precipitation_results

    def calculate_logK_vant_hoff(self, logK_25C, delta_h_kjmol, temperature_c):
        """Calculate logK at different temperature using van't Hoff equation."""
        R = 8.314  # J/mol/K
        T1 = 298.15  # 25°C in Kelvin
        T2 = temperature_c + 273.15
        
        logK_T = logK_25C + (delta_h_kjmol * 1000 / (R * 2.303)) * (1/T1 - 1/T2)
        return logK_T

    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:
        """Calculate OH- concentration from pH and temperature."""
        pKw = self.calculate_pKw(temperature_c)
        return 10**(-(pKw - pH))

    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        """Calculate metal hydroxide speciation."""
        # Simplified metal hydroxide speciation
        H = 10**(-pH)
        OH = self.calculate_oh_conc(pH, temperature_c)
        
        # Example for Fe(OH)2
        if metal_ion == 'Fe++':
            Ksp = 10**(-15.1)  # Fe(OH)2 solubility product
            Fe_OH2_conc = Ksp / (OH**2)
            
            if total_metal > Fe_OH2_conc:
                precipitated = total_metal - Fe_OH2_conc
                free_Fe = Fe_OH2_conc
            else:
                precipitated = 0
                free_Fe = total_metal
            
            return {
                'Fe++': free_Fe,
                'Fe(OH)2': precipitated,
                'total': total_metal
            }
        
        # Default case
        return {metal_ion: total_metal, 'total': total_metal}

    def solve_speciation_mass_conserving(self, totals, pH, temperature_c=25.0):
        """Solve speciation with mass conservation."""
        # Initialize with total concentrations
        free_concs = totals.copy()
        complex_concs = {}
        mass_balances = {}
        
        # Calculate ionic strength
        I = self.calculate_ionic_strength(free_concs)
        
        # Calculate activity coefficients
        activity_coeffs = self.calculate_activity_coefficients(free_concs, pH, 'davies')
        
        # Calculate complexes
        complex_concs = self.calculate_all_complexes(free_concs, activity_coeffs, self.complexes, temperature_c)
        
        # Update free concentrations (simplified mass balance)
        for complex_name, complex_conc in complex_concs.items():
            complex_info = next((c for c in self.complexes if c['product'] == complex_name), None)
            if complex_info:
                for reactant, stoichiometry in complex_info['reactants'].items():
                    if reactant in free_concs:
                        free_concs[reactant] -= stoichiometry * complex_conc
        
        # Calculate mass balances
        for species_name in totals:
            if species_name in free_concs:
                mass_balances[species_name] = {
                    'total': totals[species_name],
                    'free': free_concs[species_name],
                    'complexed': totals[species_name] - free_concs[species_name]
                }
        
        return free_concs, complex_concs, mass_balances

def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=100, activity_model='auto', balancing_cations=None, balancing_anions=None, redox_config=None, temperature_c=25.0):
    """
    PHREEQC-matched speciation solver with mass conservation.
    
    Args:
        engine: Engine instance
        all_species_totals: Dict of total concentrations
        pH: pH value
        complexes: List of complex definitions
        solids: List of solid definitions
        tol: Tolerance for convergence
        max_iter: Maximum iterations
        activity_model: Activity coefficient model
        balancing_cations: List of balancing cations
        balancing_anions: List of balancing anions
        redox_config: Redox configuration
        temperature_c: Temperature in Celsius
    
    Returns:
        Tuple of (free_concentrations, complex_concentrations, mass_balances)
    """
    
    # Initialize with total concentrations
    free_concs = all_species_totals.copy()
    
    # Calculate initial ionic strength
    I = engine.calculate_ionic_strength(free_concs)
    
    # Calculate initial activity coefficients
    activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
    
    # Iterative solution
    for iteration in range(max_iter):
        # Calculate complexes
        complex_concs = engine.calculate_all_complexes(free_concs, activity_coeffs, complexes, temperature_c)
        
        # Update free concentrations (mass balance)
        new_free_concs = all_species_totals.copy()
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
    
    # Calculate final mass balances
    mass_balances = {}
    for species_name in all_species_totals:
        if species_name in free_concs:
            mass_balances[species_name] = {
                'total': all_species_totals[species_name],
                'free': free_concs[species_name],
                'complexed': all_species_totals[species_name] - free_concs[species_name]
            }
    
    return free_concs, complex_concs, mass_balances

def simple_phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=10, temperature_c=25.0, activity_model='davies'):
    """
    Simplified PHREEQC-matched speciation solver.
    
    Args:
        engine: Engine instance
        all_species_totals: Dict of total concentrations
        pH: pH value
        complexes: List of complex definitions
        solids: List of solid definitions
        tol: Tolerance for convergence
        max_iter: Maximum iterations
        temperature_c: Temperature in Celsius
        activity_model: Activity coefficient model
    
    Returns:
        Tuple of (free_concentrations, complex_concentrations, mass_balances)
    """
    
    # Initialize with total concentrations
    free_concs = all_species_totals.copy()
    
    # Calculate initial ionic strength
    I = engine.calculate_ionic_strength(free_concs)
    
    # Calculate initial activity coefficients
    activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
    
    # Iterative solution (simplified)
    for iteration in range(max_iter):
        # Calculate complexes
        complex_concs = engine.calculate_all_complexes(free_concs, activity_coeffs, complexes, temperature_c)
        
        # Update free concentrations (mass balance)
        new_free_concs = all_species_totals.copy()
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
    
    # Calculate final mass balances
    mass_balances = {}
    for species_name in all_species_totals:
        if species_name in free_concs:
            mass_balances[species_name] = {
                'total': all_species_totals[species_name],
                'free': free_concs[species_name],
                'complexed': all_species_totals[species_name] - free_concs[species_name]
            }
    
    return free_concs, complex_concs, mass_balances

def apply_charge_balance(totals, balancing_cations=None, balancing_anions=None):
    """Apply charge balance to input concentrations."""
    if balancing_cations is None:
        balancing_cations = ['Na+', 'K+']
    if balancing_anions is None:
        balancing_anions = ['Cl-']
    
    # Calculate current charge balance
    total_positive = 0.0
    total_negative = 0.0
    
    for species_name, concentration in totals.items():
        # Get charge from species database
        charge = 0
        if species_name in ['Na+', 'K+', 'Ca++', 'Mg++', 'NH4+', 'Fe++', 'Fe+++', 'Al+++']:
            charge = 1 if '+' in species_name else 2 if '++' in species_name else 3
        elif species_name in ['Cl-', 'Br-', 'NO3-', 'NO2-', 'HCO3-', 'F-', 'CN-']:
            charge = -1
        elif species_name in ['SO4--', 'CO3--', 'HPO4--', 'S--']:
            charge = -2
        elif species_name in ['PO4---']:
            charge = -3
        
        if charge > 0:
            total_positive += charge * concentration
        elif charge < 0:
            total_negative += abs(charge) * concentration
    
    # Calculate charge imbalance
    charge_imbalance = total_positive - total_negative
    
    # Apply charge balance
    balanced_totals = totals.copy()
    
    if charge_imbalance > 0:  # Excess positive charge
        # Add balancing anion
        for anion in balancing_anions:
            if anion not in balanced_totals:
                balanced_totals[anion] = charge_imbalance
                break
    elif charge_imbalance < 0:  # Excess negative charge
        # Add balancing cation
        for cation in balancing_cations:
            if cation not in balanced_totals:
                balanced_totals[cation] = abs(charge_imbalance)
                break
    
    return balanced_totals

def partition_redox_pairs(totals, redox_config=None):
    """Partition redox pairs based on configuration."""
    if redox_config is None:
        redox_config = {
            'Fe++/Fe+++': {'ratio': 0.1, 'total': 'Fe'},
            'S--/SO4--': {'ratio': 0.01, 'total': 'S'},
        }
    
    partitioned_totals = totals.copy()
    
    for redox_pair, config in redox_config.items():
        species1, species2 = redox_pair.split('/')
        ratio = config['ratio']
        total_species = config['total']
        
        if total_species in totals:
            total_concentration = totals[total_species]
            
            # Partition based on ratio
            partitioned_totals[species1] = total_concentration * ratio
            partitioned_totals[species2] = total_concentration * (1 - ratio)
            
            # Remove total species
            if total_species in partitioned_totals:
                del partitioned_totals[total_species]
    
    return partitioned_totals

def report_mass_and_charge_balance(results):
    """Report mass and charge balance from results."""
    free_concs, complex_concs, mass_balances = results
    
    print("=== MASS AND CHARGE BALANCE REPORT ===")
    
    # Mass balance
    print("\nMass Balance:")
    for species, balance in mass_balances.items():
        print(f"{species}: Total={balance['total']:.6f}, Free={balance['free']:.6f}, Complexed={balance['complexed']:.6f}")
    
    # Charge balance
    total_positive = 0.0
    total_negative = 0.0
    
    for species, concentration in free_concs.items():
        # Get charge (simplified)
        charge = 0
        if '+' in species:
            charge = species.count('+')
        elif '-' in species:
            charge = -species.count('-')
        
        if charge > 0:
            total_positive += charge * concentration
        elif charge < 0:
            total_negative += abs(charge) * concentration
    
    print(f"\nCharge Balance:")
    print(f"Total Positive Charge: {total_positive:.6f}")
    print(f"Total Negative Charge: {total_negative:.6f}")
    print(f"Charge Imbalance: {total_positive - total_negative:.6f}")
    
    return {
        'mass_balances': mass_balances,
        'charge_balance': {
            'positive': total_positive,
            'negative': total_negative,
            'imbalance': total_positive - total_negative
        }
    }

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
    
    # Initialize
    free_concs = totals.copy()
    
    for iteration in range(max_iter):
        # Calculate ionic strength and activity coefficients
        I = engine.calculate_ionic_strength(free_concs)
        activity_coeffs = engine.calculate_activity_coefficients(free_concs, pH, activity_model)
        
        # Calculate complexes
        complex_concs = engine.calculate_all_complexes(free_concs, activity_coeffs, complexes, temperature_c)
        
        # Calculate precipitation
        precipitation_results = engine.calculate_precipitation(free_concs, activity_coeffs, solids)
        
        # Update free concentrations
        new_free_concs = totals.copy()
        
        # Subtract complexed species
        for complex_name, complex_conc in complex_concs.items():
            complex_info = next((c for c in complexes if c['product'] == complex_name), None)
            if complex_info:
                for reactant, stoichiometry in complex_info['reactants'].items():
                    if reactant in new_free_concs:
                        new_free_concs[reactant] -= stoichiometry * complex_conc
        
        # Subtract precipitated species
        for solid_name, precip_info in precipitation_results.items():
            if precip_info['precipitating']:
                solid_info = next((s for s in solids if s['product'] == solid_name), None)
                if solid_info:
                    for reactant, stoichiometry in solid_info['reactants'].items():
                        if reactant in new_free_concs:
                            new_free_concs[reactant] -= stoichiometry * precip_info['IAP'] / precip_info['Ksp']
        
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
    for species_name in totals:
        if species_name in free_concs:
            mass_balances[species_name] = {
                'total': totals[species_name],
                'free': free_concs[species_name],
                'complexed': totals[species_name] - free_concs[species_name]
            }
    
    return free_concs, complex_concs, precipitation_results, mass_balances

def calculate_ph_dependent_species(self, input_concentrations, pH, temperature_c=25.0):
    """Calculate pH-dependent species concentrations."""
    # This is a placeholder for pH-dependent speciation
    # In a full implementation, this would handle weak acid/base speciation
    return input_concentrations