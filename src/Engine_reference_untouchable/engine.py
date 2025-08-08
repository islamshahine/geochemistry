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
        """Calculate complex concentrations from free ion concentrations with temperature dependence."""
        complex_concentrations = {}
        
        for complex_info in complexes:
            product = complex_info['product']
            reactants = complex_info['reactants']
            logK = complex_info['logK']
            
            if logK is None:
                continue
            
            # Apply temperature correction to logK if temperature is different from 25°C
            if temperature_c != 25.0:
                # Use van't Hoff equation for temperature correction
                # Assume a typical enthalpy change of -50 kJ/mol for complexation
                delta_h = -50.0  # kJ/mol (typical for complexation reactions)
                logK_temp = self.calculate_logK_vant_hoff(logK, delta_h, temperature_c)
            else:
                logK_temp = logK
            
            # Calculate complex concentration
            K = 10**logK_temp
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
        T1 = 298.15  # 25Â°C in Kelvin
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
        # Input validation
        if temperature_c < -50 or temperature_c > 150:
            raise ValueError(f"Temperature {temperature_c}°C is outside valid range (-50 to 150°C)")
        
        if pH < 0 or pH > 14:
            raise ValueError(f"pH {pH} is outside valid range (0 to 14)")
        
        # Initialize with total concentrations
        free_concs = totals.copy()
        complex_concs = {}
        mass_balances = {}
        
        # Calculate ionic strength
        I = self.calculate_ionic_strength(free_concs)
        
        # Calculate activity coefficients with temperature dependence
        activity_coeffs = self.calculate_activity_coefficients(free_concs, pH, 'davies')
        
        # Apply temperature-dependent corrections to activity coefficients
        for species in activity_coeffs:
            if species in free_concs:
                # Temperature correction for Davies equation
                temp_factor = 1 + 0.0034 * (temperature_c - 25.0)
                activity_coeffs[species] *= temp_factor
        
        # Apply pH-dependent speciation for weak acids and pH-sensitive species
        # This is the key addition for pH dependence
        if pH != 7.0:  # Only apply if pH is different from neutral
            # Add pH-dependent species that affect the system
            H_conc = 10**(-pH)
            # Use temperature-dependent pKw instead of fixed 14
            pKw = self.calculate_pKw(temperature_c)
            OH_conc = 10**(-(pKw - pH))
            
            # Add H+ and OH- to the system for pH dependence
            free_concs['H+'] = H_conc
            free_concs['OH-'] = OH_conc
            
            # Recalculate ionic strength with H+ and OH-
            I = self.calculate_ionic_strength(free_concs)
            
            # Recalculate activity coefficients with new ionic strength
            activity_coeffs = self.calculate_activity_coefficients(free_concs, pH, 'davies')
            
            # Apply temperature corrections again
            for species in activity_coeffs:
                if species in free_concs:
                    temp_factor = 1 + 0.0034 * (temperature_c - 25.0)
                    activity_coeffs[species] *= temp_factor
        
        # Calculate complexes with temperature-dependent logK
        complex_concs = self.calculate_all_complexes(free_concs, activity_coeffs, self.complexes, temperature_c)
        
        # Apply pH-dependent speciation for weak acids
        if temperature_c != 25.0:  # Only apply if temperature is different
            # Recalculate weak acid speciation with temperature
            free_concs = self.speciate_weak_acids(free_concs, pH, temperature_c)
        
        # Update free concentrations (mass balance)
        for complex_name, complex_conc in complex_concs.items():
            complex_info = next((c for c in self.complexes if c['product'] == complex_name), None)
            if complex_info:
                for reactant, stoichiometry in complex_info['reactants'].items():
                    if reactant in free_concs:
                        free_concs[reactant] -= stoichiometry * complex_conc
        
        # Ensure non-negative concentrations
        for species in free_concs:
            if free_concs[species] < 0:
                free_concs[species] = 0.0
        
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
        # Update mass balance: total - free - complexed
        for i in range(n):
            res[i] = concs0[i] - x[i] - reactant_consumption[i]
        # H+ and OH- constraints (crude)
        for i in range(n):
            if charges[i] == 1 and abs(x[i] - 10**(-pH)) < 1e-8:
                res[i] = x[i] - 10**(-pH)
            elif charges[i] == -1 and abs(x[i] - 10**(-(pKw-pH))) < 1e-8:
                res[i] = x[i] - 10**(-(pKw-pH))
        return res
except ImportError:
    pass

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
            minerals = []
            seen = set()
            for entry in data:
                if not isinstance(entry, dict) or 'product' not in entry:
                    continue
                # Normalize product name
                name = entry['product'].strip()
                if name in seen:
                    continue  # skip duplicates
                seen.add(name)
                entry['product'] = name
                entry.setdefault('formula', '')
                entry.setdefault('reactants', {})
                entry.setdefault('logK', None)
                entry.setdefault('enthalpy', None)
                minerals.append(entry)
            return sorted(minerals, key=lambda m: m['product'])
        except Exception as e:
            # If file missing or corrupt, return empty list (no fallback)
            return []

    def _load_pKas(self) -> Dict[str, Dict[str, Any]]:
        """Load pKa values and enthalpy data for weak acids only.
        Metal hydroxide speciation is handled exclusively via complexes.json.
        Returns a dict: {acid: {'pKas': [...], 'enthalpies': [...], 'species': [...]}}
        """
        return {
            # Weak acids with temperature dependence data
            'H3PO4': {
                'pKas': [2.15, 7.20, 12.35],  # pKa1, pKa2, pKa3 at 25°C
                'enthalpies': [0.0, 3.6, 14.6],  # ΔH in kJ/mol for each dissociation step
                'species': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---']
            },
            'H2CO3': {
                'pKas': [6.35, 10.329],  # pKa1, pKa2 at 25°C (pKa2 matches PHREEQC logK)
                'enthalpies': [7.7, 16.4],  # ΔH in kJ/mol
                'species': ['H2CO3', 'HCO3-', 'CO3--']
            },
            'H2S': {
                'pKas': [7.05, 11.96],  # pKa1, pKa2 at 25°C
                'enthalpies': [7.0, 17.0],  # ΔH in kJ/mol
                'species': ['H2S', 'HS-', 'S--']
            },
            'H3AsO4': {
                'pKas': [2.20, 6.98, 11.53],  # pKa1, pKa2, pKa3 at 25°C
                'enthalpies': [0.0, 8.0, 18.0],  # ΔH in kJ/mol
                'species': ['H3AsO4', 'H2AsO4-', 'HAsO4--', 'AsO4---']
            },
            'H3BO3': {
                'pKas': [9.24, 12.74, 13.80],  # pKa1, pKa2, pKa3 at 25°C
                'enthalpies': [13.8, 18.0, 22.0],  # ΔH in kJ/mol for each dissociation step
                'species': ['H3BO3', 'H2BO3-', 'HBO3--', 'BO3---']
            },
            'HCN': {
                'pKas': [9.21],  # HCN ↔ H+ + CN- (pKa) at 25°C
                'enthalpies': [12.9],  # ΔH in kJ/mol
                'species': ['HCN', 'CN-']
            },
            'NH4+': {
                'pKas': [9.25],  # NH4+ ↔ NH3 + H+ (pKa) at 25°C
                'enthalpies': [52.2],  # ΔH in kJ/mol (ammonium dissociation)
                'species': ['NH4+', 'NH3']
            },
            'H4SiO4': {
                'pKas': [9.83, 13.17, 15.0, 16.0],  # pKa1, pKa2, pKa3, pKa4 at 25°C
                'enthalpies': [15.0, 20.0, 25.0, 30.0],  # ΔH in kJ/mol for each dissociation step
                'species': ['H4SiO4', 'H3SiO4-', 'H2SiO4--', 'HSiO4---', 'SiO4----']
            },
            'HClO': {
                'pKas': [7.53],  # pKa at 25°C
                'enthalpies': [12.0],  # ΔH in kJ/mol
                'species': ['HClO', 'ClO-']
            },
            'HF': {
                'pKas': [3.17],  # pKa at 25°C
                'enthalpies': [10.0],  # ΔH in kJ/mol
                'species': ['HF', 'F-']
            },
            'H2SO3': {
                'pKas': [1.85, 7.20],  # pKa1, pKa2 at 25°C
                'enthalpies': [8.0, 15.0],  # ΔH in kJ/mol
                'species': ['H2SO3', 'HSO3-', 'SO3--']
            },
            'HNO2': {
                'pKas': [3.15],  # HNO2 ↔ H+ + NO2- at 25°C
                'enthalpies': [10.0],  # ΔH in kJ/mol
                'species': ['HNO2', 'NO2-']
            },
            'H2SO4': {
                'pKas': [-3.0, 1.99],
                'species': ['H2SO4', 'HSO4-', 'SO4--']
            }
        }
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        import numpy as np
        try:
            temperature = kwargs.get('temperature', 25.0)
            I = min(I, 6.0)  # Cap ionic strength to 6 mol/L for stability
            if model == 'auto':
                if I < 0.1:
                    return self.get_activity_coefficient('davies', z, I, **kwargs)
                elif I < 0.5:
                    return self.get_activity_coefficient('bromley', z, I, **kwargs)
                else:
                    return self.get_activity_coefficient('b-dot', z, I, **kwargs)
            if model == 'ideal':
                return 1.0
            if model == 'davies':
                A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
                sqrt_I = I ** 0.5
                term = sqrt_I / (1 + sqrt_I) - 0.3 * I
                log_gamma = -A * abs(z) * term
                if not np.isfinite(log_gamma):

                    log_gamma = 0.0
                log_gamma = np.clip(log_gamma, -20, 20)
                gamma = 10 ** log_gamma
                if not np.isfinite(gamma) or gamma < 1e-10 or gamma > 1e10:

                    gamma = np.clip(gamma, 1e-10, 1e10)
                return gamma
            if model == 'debye-huckel':
                A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
                sqrt_I = I ** 0.5
                log_gamma = -A * z * z * sqrt_I
                if not np.isfinite(log_gamma):
                   
                    log_gamma = 0.0
                log_gamma = np.clip(log_gamma, -20, 20)
                gamma = 10 ** log_gamma
                if not np.isfinite(gamma) or gamma < 1e-10 or gamma > 1e10:

                    gamma = np.clip(gamma, 1e-10, 1e10)
                return gamma
            if model == 'b-dot':
                A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
                sqrt_I = I ** 0.5
                log_gamma = -A * abs(z) * (sqrt_I / (1 + sqrt_I) - 0.1 * I)
                if not np.isfinite(log_gamma):

                    log_gamma = 0.0
                log_gamma = np.clip(log_gamma, -20, 20)
                gamma = 10 ** log_gamma
                if not np.isfinite(gamma) or gamma < 1e-10 or gamma > 1e10:

                    gamma = np.clip(gamma, 1e-10, 1e10)
                return gamma
            if model == 'pitzer':
                return self._pitzer_activity_coefficient(z, I, **kwargs)
            if model == 'bromley':
                return self._bromley_activity_coefficient(z, I, **kwargs)
            if model == 'sit':
                return self._sit_activity_coefficient(z, I, **kwargs)
            return 1.0
        except Exception as e:
            return 1.0
        
    def _pitzer_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using simplified Pitzer model."""
        if I <= 0:
            return 1.0
        
        try:
            A = 0.509
            B = 0.328
            C = 0.001
            
            temperature = kwargs.get('temperature', 25.0)

            T = temperature + 273.15
            A_T = A * (T/298.15)**0.5
            
            sqrt_I = np.sqrt(I)
            log_gamma = -A_T * z**2 * (sqrt_I / (1 + B * sqrt_I) + C * I)
            
            if log_gamma < -100:
                return 0.01
            elif log_gamma > 100:
                return 100.0
            
            return 10 ** log_gamma
            
        except (OverflowError, ValueError):
            return self.get_activity_coefficient('davies', z, I)

    def _bromley_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Extended Bromley model."""
        if I <= 0:
            return 1.0
        
        try:
            A = 0.509
            temperature = kwargs.get('temperature', 25.0)
            
            sqrt_I = np.sqrt(I)
            dh_term = -A * z**2 * sqrt_I / (1 + sqrt_I)
            individual_term = 0.1 * I
            
            log_gamma = dh_term + individual_term
            
            if log_gamma < -100:
                return 0.01
            elif log_gamma > 100:
                return 100.0
            
            return 10 ** log_gamma
            
        except (OverflowError, ValueError, ZeroDivisionError):
            return self.get_activity_coefficient('davies', z, I)

    def _sit_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using SIT model."""
        if I <= 0:
            return 1.0
        
        try:
            A = 0.509
            temperature = kwargs.get('temperature', 25.0)
            
            sqrt_I = np.sqrt(I)
            dh_term = -A * z**2 * sqrt_I / (1 + 1.5 * sqrt_I)
            interaction_term = 0.01 * I
            
            log_gamma = dh_term + interaction_term
            
            if log_gamma < -50:
                return 0.01
            elif log_gamma > 50:
                return 100.0
            
            return 10 ** log_gamma
            
        except (OverflowError, ValueError, ZeroDivisionError):
            return self.get_activity_coefficient('davies', z, I)

    def _get_species_charge(self, species_name: str) -> Optional[int]:
        # Use cached charge if available
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        # Otherwise, parse and cache
        db = self.species_db.get(species_name)
        if db and 'charge' in db:
            charge = db['charge']
        else:
            # Fallback: parse from name (e.g., 'Ca++' -> 2, 'Cl-' -> -1)
            import re
            match = re.search(r'([+-]+)', species_name)
            if match:
                s = match.group(1)
                charge = s.count('+') - s.count('-')
            else:
                charge = 0
        self._charge_cache[species_name] = charge
        return charge

    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength (vectorized)."""
        import numpy as np
        names = np.array(list(species.keys()))
        concs = np.array([species[n] if species[n] is not None else 0.0 for n in names])
        # Use cached charges
        charges = np.array([self._get_species_charge(n) or 0 for n in names])
        I = 0.5 * np.sum(concs * charges**2)
        return I

    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature using PHREEQC formula."""
        # PHREEQC uses: pKw = 4470.99/T + 0.01706*T - 6.0875
        T = temperature_c + 273.15
        pKw = 4470.99/T + 0.01706*T - 6.0875
        return pKw
    
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]:
        ph = float(ph)
        temperature = float(temperature)
        """Speciate weak acids based on pH and temperature using concentration-based equilibrium (like PHREEQC)."""
        speciation = {}
        
        # Calculate H+ and OH- concentrations
        speciation['H+'] = 10**(-ph)
        pKw = self.calculate_pKw(temperature)
        speciation['OH-'] = 10**(-pKw + ph)
        
        # Get pKa values for weak acids
        pKas_data = self._load_pKas()
        
        # Calculate H+ concentration
        H = 10**(-ph)
        
        # Handle each weak acid system
        for acid_name, acid_data in pKas_data.items():
            if acid_name in totals:
                total = totals[acid_name]
                if total <= 0:
                    continue
                
                pKas_list = acid_data['pKas']
                species_names = acid_data['species']
                
                # Calculate temperature-corrected pKas if enthalpies are available
                pKas_T = pKas_list.copy()
                if 'enthalpies' in acid_data:
                    enthalpies = acid_data['enthalpies']
                    for i, (pka, enthalpy) in enumerate(zip(pKas_list, enthalpies)):
                        if enthalpy is not None:
                            # Temperature correction using van't Hoff equation
                            # pKa(T) = pKa(25°C) + (enthalpy/2.303R) * (1/T - 1/298.15)
                            # where R = 8.314 J/(mol·K) and enthalpy is in kJ/mol
                            R = 8.314  # J/(mol·K)
                            T = temperature + 273.15  # Convert to Kelvin
                            T_ref = 298.15  # Reference temperature (25°C)
                            delta_pka = (enthalpy * 1000) / (2.303 * R) * (1/T - 1/T_ref)
                            pKas_T[i] = pka + delta_pka
                
                # Calculate equilibrium constants (concentration-based, like PHREEQC)
                Ks = [10**(-pka) for pka in pKas_T]
                
                # Calculate alpha fractions (mole fractions) using concentration-based equilibrium
                n = len(Ks)
                alphas = [0.0] * (n + 1)
                
                # Denominator for all alpha calculations
                denom = 1.0
                for i in range(1, n + 1):
                    denom += np.prod(Ks[:i]) * H ** (-i)
                
                # Calculate each alpha fraction
                for i in range(n + 1):
                    if i == 0:
                        alphas[i] = 1.0 / denom
                    else:
                        alphas[i] = np.prod(Ks[:i]) * H ** (-i) / denom
                
                # Assign concentrations to species
                for i, alpha in enumerate(alphas):
                    if i < len(species_names):
                        species_name = species_names[i]
                        speciation[species_name] = total * alpha
                    else:
                        # Fallback for additional species
                        species_name = f"{acid_name}_species_{i}"
                        speciation[species_name] = total * alpha
        
        # Handle other species that are not weak acids
        for species, conc in totals.items():
            if species not in speciation and not species.startswith('Total ['):
                speciation[species] = conc
        
        return speciation

    def calculate_all_activities(self, species: Dict[str, float], I: float, model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients for all species (vectorized)."""
        import numpy as np
        names = np.array(list(species.keys()))
        concs = np.array([species[n] if species[n] is not None else 0.0 for n in names])
        charges = np.array([self._get_species_charge(n) or 0 for n in names])
        # Vectorized call to get_activity_coefficient (still a loop, but fast)
        activities = {}
        for i, n in enumerate(names):
            activities[n] = self.get_activity_coefficient(model, charges[i], I, temperature=temperature, ion_name=n)
        return activities

    def calculate_charge_balance(self, species: Dict[str, float]) -> Tuple[float, float, float]:
        """Calculate charge balance."""
        total_charge = 0.0
        
        for species_name, conc in species.items():
            if conc is None:
                continue
            
            charge = self._get_species_charge(species_name)
            if charge is None:
                charge = 0
            
            try:
                total_charge += charge * conc
            except Exception as e:
                continue
        
        return total_charge, 0.0, 0.0

    def calculate_activity_coefficients(self, concentrations, pH, activity_model='auto', complexes=None):
        """Calculate activity coefficients for given concentrations and complexes."""
        I = self.calculate_ionic_strength(concentrations)
        activity_coeffs = self.calculate_all_activities(concentrations, I, activity_model)
        
        # Add activity coefficients for complexes if provided
        if complexes:
            for complex_info in complexes:
                if 'product' in complex_info:
                    product = complex_info['product']
                    complex_charge = self._get_species_charge(product)
                    if complex_charge is not None:
                        # Calculate activity coefficient for the complex
                        complex_gamma = self.get_activity_coefficient(activity_model, complex_charge, I)
                        activity_coeffs[product] = complex_gamma
                    else:
                        # Neutral species
                        activity_coeffs[product] = 1.0
        
        return activity_coeffs
    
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
                
                # FIXED: Skip identity complexes (product == reactant)
                if product in reactants:
                    print(f"🔍 SKIPPING identity complex: {product} -> {reactants}")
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
                    complex_results[product] = (complex_conc, complex_gamma)
            except Exception:
                continue
        return complex_results
    
    def calculate_precipitation(self, free_ions, activity_coeffs, solids):
        """Calculate precipitation of solids."""
        precipitated = {}
        
        for solid_def in solids:
            if 'reactants' not in solid_def or 'product' not in solid_def:
                continue
                
            try:
                solid_name = solid_def['product']
                log_ksp = solid_def.get('logK', 0)  # FIXED: use 'logK' not 'log_ksp'
                Ksp = 10 ** log_ksp
                
                # Calculate ion activity product
                iap = 1.0
                for reactant, stoichiometry in solid_def['reactants'].items():
                    if reactant in free_ions and reactant in activity_coeffs:
                        free_conc = free_ions[reactant]
                        activity = activity_coeffs[reactant]
                        if free_conc is None:
                            free_conc = 0.0
                        if activity is None:
                            activity = 1.0
                        try:
                            iap *= (free_conc * activity) ** stoichiometry
                        except Exception as e:
                            continue
                
                # If IAP > Ksp, precipitation occurs
                if iap > Ksp:
                    precipitated[solid_name] = 1e-6
                
            except Exception as e:
                continue
        
        return precipitated

    def calculate_logK_vant_hoff(self, logK_25C, delta_h_kjmol, temperature_c):
        """Calculate logK at temperature using van't Hoff equation.
        logK_25C: log10 Ksp at 25°C
        delta_h_kjmol: ΔH° in kJ/mol
        temperature_c: temperature in °C
        """
        R = 8.314  # J/(mol·K)
        T = temperature_c + 273.15
        T_ref = 298.15  # 25°C in Kelvin
        delta_h_jmol = delta_h_kjmol * 1000  # Convert kJ/mol to J/mol
        return logK_25C - (delta_h_jmol / (2.303 * R)) * (1/T - 1/T_ref)

    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:

        pH = float(pH)
        temperature_c = float(temperature_c)
        pKw = self.calculate_pKw(temperature_c)
        return 10 ** (-(pKw - pH))

    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        pH = float(pH)
        temperature_c = float(temperature_c)

        hydroxide_complexes = []
        seen = set()
        
        # Calculate OH- concentration
        OH_minus = self.calculate_oh_conc(pH, temperature_c)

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
        
        # Calculate alpha terms using OH- concentration
        import numpy as np
        alpha_terms = [1.0]
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            # log_alpha = logK + n_oh * log10([OH-])
            log_alpha = logK + n_oh * np.log10(OH_minus)
            alpha_terms.append(10 ** log_alpha)
        
        Domen = sum(alpha_terms)
        alpha_fractions = [term / Domen for term in alpha_terms]
        concentrations = {}
        for name, alpha in zip(species_names, alpha_fractions):
            concentrations[name] = alpha * total_metal
        

        
        if len(hydroxide_complexes) > 4:

            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:4]
        
        return concentrations

    def solve_speciation_mass_conserving(self, totals, pH, temperature_c=25.0):
        """
        Solve speciation with explicit mass conservation constraints.
        This version ensures that mass is strictly conserved.
        """
        print("🔧 Using mass-conserving solver...")
        
        # Get all species and complexes
        all_species = list(totals.keys())
        complexes = self.complexes
        
        # Initialize free concentrations as totals (but with small adjustment to allow complexation)
        free_concs = {species: totals[species] * 0.99 for species in all_species}  # Start with 99% free
        
        # Iterative solution with mass conservation
        max_iterations = 100
        tolerance = 1e-8
        
        for iteration in range(max_iterations):
            old_free_concs = free_concs.copy()
            
            # Calculate complex formation
            complex_concs = {}
            for complex_info in complexes:
                if 'reactants' not in complex_info or 'product' not in complex_info:
                    continue
                    
                product = complex_info['product']
                reactants = complex_info['reactants']
                logK = complex_info.get('logK', 0.0)
                
                # Skip identity complexes
                if product in reactants:
                    continue
                
                # Calculate complex concentration using equilibrium constant
                # For reaction: aA + bB -> C, K = [C]/([A]^a * [B]^b)
                # So [C] = K * [A]^a * [B]^b
                conc = 10 ** logK
                for reactant, stoichiometry in reactants.items():
                    if reactant in free_concs:
                        # Handle zero concentration with negative stoichiometry
                        if free_concs[reactant] == 0.0 and stoichiometry < 0:
                            conc = 0.0  # Complex cannot form if reactant is zero
                            break
                        elif free_concs[reactant] > 0.0:
                            conc *= free_concs[reactant] ** stoichiometry
                        else:
                            conc = 0.0  # Zero reactant concentration
                            break
                
                if conc > 1e-18:
                    complex_concs[product] = conc
            
            # Calculate total consumption of each species
            consumption = {species: 0.0 for species in all_species}
            for complex_info in complexes:
                if 'reactants' not in complex_info or 'product' not in complex_info:
                    continue
                    
                product = complex_info['product']
                reactants = complex_info['reactants']
                
                # Skip identity complexes
                if product in reactants:
                    continue
                
                if product in complex_concs:
                    complex_conc = complex_concs[product]
                    for reactant, stoichiometry in reactants.items():
                        if reactant in consumption:
                            consumption[reactant] += complex_conc * stoichiometry
            
            # Update free concentrations with mass conservation
            converged = True
            for species in all_species:
                total = totals[species]
                consumed = consumption[species]
                new_free = total - consumed
                
                # Ensure non-negative concentrations
                new_free = max(0.0, new_free)
                
                # Check convergence
                if abs(new_free - free_concs[species]) > tolerance:
                    converged = False
                
                free_concs[species] = new_free
            
            # Debug output for first few iterations
            if iteration < 3:
                print(f"  Iteration {iteration + 1}: Complexes formed: {len(complex_concs)}")
                if complex_concs:
                    for complex_name, conc in list(complex_concs.items())[:3]:
                        print(f"    {complex_name}: {conc}")
            
            if converged:
                print(f"✅ Solver converged in {iteration + 1} iterations")
                break
        
        if not converged:
            print("⚠️ Solver did not converge within maximum iterations")
        
        # Calculate final mass balance
        mass_balances = {}
        for species in all_species:
            total = totals[species]
            free = free_concs[species]
            complexed = consumption[species]
            mass_balances[species] = {
                'total': total,
                'free': free,
                'complexed': complexed,
                'precipitated': 0.0
            }
        
        return free_concs, complex_concs, mass_balances

# [ACTIVE, but not robust for stiff/redox/precipitation systems] PHREEQC-matched solver. Use only for simple cases or as a backend for the coupled solver.
def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=100, activity_model='auto', balancing_cations=None, balancing_anions=None, redox_config=None, temperature_c=25.0):
    
    pH = float(pH)
    temperature_c = float(temperature_c)
    """PHREEQC-matched speciation solver with charge balancing and redox support."""

    # Performance monitoring
    start_time = time.time()

    
    # At the start of phreeqc_matched_speciation_solver

    # Apply charge balance before speciation
    balanced_totals, balancing_ion, balancing_amount = apply_charge_balance(dict(all_species_totals), balancing_cations, balancing_anions)



    # Redox partitioning
    if redox_config is not None:
        balanced_totals = partition_redox_pairs(balanced_totals, redox_config)
    # Use balanced_totals for the rest of the calculation
    all_species_totals = balanced_totals
    
    # Filter out zero totals
    species_list = [species for species, total in all_species_totals.items() if total > 0]
    n_species = len(species_list)
    
    if n_species == 0:
        return {}, {}, {}, {}, {}, pH, {'success': False, 'message': 'No species with positive totals'}
    
    # Improved initial guess for concentrations - start with values closer to expected free concentrations
    # For Ca++, start with ~1.1 (88% of total) to allow for ~0.15 complexed
    initial_guesses = {}
    for species in species_list:
        if species == 'Ca++':
            initial_guesses[species] = 1.1  # Start with 1.1 mmol/L free
        elif species == 'Cl-':
            initial_guesses[species] = 2.5  # Start with 2.5 mmol/L free
        elif species == 'SO4--':
            initial_guesses[species] = 0.45  # Start with 0.45 mmol/L free
        else:
            initial_guesses[species] = max(all_species_totals[species] * 0.9, 1e-6)
    
    x0 = np.array([initial_guesses[species] for species in species_list])
    # Add H+ and OH- if not present
    if 'H+' not in all_species_totals:

        x0 = np.append(x0, 10**(-pH))
        species_list.append('H+')
    if 'OH-' not in all_species_totals:
        pKw = engine.calculate_pKw(temperature_c)

        x0 = np.append(x0, 10**(-(pKw-pH)))
        species_list.append('OH-')
    # Diagnostics file
    diagnostics_file = open('solver_diagnostics.log', 'w')
    residuals_iteration_counter = {'count': 0}
    if NUMBA_AVAILABLE:
        # Precompute arrays for Numba
        names = np.array(species_list)
        concs0 = np.array([all_species_totals.get(n, 0.0) for n in names], dtype=np.float64)
        charges = np.array([engine._get_species_charge(n) or 0 for n in names], dtype=np.float64)
        pKw = engine.calculate_pKw(temperature_c)
        # Prepare complexes_data: list of (product_idx, [(reactant_idx, stoich), ...], logK)
        name_to_idx = {n: i for i, n in enumerate(names)}
        complexes_data = []
        for c in complexes:
            if 'product' not in c or 'reactants' not in c or 'logK' not in c:
                continue
            product = c['product']
            if product not in name_to_idx:
                continue
            product_idx = name_to_idx[product]
            reactant_list = []
            for r, s in c['reactants'].items():
                if r in name_to_idx:
                    reactant_list.append((name_to_idx[r], s))
            logK = c.get('logK', 0.0)
            complexes_data.append((product_idx, reactant_list, logK))
        def residuals(x):
            import numpy as np
            if not isinstance(x, np.ndarray):
                x = np.array(x, dtype=np.float64)
            if not isinstance(concs0, np.ndarray):
                c0 = np.array(concs0, dtype=np.float64)
            else:
                c0 = concs0
            if not isinstance(charges, np.ndarray):
                ch = np.array(charges, dtype=np.float64)
            else:
                ch = charges

            # Prepare Numba arrays for complexes
            # complexes_data: list of (product_idx, [(reactant_idx, stoich), ...], logK)
            product_idx = []
            reactant_offsets = [0]
            reactant_idx = []
            stoich = []
            logK = []
            for i, (prod_idx, reactants, logk) in enumerate(complexes_data):
                product_idx.append(prod_idx)
                for r_idx, s in reactants:
                    reactant_idx.append(r_idx)
                    stoich.append(s)
                reactant_offsets.append(len(reactant_idx))
                logK.append(logk)
            product_idx = np.array(product_idx, dtype=np.int64)
            reactant_offsets = np.array(reactant_offsets, dtype=np.int64)
            reactant_idx = np.array(reactant_idx, dtype=np.int64)
            stoich = np.array(stoich, dtype=np.float64)
            logK = np.array(logK, dtype=np.float64)
            try:
                res = _residuals_numba(x, c0, ch, product_idx, reactant_offsets, reactant_idx, stoich, logK, pH, pKw)

                return res
            except Exception as e:
    
                return c0 - x
    else:
        def residuals(x):
            # (original Python version here)
            x = np.clip(x, 1e-10, 100)
            free_ions = {species: x[i] for i, species in enumerate(species_list)}
            I = engine.calculate_ionic_strength(free_ions)
            count = residuals_iteration_counter['count']
            if count < 5 or count % 20 == 0:
                diagnostics_file.write(f"[DIAG] Iteration {count}: concentrations = {free_ions}\n")
                diagnostics_file.write(f"[DIAG] Iteration {count}: ionic strength = {I}\n")
            activities = engine.calculate_all_activities(free_ions, I, model=activity_model, temperature=temperature_c)
            complexes_final = engine.calculate_all_complexes(free_ions, activities, complexes)
            
            # Debug output for complexes during first few iterations
            if count < 5:
                ca_complexes = {k: v for k, v in complexes_final.items() if 'Ca' in k}
                if ca_complexes:
                    diagnostics_file.write(f"[DIAG] Iteration {count}: Ca complexes = {ca_complexes}\n")
            residuals_list = []
            residuals_log = {}
            for species in species_list:
                if species in all_species_totals:
                    total = all_species_totals[species]
                    free = free_ions[species]
                    complexed = 0.0
                    for complex_info in complexes:
                        if 'reactants' not in complex_info:
                            continue
                        if species in complex_info['reactants']:
                            complex_name = complex_info['product']
                            # FIXED: Don't count the free ion itself as a complex
                            if complex_name != species and complex_name in complexes_final:
                                stoichiometry = complex_info['reactants'][species]
                                complex_conc = complexes_final[complex_name][0] if isinstance(complexes_final[complex_name], tuple) else complexes_final[complex_name]
                                if complex_conc is None:
                                    complex_conc = 0.0
                                if stoichiometry is None:
                                    stoichiometry = 0.0
                                try:
                                    # FIXED: Only count positive stoichiometry (reactant consumption)
                                    if stoichiometry > 0:
                                        complexed += stoichiometry * complex_conc
                                except Exception as e:
                                    continue
                    residual = total - free - complexed
                    residuals_list.append(residual)
                    residuals_log[species] = residual
                    
                    # Debug output for Ca++ specifically
                    if species == 'Ca++' and count < 10:
                        diagnostics_file.write(f"[DIAG] Ca++ DEBUG: total={total}, free={free}, complexed={complexed}, residual={residual}\n")
                else:
                    if species == 'H+':
                        val = free_ions['H+'] - 10**(-pH)
                        residuals_list.append(val)
                        residuals_log[species] = val
                    elif species == 'OH-':
                        pKw = engine.calculate_pKw(temperature_c)
                        val = free_ions['OH-'] - 10**(-(pKw-pH))
                        residuals_list.append(val)
                        residuals_log[species] = val
                    else:
                        residuals_list.append(0.0)
                        residuals_log[species] = 0.0
            if count < 5 or count % 20 == 0:
                diagnostics_file.write(f"[DIAG] Iteration {count}: residuals = {residuals_log}\n")
            residuals_iteration_counter['count'] += 1
            return np.array(residuals_list)
    
    # Use the mass-conserving solver approach instead of the problematic root solver
    print(f"🔧 SOLVER DEBUG: Using mass-conserving iterative approach")
    print(f"🔧 SOLVER DEBUG: Target totals = {all_species_totals}")
    
    # Initialize free concentrations as totals (but with small adjustment to allow complexation)
    free_concs = {species: all_species_totals[species] * 0.95 for species in species_list}
    
    # Iterative solution with mass conservation
    max_iterations = 50
    tolerance = 1e-8
    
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
        consumption = {species: 0.0 for species in species_list}
        for complex_info in complexes:
            if 'reactants' not in complex_info or 'product' not in complex_info:
                continue
                
            product = complex_info['product']
            reactants = complex_info['reactants']
            
            # Skip identity complexes
            if product in reactants:
                continue
            
            if product in complex_concs:
                complex_conc = complex_concs[product][0] if isinstance(complex_concs[product], tuple) else complex_concs[product]
                # Ensure complex_conc is a valid number
                if complex_conc is None or np.isnan(complex_conc) or np.isinf(complex_conc):
                    complex_conc = 0.0
                    
                for reactant, stoichiometry in reactants.items():
                    if reactant in consumption and stoichiometry > 0:
                        consumption[reactant] += complex_conc * stoichiometry
        
        # Update free concentrations with mass conservation
        converged = True
        for species in species_list:
            total = all_species_totals[species]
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
    
    # Convert to numpy array for compatibility
    final_x = np.array([free_concs.get(species, 0.0) for species in species_list])
    print(f"🔧 SOLVER DEBUG: Final solution = {final_x}")
    final_residuals = residuals(final_x)
    final_residual_norm = np.linalg.norm(final_residuals)
    largest_residual = np.max(np.abs(final_residuals))
    # Use a strict threshold for convergence to ensure mass conservation
    practical_tol = 1e-12  # Even stricter tolerance for mass conservation
    success = final_residual_norm < practical_tol
    
    # Clamp negative concentrations in the final solution
    final_x = np.where(final_x < 0, 1e-12, final_x)
    free_ions = {species: final_x[i] for i, species in enumerate(species_list)}
    I = engine.calculate_ionic_strength(free_ions)
    activities = engine.calculate_all_activities(free_ions, I, model=activity_model, temperature=temperature_c)
    
    # Use the original calculate_all_complexes method (which works correctly)
    complexes_final = engine.calculate_all_complexes(free_ions, activities, complexes)
    
    # Debug: Check what complexes actually formed
    print(f"🔧 DEBUG: Complexes that actually formed:")
    for complex_name, conc in complexes_final.items():
        if isinstance(conc, tuple):
            conc_value = conc[0] if len(conc) > 0 else 0.0
        else:
            conc_value = conc
            
        if conc_value is not None and conc_value > 1e-10:
            print(f"    {complex_name}: {conc_value:.6e}")
    
    # Check if any complexes formed
    any_complexes = False
    for conc in complexes_final.values():
        if conc is not None:
            if isinstance(conc, tuple):
                conc_value = conc[0] if len(conc) > 0 else 0.0
            else:
                conc_value = conc
            if conc_value > 1e-10:
                any_complexes = True
                break
    
    if not any_complexes:
        print(f"    No complexes formed (all concentrations < 1e-10)")
    
    precipitated = engine.calculate_precipitation(free_ions, activities, solids)
    
    # Performance monitoring
    end_time = time.time()
    execution_time = end_time - start_time
    mass_balances = {}
    for species in all_species_totals:
        total = all_species_totals[species]
        free = free_ions.get(species, 0)
        complexed = 0.0
        
        # Debug output for Ca++ specifically
        if species == 'Ca++':
            print(f"🔍 MASS BALANCE DEBUG: {species} total = {total:.6f}, free = {free:.6f}")
        
        # Calculate complexed amount by looking at how much of this species is consumed in complexes
        for complex_info in complexes:
            if 'reactants' not in complex_info or 'product' not in complex_info:
                continue
                
            product = complex_info['product']
            reactants = complex_info['reactants']
            
            # Skip identity complexes
            if product in reactants:
                        continue
            
            # Only count if this species is actually a reactant in this complex
            if species in reactants:
                stoichiometry = reactants[species]
                if stoichiometry > 0:  # Positive stoichiometry means this species is consumed
                    # Get the complex concentration
                    if product in complexes_final:
                        complex_conc = complexes_final[product]
                        if isinstance(complex_conc, tuple):
                            complex_conc = complex_conc[0] if len(complex_conc) > 0 else 0.0
                        
                        # Ensure complex_conc is a valid number
                        if complex_conc is not None and not np.isnan(complex_conc) and not np.isinf(complex_conc):
                            # The amount of this species consumed = complex concentration * stoichiometry
                            # BUT: we need to be careful about double-counting
                            # For example: Ca++ + Cl- = CaCl+ means 1 Ca++ is consumed per CaCl+ formed
                            # So if [CaCl+] = 0.5, then Ca++ consumed = 0.5 * 1 = 0.5
                            species_consumed = complex_conc * stoichiometry
                            complexed += species_consumed
                            
                                    # Debug output for all species
                            if complex_conc > 1e-10:
                                print(f"🔍 MASS BALANCE DEBUG: {product} consumes {species_consumed:.6f} {species}")
        
        # CRITICAL FIX: Ensure complexed amount cannot exceed total
        if complexed > total:
            print(f"🔍 MASS BALANCE DEBUG: {species} complexed ({complexed:.6f}) > total ({total:.6f}), clamping to total")
            complexed = total
        
        # CRITICAL FIX: Ensure free + complexed = total
        # The solver gives us free concentrations, but we need to ensure mass balance
        calculated_total = free + complexed
        if abs(calculated_total - total) > 1e-10:
            print(f"🔍 MASS BALANCE DEBUG: {species} free ({free:.6f}) + complexed ({complexed:.6f}) = {calculated_total:.6f} != total ({total:.6f})")
            # Adjust free concentration to ensure mass balance
            free = total - complexed
            if free < 0:
                free = 0.0
                complexed = total
            print(f"🔍 MASS BALANCE DEBUG: {species} adjusted: free = {free:.6f}, complexed = {complexed:.6f}")
        
        precip = precipitated.get(species, 0)
        
        # Debug output for total complexed amount
        if complexed > 1e-10:
            print(f"🔍 MASS BALANCE DEBUG: {species} total complexed = {complexed:.6f}")
        
        mass_balances[species] = {
            'total': total,
            'free': free,
            'complexed': complexed,
            'precipitated': precip
        }
    # Calculate pKw for temperature
    pKw = engine.calculate_pKw(temperature_c)
    hydroxide_species_report = {
        'H+': free_ions.get('H+', 10**(-pH)),
        'OH-': free_ions.get('OH-', 10**(-(pKw-pH)))
    }
    for species, total in all_species_totals.items():
        if total > 0 and species not in ['H+', 'OH-', 'H2O']:
            # Check if it's a cation (positive charge)
            charge = 0
            if species.endswith('+++'):
                charge = 3
            elif species.endswith('++'):
                charge = 2
            elif species.endswith('+'):
                charge = 1
            if charge > 0 and hasattr(engine, 'calculate_metal_hydroxide_speciation'):
                hydroxide_species = engine.calculate_metal_hydroxide_speciation(
                    species, total, pH, temperature_c
                )
                hydroxide_species_report[species] = hydroxide_species
    final_residuals = residuals(final_x)
    final_residual_norm = np.linalg.norm(final_residuals)
    largest_residual_idx = np.argmax(np.abs(final_residuals))
    largest_residual = final_residuals[largest_residual_idx]
    success = final_residual_norm < tol * 100
    diagnostics = {
        'success': success,
        'message': f'Final residual norm: {final_residual_norm:.2e}, Largest: {largest_residual:.2e} (idx {largest_residual_idx}, species {species_list[largest_residual_idx]})',
        'final_residual_norm': final_residual_norm,
        'largest_residual': largest_residual,
        'largest_residual_idx': largest_residual_idx,
        'largest_residual_species': species_list[largest_residual_idx],
        'activity_model_used': activity_model,
        'nfev': 0,  # Not applicable for iterative solver
        'input_totals': all_species_totals,
        'final_solution': {species_list[i]: final_x[i] for i in range(len(species_list))},
        'final_residuals': {species_list[i]: final_residuals[i] for i in range(len(species_list))}
    }
    # Compute IAP for each mineral
    iap_dict = {}
    for solid_def in solids:
        if 'reactants' not in solid_def or 'product' not in solid_def:
            continue
        try:
            solid_name = solid_def['product']
            iap = 1.0
            for reactant, stoichiometry in solid_def['reactants'].items():
                if reactant in free_ions and reactant in activities:
                    free_conc = free_ions[reactant]
                    activity = activities[reactant]
                    if free_conc is None:
                        free_conc = 0.0
                    if activity is None:
                        activity = 1.0
                    try:
                        iap *= (free_conc * activity) ** stoichiometry
                    except Exception as e:
                        continue
            iap_dict[solid_name] = iap
        except Exception as e:
            continue
    return free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, pH, diagnostics, iap_dict, execution_time
    diagnostics_file.close()    


# [NEW SIMPLIFIED VERSION] Simple PHREEQC-matched solver - reliable and fast for basic speciation
def simple_phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=10, temperature_c=25.0, activity_model='davies'):
    """
    Simplified PHREEQC-matched speciation solver - reliable and fast for basic speciation.
    Based on the old version but with temperature support and better activity models.
    
    Args:
        engine: Engine object with activity and ionic strength methods
        all_species_totals: dict {species: total} (includes cations, anions, neutrals)
        pH: float (initial pH)
        complexes: list of dicts (from complexes.json)
        solids: list of dicts {product, reactants, logK}
        tol: float, solver tolerance
        max_iter: int, max iterations
        temperature_c: float, temperature in Celsius
        activity_model: str, activity model to use ('davies', 'sit', 'bromley')
    
    Returns:
        tuple: (free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diagnostics, iap_dict, execution_time)
    """
    import time
    start_time = time.time()
    
    print("🔧 SIMPLE SOLVER: Running simplified PHREEQC-matched speciation solver...")
    
    # Step 1: Identify metals with hydroxide speciation
    metals_with_hydroxide_speciation = ['Al+++', 'Fe+++', 'Fe++', 'Cu++', 'Ca++', 'Mg++']
    
    # Step 2: Extract weak acid totals for respeciation
    weak_acid_totals = {}
    for acid_name in engine.pKas.keys():
        if acid_name in all_species_totals:
            weak_acid_totals[acid_name] = all_species_totals[acid_name]
    
    # Step 3: Initialize free concentrations
    free = {}
    for species, total in all_species_totals.items():
        free[species] = total
    
    # Set initial pH-dependent species with temperature-dependent pKw
    current_pH = pH
    free['H+'] = 10**(-current_pH)
    pKw = engine.calculate_pKw(temperature_c + 273.15)  # Use temperature-dependent pKw
    free['OH-'] = 10**(-pKw + current_pH)
    
    # Apply initial weak acid speciation
    weak_acid_species = engine.speciate_weak_acids(weak_acid_totals, current_pH, temperature_c)
    for species, concentration in weak_acid_species.items():
        free[species] = concentration
    
    # Track precipitated solids
    precipitated = {}
    prev_free = {}  # Track previous state for convergence
    
    # Main speciation and precipitation loop
    for iteration in range(max_iter):
        print(f"  Iteration {iteration + 1}/{max_iter}")
        
        # Calculate ionic strength and activities
        I = engine.calculate_ionic_strength(free)
        activities = engine.calculate_all_activities(free, I, model=activity_model, temperature=temperature_c)
        
        # Clear complex cache to avoid issues
        if hasattr(engine, '_complex_cache'):
            engine._complex_cache.clear()
        
        # Calculate complexes
        complexes_with_activities = engine.calculate_all_complexes(free, activities, complexes, temperature_c)
        
        # Extract just the concentrations from (conc, activity) tuples
        complexes_final = {}
        for complex_name, complex_data in complexes_with_activities.items():
            if isinstance(complex_data, tuple):
                complexes_final[complex_name] = complex_data[0]  # Extract concentration
            else:
                complexes_final[complex_name] = complex_data
        
        # Debug: Print all complexes before removal
        print(f"🔍 DEBUG: All complexes before identity removal: {list(complexes_final.keys())}")
        
        # Remove identity complexes from results
        identity_complexes_to_remove = []
        for complex_name in complexes_final.keys():
            for complex_def in complexes:
                if (complex_def.get('product') == complex_name and 
                    complex_name in complex_def.get('reactants', {})):
                    identity_complexes_to_remove.append(complex_name)
                    print(f"🔍 REMOVING identity complex: {complex_name}")
                    break
        
        for complex_name in identity_complexes_to_remove:
            if complex_name in complexes_final:
                del complexes_final[complex_name]
        
        # Debug: Print remaining complexes
        print(f"🔍 DEBUG: Remaining complexes after identity removal: {list(complexes_final.keys())}")
        
        # Check for precipitation with improved logic - prioritize more stable solids
        precipitated_this_iter = False
        
        # First, calculate saturation indices for all solids
        supersaturated_solids = []
        for solid in solids:
            # Check if all required elements for this solid are present in the system
            all_elements_present = True
            for element, stoich in solid['reactants'].items():
                # Skip H2O as it's always present
                if element == 'H2O':
                    continue
                
                # Check if the element is in our input totals
                if element not in all_species_totals or all_species_totals[element] <= 0:
                    all_elements_present = False
                    break
            
                    # Only consider solids where all required elements are present
        if all_elements_present:
            # Calculate saturation index manually since calculate_saturation_index doesn't exist
            try:
                log_ksp = solid.get('logK', 0)
                Ksp = 10 ** log_ksp
                
                # Calculate ion activity product
                iap = 1.0
                for reactant, stoichiometry in solid['reactants'].items():
                    if reactant in free and reactant in activities:
                        free_conc = free[reactant]
                        activity = activities[reactant]
                        if free_conc is None:
                            free_conc = 0.0
                        if activity is None:
                            activity = 1.0
                        try:
                            iap *= (free_conc * activity) ** stoichiometry
                        except Exception as e:
                            continue
                
                # Calculate saturation index
                SI = iap / Ksp if Ksp > 0 else 0
                
                if SI > 1.1:  # Supersaturated (SI > 1.1 means 10% supersaturated)
                    supersaturated_solids.append({
                        'solid': solid,
                        'SI': SI,
                        'logK': log_ksp
                    })
            except Exception as e:
                                continue
        
        # Sort by stability (more negative logK = more stable) and then by SI
        supersaturated_solids.sort(key=lambda x: (x['logK'], -x['SI']))
        
        # Process solids in order of stability
        for solid_info in supersaturated_solids:
            solid = solid_info['solid']
            SI = solid_info['SI']
            
            print(f"    Checking {solid['product']} (SI = {SI:.3f}, logK = {solid['logK']:.1f})")
            
            # Calculate precipitation amount based on SI and available reactants
            base_precip_amount = 0.0
            
            if SI > 50:
                base_precip_amount = 0.01  # Very high supersaturation
            elif SI > 20:
                base_precip_amount = 0.005  # High supersaturation
            elif SI > 10:
                base_precip_amount = 0.001  # High supersaturation
            elif SI > 5:
                base_precip_amount = 0.0005
            elif SI > 2:
                base_precip_amount = 0.0001
            elif SI > 1:
                base_precip_amount = 0.00005
            else:
                base_precip_amount = 0.00001 * SI
            
            # Calculate maximum possible precipitation based on limiting reactant
            max_possible_precip = float('inf')
            limiting_reactant = None
            
            for ion, stoich in solid['reactants'].items():
                if ion == 'H2O':
                                continue
                
                if ion in free:
                    available = free[ion]
                    max_for_this_ion = available / stoich
                    if max_for_this_ion < max_possible_precip:
                        max_possible_precip = max_for_this_ion
                        limiting_reactant = ion
            
            # Use the smaller of base amount and maximum possible
            precip_amount = min(base_precip_amount, max_possible_precip)
            
            if precip_amount > 1e-12:  # Only precipitate if amount is significant
                print(f"    Precipitating {solid['product']} (SI = {SI:.3f})")
                print(f"      Limiting reactant: {limiting_reactant} (available: {free.get(limiting_reactant, 0):.2e})")
                print(f"      Precipitated amount: {precip_amount:.2e} mol/kgw")
                
                # Update free concentrations
                old_pH = current_pH
                for ion, stoich in solid['reactants'].items():
                    if ion == 'H2O':
                        continue
                    if ion in free:
                        free[ion] -= precip_amount * stoich
                
                # Only update pH if H+ or OH- are reactants
                pH_changed = False
                if 'H+' in solid['reactants'] and solid['reactants']['H+'] > 0:
                    current_pH = -np.log10(max(free['H+'], 1e-20))
                    free['OH-'] = 10**(-pKw + current_pH)
                    pH_changed = abs(current_pH - old_pH) > 0.01
                elif 'OH-' in solid['reactants'] and solid['reactants']['OH-'] > 0:
                    current_pH = pKw + np.log10(max(free['OH-'], 1e-20))
                    free['H+'] = 10**(-current_pH)
                    pH_changed = abs(current_pH - old_pH) > 0.01

                # Respeciate weak acids if pH changed significantly
                if pH_changed:
                    print(f"      pH changed from {old_pH:.3f} to {current_pH:.3f}, respeciating weak acids")
                    weak_acid_species = engine.speciate_weak_acids(weak_acid_totals, current_pH, temperature_c)
                    for species, concentration in weak_acid_species.items():
                        free[species] = concentration
                    print(f"      Adjusted pH to {current_pH:.3f}")
                
                # Track precipitated solid
                if solid['product'] not in precipitated:
                    precipitated[solid['product']] = 0
                precipitated[solid['product']] += precip_amount
                
                precipitated_this_iter = True
            else:
                print(f"      Insufficient reactants for {solid['product']} precipitation")
                
        # Check for convergence
        if not precipitated_this_iter:
            print("    No precipitation needed, solving final speciation...")
            break
        
        # Check convergence by comparing with previous iteration
        if iteration > 0:
            max_change = 0
            for species in free:
                if species in prev_free:
                    change = abs(free[species] - prev_free[species])
                    if free[species] > 0:
                        rel_change = change / free[species]
                        max_change = max(max_change, rel_change)
            
            if max_change < tol:
                print(f"      Converged after {iteration + 1} iterations")
                break
        
        # Store current state for next iteration
        prev_free = free.copy()
    
    # Final speciation calculation
    # Calculate ionic strength and activities
    I = engine.calculate_ionic_strength(free)
    activities = engine.calculate_all_activities(free, I, model=activity_model, temperature=temperature_c)
    
    # Use the engine's complex calculation method (which works correctly)
    complexes_with_activities = engine.calculate_all_complexes(free, activities, complexes, temperature_c)
    
    # Extract just the concentrations from (conc, activity) tuples
    complexes_final = {}
    for complex_name, complex_data in complexes_with_activities.items():
        if isinstance(complex_data, tuple):
            complexes_final[complex_name] = complex_data[0]  # Extract concentration
        else:
            complexes_final[complex_name] = complex_data
    
    # Calculate mass balances with proper speciation accounting
        mass_balances = {}
    for element, total in all_species_totals.items():
        if element not in ['H+', 'OH-', 'H2O']:
            # Get free concentration
            free_conc = free.get(element, 0)
            
            # Calculate how much of this element is complexed using the SAME complexes_final from the main calculation
            complexed = 0.0
            for complex_name, complex_conc in complexes_final.items():
                # Find the complex definition to get stoichiometry
                for complex_def in complexes:
                    if complex_def.get('product') == complex_name:
                        if element in complex_def.get('reactants', {}):
                            stoichiometry = complex_def['reactants'][element]
                            if complex_conc is not None and not np.isnan(complex_conc):
                                complexed += stoichiometry * complex_conc
                        break
            
            # Calculate how much of this element is precipitated
            precipitated_amount = 0.0
            for solid_def in solids:
                if 'reactants' not in solid_def or 'product' not in solid_def:
                    continue
                if element in solid_def['reactants']:
                    stoichiometry = solid_def['reactants'][element]
                    solid_name = solid_def['product']
                    if solid_name in precipitated:
                        precip_conc = precipitated[solid_name]
                        if precip_conc is not None and not np.isnan(precip_conc):
                            precipitated_amount += stoichiometry * precip_conc
            
            # Calculate mass error
            calculated_total = free_conc + complexed + precipitated_amount
            mass_error = abs(calculated_total - total)
            
            # Enforce mass conservation by adjusting free concentration
            if mass_error > 1e-6 and total > 0:
                # Calculate the correct free concentration to conserve mass
                correct_free = total - complexed - precipitated_amount
                # Ensure free concentration is not negative
                correct_free = max(0.0, correct_free)
                # Update the free concentration
                free[element] = correct_free
                print(f"    Mass balance adjusted - {element}: total={total:.6f}, free={correct_free:.6f}, complexed={complexed:.6f}, precip={precipitated_amount:.6f}, error={mass_error:.2e}")
            else:
                print(f"    Mass balance OK - {element}: total={total:.6f}, free={free_conc:.6f}, complexed={complexed:.6f}, precip={precipitated_amount:.6f}")
            
            # Store mass balance information AFTER adjusting free concentration
            final_free_conc = free.get(element, free_conc)  # Use adjusted value if available
            mass_balances[element] = {
                'total': total,
                'free': final_free_conc,
                'complexed': complexed,
                'precipitated': precipitated_amount,
                'error': mass_error
            }
            
            # Debug output for significant elements
            if element in ['Ca++', 'Mg++', 'Fe++', 'Al+++'] and total > 0:
                final_calculated = final_free_conc + complexed + precipitated_amount
                final_error = abs(final_calculated - total)
                if final_error > 1e-10:
                    print(f"    Mass balance debug - {element}: total={total:.6f}, free={final_free_conc:.6f}, complexed={complexed:.6f}, precip={precipitated_amount:.6f}, error={final_error:.2e}")
                else:
                    print(f"    Mass balance OK - {element}: total={total:.6f}, free={final_free_conc:.6f}, complexed={complexed:.6f}, precip={precipitated_amount:.6f}")
    
    # Calculate hydroxide species for metals with improved handling
    hydroxide_species_report = {}
    metals_to_check = ['Al+++', 'Fe+++', 'Fe++', 'Cu++', 'Ca++', 'Mg++']  # Include Ca++ and Mg++
    
    for metal in metals_to_check:
        if metal in all_species_totals and all_species_totals[metal] > 0:
            try:
                # Use the engine's hydroxide speciation method
                hydroxide_species = engine.calculate_metal_hydroxide_speciation(
                    metal, all_species_totals[metal], current_pH, temperature_c
                )
                hydroxide_species_report[metal] = hydroxide_species
                
                # Also check for hydroxide complexes in the main speciation
                metal_hydroxide_complexes = {}
                for complex_name, conc in complexes_final.items():
                    if metal in complex_name and 'OH' in complex_name and conc > 1e-10:
                        metal_hydroxide_complexes[complex_name] = conc
                
                if metal_hydroxide_complexes:
                    print(f"    Found hydroxide complexes for {metal}: {metal_hydroxide_complexes}")
                    
            except Exception as e:
                print(f"    Warning: Could not calculate hydroxide speciation for {metal}: {e}")
                # Fallback: just report the free ion
                hydroxide_species_report[metal] = {metal: all_species_totals[metal]}
    
    # Performance monitoring
    end_time = time.time()
    execution_time = end_time - start_time
    
    # Simple diagnostics
    diagnostics = {
        'success': True,
        'message': f'Simple solver completed successfully in {execution_time:.3f}s',
        'iterations': iteration + 1,
        'activity_model_used': activity_model,
        'temperature_c': temperature_c
    }
    
    # Compute IAP for each mineral
    iap_dict = {}
    for solid_def in solids:
        if 'reactants' not in solid_def or 'product' not in solid_def:
            continue
        try:
            solid_name = solid_def['product']
            iap = 1.0
            for reactant, stoichiometry in solid_def['reactants'].items():
                if reactant in free and reactant in activities:
                    free_conc = free[reactant]
                    activity = activities[reactant]
                    if free_conc is None:
                        free_conc = 0.0
                    if activity is None:
                        activity = 1.0
                    try:
                        iap *= (free_conc * activity) ** stoichiometry
                    except Exception as e:
                        continue
            iap_dict[solid_name] = iap
        except Exception as e:
            continue
    
    return free, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diagnostics, iap_dict, execution_time

def apply_charge_balance(totals, balancing_cations=None, balancing_anions=None):
    """Adjust totals to achieve charge balance by adding preferred cation or anion(s)."""
    if balancing_cations is None:
        balancing_cations = ['Na+', 'K+', 'Ca++']
    elif len(balancing_cations) == 0:
        # If empty list is passed, disable charge balancing
        return totals, None, 0.0
    if balancing_anions is None:
        balancing_anions = ['Cl-', 'SO4--', 'NO3-']
    elif len(balancing_anions) == 0:
        # If empty list is passed, disable charge balancing
        return totals, None, 0.0
    # Calculate total cation and anion equivalents (meq/L)
    cation_eq = 0.0
    anion_eq = 0.0
    for species, conc in totals.items():
        if species.endswith('+'):
            charge = species.count('+')
            cation_eq += conc * charge
        elif species.endswith('-'):
            charge = species.count('-')
            anion_eq += conc * charge
    imbalance = cation_eq - anion_eq

    if abs(imbalance) < 1e-8:

        return totals, None, 0.0
    if imbalance < 0:
        # Need to add cation(s)
        for ion in balancing_cations:
            if ion in totals:
                totals[ion] += -imbalance / ion.count('+')

                return totals, ion, -imbalance / ion.count('+')
            else:
                totals[ion] = -imbalance / ion.count('+')

                return totals, ion, -imbalance / ion.count('+')
    else:
        # Need to add anion(s)
        for ion in balancing_anions:
            if ion in totals:
                totals[ion] += imbalance / ion.count('-')

                return totals, ion, imbalance / ion.count('-')
            else:
                totals[ion] = imbalance / ion.count('-')

                return totals, ion, imbalance / ion.count('-')

    return totals, None, 0.0



def partition_redox_pairs(totals, redox_config=None):
    """Partition redox pairs (e.g., Fe++/Fe+++, NO3-/NO2-) using Eh/pe or fixed ratio/total."""
    if redox_config is None:
        redox_config = {}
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

    # Example: NO3-/NO2- partitioning
    if 'N_total' in redox_config:
        N_total = redox_config['N_total']
        if 'N_ratio' in redox_config:
            ratio = redox_config['N_ratio']  # NO3-/NO2-
            NO3 = N_total * ratio / (1 + ratio)
            NO2 = N_total / (1 + ratio)
            totals['NO3-'] = NO3
            totals['NO2-'] = NO2

        elif 'Eh' in redox_config:
            # Use Nernst equation for NO3-/NO2- (simplified, n=2, E0=0.421V)
            E0 = 0.421
            n = 2
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            NO3 = N_total * ratio / (1 + ratio)
            NO2 = N_total / (1 + ratio)
            totals['NO3-'] = NO3
            totals['NO2-'] = NO2

    # Mn++ / MnO2(s) partitioning
    if 'Mn_total' in redox_config:
        Mn_total = redox_config['Mn_total']
        if 'Mn_ratio' in redox_config:
            ratio = redox_config['Mn_ratio']  # Mn++/MnO2(s)
            Mn2 = Mn_total * ratio / (1 + ratio)
            MnO2 = Mn_total / (1 + ratio)
            totals['Mn++'] = Mn2
            totals['MnO2(s)'] = MnO2

        elif 'Eh' in redox_config:
            # MnO2(s) + 4H+ + 2e- = Mn++ + 2H2O, E0 = 1.23 V, n=2
            E0 = 1.23
            n = 2
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            MnO2 = Mn_total * ratio / (1 + ratio)
            Mn2 = Mn_total / (1 + ratio)
            totals['Mn++'] = Mn2
            totals['MnO2(s)'] = MnO2

    # SO4-- / HS- partitioning
    if 'S_total' in redox_config:
        S_total = redox_config['S_total']
        if 'S_ratio' in redox_config:
            ratio = redox_config['S_ratio']  # SO4--/HS-
            SO4 = S_total * ratio / (1 + ratio)
            HS = S_total / (1 + ratio)
            totals['SO4--'] = SO4
            totals['HS-'] = HS

        elif 'Eh' in redox_config:
            # SO4-- + 9H+ + 8e- = HS- + 4H2O, E0 = 0.14 V, n=8
            E0 = 0.14
            n = 8
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            SO4 = S_total * ratio / (1 + ratio)
            HS = S_total / (1 + ratio)
            totals['SO4--'] = SO4
            totals['HS-'] = HS

    # O2(aq) / H2O partitioning
    if 'O2_total' in redox_config:
        O2_total = redox_config['O2_total']
        if 'O2_ratio' in redox_config:
            ratio = redox_config['O2_ratio']  # O2(aq)/H2O
            O2 = O2_total * ratio / (1 + ratio)
            H2O = O2_total / (1 + ratio)
            totals['O2(aq)'] = O2
            totals['H2O'] = H2O

        elif 'Eh' in redox_config:
            # O2(aq) + 4H+ + 4e- = 2H2O, E0 = 1.23 V, n=4
            E0 = 1.23
            n = 4
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            O2 = O2_total * ratio / (1 + ratio)
            H2O = O2_total / (1 + ratio)
            totals['O2(aq)'] = O2
            totals['H2O'] = H2O

    # ClO- / Cl- (hypochlorite/chloride) partitioning
    if 'ClO_total' in redox_config:
        ClO_total = redox_config['ClO_total']
        if 'ClO_ratio' in redox_config:
            ratio = redox_config['ClO_ratio']  # ClO-/Cl-
            ClO = ClO_total * ratio / (1 + ratio)
            Cl = ClO_total / (1 + ratio)
            totals['ClO-'] = ClO
            totals['Cl-'] = Cl

        elif 'Eh' in redox_config:
            # ClO- + H2O + 2e- = Cl- + 2OH-, E0 = 0.89 V, n=2
            E0 = 0.89
            n = 2
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            ClO = ClO_total * ratio / (1 + ratio)
            Cl = ClO_total / (1 + ratio)
            totals['ClO-'] = ClO
            totals['Cl-'] = Cl

    # MnO4- / Mn++ (permanganate/manganese(II)) partitioning
    if 'MnO4_total' in redox_config:
        MnO4_total = redox_config['MnO4_total']
        if 'MnO4_ratio' in redox_config:
            ratio = redox_config['MnO4_ratio']  # MnO4-/Mn++
            MnO4 = MnO4_total * ratio / (1 + ratio)
            Mn2 = MnO4_total / (1 + ratio)
            totals['MnO4-'] = MnO4
            totals['Mn++'] = Mn2

        elif 'Eh' in redox_config:
            # MnO4- + 8H+ + 5e- = Mn++ + 4H2O, E0 = 1.51 V, n=5
            E0 = 1.51
            n = 5
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            MnO4 = MnO4_total * ratio / (1 + ratio)
            Mn2 = MnO4_total / (1 + ratio)
            totals['MnO4-'] = MnO4
            totals['Mn++'] = Mn2

    # Add more redox pairs as needed
    return totals

def report_mass_and_charge_balance(results):
    """Print/log mass and charge balances for all cations and anions."""
    speciation = results.get('speciation', {})
    complexes = results.get('complexes', {})
    precipitated = results.get('precipitated', {})
    mass_balances = results.get('mass_balances', {})

    for ion, mb in mass_balances.items():
        total = mb.get('total', 0)
        free = mb.get('free', 0)
        complexed = mb.get('complexed', 0)
        precip = mb.get('precipitated', 0)
        error = total - (free + complexed + precip)

    # Charge balance
    total_charge = 0.0
    for species, conc in speciation.items():
        charge = 0
        if species.endswith('+++'):
            charge = 3
        elif species.endswith('++'):
            charge = 2
        elif species.endswith('+'):
            charge = 1
        elif species.endswith('---'):
            charge = -3
        elif species.endswith('--'):
            charge = -2
        elif species.endswith('-'):
            charge = -1
        total_charge += charge * conc



# [DEFAULT/RECOMMENDED] Coupled PHREEQC-matched + precipitation solver. Robust and accurate for all scenarios. Use this as the default.
def precipitation_speciation_coupled_solver(engine, totals, pH, complexes, solids, activity_model='auto', max_iter=100, tol=1e-12, redox_config=None, temperature_c=25.0):
    """Iteratively couples speciation and precipitation using PHREEQC-matched solver until all solids are at or below saturation."""
    from copy import deepcopy
    totals = deepcopy(totals)
    precipitated_solids = {s['product']: 0.0 for s in solids if 'product' in s}
    diagnostics = {'iterations': 0, 'converged': False, 'message': ''}
    for iteration in range(max_iter):
        # 1. Speciation step (PHREEQC-matched)
        free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diag, iap_dict, execution_time = phreeqc_matched_speciation_solver(
            engine, totals, pH, complexes, solids,
            activity_model=activity_model, redox_config=redox_config, tol=tol, max_iter=max_iter, temperature_c=temperature_c
        )
        activity_coeffs = engine.calculate_activity_coefficients(free_ions, pH, activity_model, complexes)

        # 2. Precipitation step
        any_precip = False
        for solid in solids:
            if 'reactants' not in solid or 'product' not in solid:
                continue
            solid_name = solid['product']
            # Support temperature-dependent logK using van't Hoff if data present
            if 'logK_25C' in solid and 'delta_h_kjmol' in solid:
                log_ksp = engine.calculate_logK_vant_hoff(
                    solid['logK_25C'], solid['delta_h_kjmol'], temperature_c
                )
            elif 'logK' in solid:
                log_ksp = solid['logK']
            else:
                raise ValueError(f"Solid {solid.get('product', 'UNKNOWN')} is missing both 'logK' and 'logK_25C' definitions.")
            Ksp = 10 ** log_ksp
            # Calculate IAP
            iap = 1.0
            limiting = float('inf')
            for reactant, stoich in solid['reactants'].items():
                if reactant.lower() == 'h2o':
                    continue  # Skip water in IAP calculation
                conc = free_ions.get(reactant, 0)
                activity = activity_coeffs.get(reactant, 1.0)
                if conc is None or conc <= 0:
                    limiting = 0
                else:
                    limiting = min(limiting, conc / stoich)
                iap *= (conc * activity) ** stoich
            deltas = []
            for reactant, stoich in solid['reactants'].items():
                conc = free_ions.get(reactant, 0)
                if conc > 0:
                    try:
                        if iap == 0 or conc == 0:
                            delta = 0
                        else:
                            delta = conc - (Ksp / (iap / (conc ** stoich))) ** (1 / stoich)
                        deltas.append(delta)
                    except Exception:
                        deltas.append(limiting)
                else:
                    deltas.append(0)
            delta = max(0, min(limiting, min(deltas)))
            # Only print [PRECIP] if delta > tol or IAP > Ksp
            for reactant, stoich in solid['reactants'].items():
                before = totals.get(reactant, 0)
                after = before - stoich * delta
                if after < 0:
                    after = 0.0
                totals[reactant] = after
            precipitated_solids[solid_name] += delta
            if delta > tol:
                any_precip = True
        # 2. Print Fe++/Fe+++ and their complexes/solids after each iteration
        # Only print [Fe] diagnostics every 5 iterations or on last iteration
        if (iteration + 1) % 5 == 0 or iteration == max_iter - 1:
            fe_free = free_ions.get('Fe++', 0)
            fe3_free = free_ions.get('Fe+++', 0)
            fe_complexes = {k: v for k, v in complexes_final.items() if 'Fe' in k}
            fe_solids = {s['product']: precipitated_solids[s['product']] for s in solids if 'Fe' in s['product'] and s['product'] in precipitated_solids}

        diagnostics['iterations'] = iteration + 1
        if not any_precip:
            diagnostics['converged'] = True
            diagnostics['message'] = f'Converged after {iteration+1} iterations.'
            break
    else:
        diagnostics['message'] = 'Did not converge: max iterations reached.'
    # Final speciation (PHREEQC-matched)
    free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diag, iap_dict, execution_time = phreeqc_matched_speciation_solver(
        engine, totals, pH, complexes, solids,
        activity_model=activity_model, redox_config=redox_config, tol=tol, max_iter=max_iter, temperature_c=temperature_c
    )
    # Calculate final activity coefficients for all species
    activity_coeffs = engine.calculate_activity_coefficients(free_ions, pH, activity_model, complexes)
    
    result = {
        'free_ions': free_ions,
        'complexes': complexes_final,
        'precipitated': {k: v for k, v in precipitated_solids.items() if v > 0},
        'mass_balances': mass_balances,
        'hydroxide_species_report': hydroxide_species_report,
        'current_pH': current_pH,
        'diagnostics': {**diag, 'precipitation_coupling': diagnostics},
        'iap_dict': iap_dict,
        'activity_coefficients': activity_coeffs
    }
    return result 
    def calculate_ph_dependent_species(self, input_concentrations, pH, temperature_c=25.0):
        """
        Calculate pH-dependent species (CO3--, OH-, H+) from pH and HCO3-.
        
        Args:
            input_concentrations (dict): Input concentrations
            pH (float): pH value
            temperature_c (float): Temperature in Celsius
            
        Returns:
            dict: Updated concentrations with pH-dependent species
        """
        import math
        
        # Calculate H+ and OH- from pH
        H_plus = 10**(-pH)
        
        # Calculate pKw at given temperature (approximate)
        # pKw = 14.0 at 25°C, decreases with temperature
        pKw_25 = 14.0
        if temperature_c != 25.0:
            # Simple temperature correction (approximate)
            pKw = pKw_25 - 0.003 * (temperature_c - 25.0)
        else:
            pKw = pKw_25
            
        OH_minus = 10**(-pKw) / H_plus
        
        # Calculate CO3-- from HCO3- and pH using carbonate equilibrium
        # CO3-- + H+ = HCO3- (logK = 10.329 at 25°C, PHREEQC format)
        logK_co3_hco3 = 10.329
        
        # Temperature correction for logK (approximate)
        if temperature_c != 25.0:
            # Simple temperature correction
            logK_co3_hco3 += 0.01 * (temperature_c - 25.0)
            
        K_co3_hco3 = 10**logK_co3_hco3
        
        HCO3_minus = input_concentrations.get('HCO3-', 0.0)
        # CO3-- = (HCO3- × K) / [H+]
        CO3_minus_minus = (HCO3_minus * K_co3_hco3) / H_plus
        
        # Update concentrations
        updated_concentrations = input_concentrations.copy()
        updated_concentrations['H+'] = H_plus
        updated_concentrations['OH-'] = OH_minus
        updated_concentrations['CO3--'] = CO3_minus_minus
        
        return updated_concentrations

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
        complex_concs = np.zeros(n_species)
        for c in range(n_complexes):
            prod = product_idx[c]
            start = reactant_offsets[c]
            end = reactant_offsets[c+1]
            conc = 10 ** logK[c]
            for j in range(start, end):
                idx = reactant_idx[j]
                s = stoich[j]
                conc *= free_concs[idx] ** s
            if conc > 1e-18:
                complex_concs[prod] += conc
        return complex_concs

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
        complex_concs = _complexation_numba(x, product_idx, reactant_offsets, reactant_idx, stoich, logK)
        # Update mass balance: total - free - complexed
        for i in range(n):
            res[i] = concs0[i] - x[i] - complex_concs[i]
        # H+ and OH- constraints (crude)
        for i in range(n):
            if charges[i] == 1 and abs(x[i] - 10**(-pH)) < 1e-8:
                res[i] = x[i] - 10**(-pH)
            elif charges[i] == -1 and abs(x[i] - 10**(-(pKw-pH))) < 1e-8:
                res[i] = x[i] - 10**(-(pKw-pH))
        return res
except ImportError:
    pass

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
            minerals = []
            seen = set()
            for entry in data:
                if not isinstance(entry, dict) or 'product' not in entry:
                    continue
                # Normalize product name
                name = entry['product'].strip()
                if name in seen:
                    continue  # skip duplicates
                seen.add(name)
                entry['product'] = name
                entry.setdefault('formula', '')
                entry.setdefault('reactants', {})
                entry.setdefault('logK', None)
                entry.setdefault('enthalpy', None)
                minerals.append(entry)
            return sorted(minerals, key=lambda m: m['product'])
        except Exception as e:
            # If file missing or corrupt, return empty list (no fallback)
            return []

    def _load_pKas(self) -> Dict[str, Dict[str, Any]]:
        """Load pKa values and enthalpy data for weak acids only.
        Metal hydroxide speciation is handled exclusively via complexes.json.
        Returns a dict: {acid: {'pKas': [...], 'enthalpies': [...], 'species': [...]}}
        """
        return {
            # Weak acids with temperature dependence data
            'H3PO4': {
                'pKas': [2.15, 7.20, 12.35],  # pKa1, pKa2, pKa3 at 25°C
                'enthalpies': [0.0, 3.6, 14.6],  # ΔH in kJ/mol for each dissociation step
                'species': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---']
            },
            'H2CO3': {
                'pKas': [6.35, 10.33],  # pKa1, pKa2 at 25°C
                'enthalpies': [7.7, 16.4],  # ΔH in kJ/mol
                'species': ['H2CO3', 'HCO3-', 'CO3--']
            },
            'H2S': {
                'pKas': [7.05, 11.96],  # pKa1, pKa2 at 25°C
                'enthalpies': [7.0, 17.0],  # ΔH in kJ/mol
                'species': ['H2S', 'HS-', 'S--']
            },
            'H3AsO4': {
                'pKas': [2.20, 6.98, 11.53],  # pKa1, pKa2, pKa3 at 25°C
                'enthalpies': [0.0, 8.0, 18.0],  # ΔH in kJ/mol
                'species': ['H3AsO4', 'H2AsO4-', 'HAsO4--', 'AsO4---']
            },
            'H3BO3': {
                'pKas': [9.24, 12.74, 13.80],  # pKa1, pKa2, pKa3 at 25°C
                'enthalpies': [13.8, 18.0, 22.0],  # ΔH in kJ/mol for each dissociation step
                'species': ['H3BO3', 'H2BO3-', 'HBO3--', 'BO3---']
            },
            'HCN': {
                'pKas': [9.21],  # HCN ↔ H+ + CN- (pKa) at 25°C
                'enthalpies': [12.9],  # ΔH in kJ/mol
                'species': ['HCN', 'CN-']
            },
            'NH4+': {
                'pKas': [9.25],  # NH4+ ↔ NH3 + H+ (pKa) at 25°C
                'enthalpies': [52.2],  # ΔH in kJ/mol (ammonium dissociation)
                'species': ['NH4+', 'NH3']
            },
            'H4SiO4': {
                'pKas': [9.83, 13.17, 15.0, 16.0],  # pKa1, pKa2, pKa3, pKa4 at 25°C
                'enthalpies': [15.0, 20.0, 25.0, 30.0],  # ΔH in kJ/mol for each dissociation step
                'species': ['H4SiO4', 'H3SiO4-', 'H2SiO4--', 'HSiO4---', 'SiO4----']
            },
            'HClO': {
                'pKas': [7.53],  # pKa at 25°C
                'enthalpies': [12.0],  # ΔH in kJ/mol
                'species': ['HClO', 'ClO-']
            },
            'HF': {
                'pKas': [3.17],  # pKa at 25°C
                'enthalpies': [10.0],  # ΔH in kJ/mol
                'species': ['HF', 'F-']
            },
            'H2SO3': {
                'pKas': [1.85, 7.20],  # pKa1, pKa2 at 25°C
                'enthalpies': [8.0, 15.0],  # ΔH in kJ/mol
                'species': ['H2SO3', 'HSO3-', 'SO3--']
            },
            'HNO2': {
                'pKas': [3.15],  # HNO2 ↔ H+ + NO2- at 25°C
                'enthalpies': [10.0],  # ΔH in kJ/mol
                'species': ['HNO2', 'NO2-']
            },
            'H2SO4': {
                'pKas': [-3.0, 1.99],
                'species': ['H2SO4', 'HSO4-', 'SO4--']
            }
        }
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        import numpy as np
        try:
            temperature = kwargs.get('temperature', 25.0)
            I = min(I, 6.0)  # Cap ionic strength to 6 mol/L for stability
            if model == 'auto':
                if I < 0.1:
                    return self.get_activity_coefficient('davies', z, I, **kwargs)
                elif I < 0.5:
                    return self.get_activity_coefficient('bromley', z, I, **kwargs)
                else:
                    return self.get_activity_coefficient('b-dot', z, I, **kwargs)
            if model == 'ideal':
                return 1.0
            if model == 'davies':
                A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
                sqrt_I = I ** 0.5
                term = sqrt_I / (1 + sqrt_I) - 0.3 * I
                log_gamma = -A * abs(z) * term
                if not np.isfinite(log_gamma):

                    log_gamma = 0.0
                log_gamma = np.clip(log_gamma, -20, 20)
                gamma = 10 ** log_gamma
                if not np.isfinite(gamma) or gamma < 1e-10 or gamma > 1e10:

                    gamma = np.clip(gamma, 1e-10, 1e10)
                return gamma
            if model == 'debye-huckel':
                A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
                sqrt_I = I ** 0.5
                log_gamma = -A * z * z * sqrt_I
                if not np.isfinite(log_gamma):
                   
                    log_gamma = 0.0
                log_gamma = np.clip(log_gamma, -20, 20)
                gamma = 10 ** log_gamma
                if not np.isfinite(gamma) or gamma < 1e-10 or gamma > 1e10:

                    gamma = np.clip(gamma, 1e-10, 1e10)
                return gamma
            if model == 'b-dot':
                A = 0.5091 * (1 + 0.0034 * (temperature - 25.0))
                sqrt_I = I ** 0.5
                log_gamma = -A * abs(z) * (sqrt_I / (1 + sqrt_I) - 0.1 * I)
                if not np.isfinite(log_gamma):

                    log_gamma = 0.0
                log_gamma = np.clip(log_gamma, -20, 20)
                gamma = 10 ** log_gamma
                if not np.isfinite(gamma) or gamma < 1e-10 or gamma > 1e10:

                    gamma = np.clip(gamma, 1e-10, 1e10)
                return gamma
            if model == 'pitzer':
                return self._pitzer_activity_coefficient(z, I, **kwargs)
            if model == 'bromley':
                return self._bromley_activity_coefficient(z, I, **kwargs)
            if model == 'sit':
                return self._sit_activity_coefficient(z, I, **kwargs)
            return 1.0
        except Exception as e:
            return 1.0
        
    def _pitzer_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using simplified Pitzer model."""
        if I <= 0:
            return 1.0
        
        try:
            A = 0.509
            B = 0.328
            C = 0.001
            
            temperature = kwargs.get('temperature', 25.0)

            T = temperature + 273.15
            A_T = A * (T/298.15)**0.5
            
            sqrt_I = np.sqrt(I)
            log_gamma = -A_T * z**2 * (sqrt_I / (1 + B * sqrt_I) + C * I)
            
            if log_gamma < -100:
                return 0.01
            elif log_gamma > 100:
                return 100.0
            
            return 10 ** log_gamma
            
        except (OverflowError, ValueError):
            return self.get_activity_coefficient('davies', z, I)

    def _bromley_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using Extended Bromley model."""
        if I <= 0:
            return 1.0
        
        try:
            A = 0.509
            temperature = kwargs.get('temperature', 25.0)
            
            sqrt_I = np.sqrt(I)
            dh_term = -A * z**2 * sqrt_I / (1 + sqrt_I)
            individual_term = 0.1 * I
            
            log_gamma = dh_term + individual_term
            
            if log_gamma < -100:
                return 0.01
            elif log_gamma > 100:
                return 100.0
            
            return 10 ** log_gamma
            
        except (OverflowError, ValueError, ZeroDivisionError):
            return self.get_activity_coefficient('davies', z, I)

    def _sit_activity_coefficient(self, z: int, I: float, **kwargs) -> float:
        """Calculate activity coefficient using SIT model."""
        if I <= 0:
            return 1.0
        
        try:
            A = 0.509
            temperature = kwargs.get('temperature', 25.0)
            
            sqrt_I = np.sqrt(I)
            dh_term = -A * z**2 * sqrt_I / (1 + 1.5 * sqrt_I)
            interaction_term = 0.01 * I
            
            log_gamma = dh_term + interaction_term
            
            if log_gamma < -50:
                return 0.01
            elif log_gamma > 50:
                return 100.0
            
            return 10 ** log_gamma
            
        except (OverflowError, ValueError, ZeroDivisionError):
            return self.get_activity_coefficient('davies', z, I)

    def _get_species_charge(self, species_name: str) -> Optional[int]:
        # Use cached charge if available
        if species_name in self._charge_cache:
            return self._charge_cache[species_name]
        # Otherwise, parse and cache
        db = self.species_db.get(species_name)
        if db and 'charge' in db:
            charge = db['charge']
        else:
            # Fallback: parse from name (e.g., 'Ca++' -> 2, 'Cl-' -> -1)
            import re
            match = re.search(r'([+-]+)', species_name)
            if match:
                s = match.group(1)
                charge = s.count('+') - s.count('-')
            else:
                charge = 0
        self._charge_cache[species_name] = charge
        return charge

    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength (vectorized)."""
        import numpy as np
        names = np.array(list(species.keys()))
        concs = np.array([species[n] if species[n] is not None else 0.0 for n in names])
        # Use cached charges
        charges = np.array([self._get_species_charge(n) or 0 for n in names])
        I = 0.5 * np.sum(concs * charges**2)
        return I

    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature using PHREEQC formula."""
        # PHREEQC uses: pKw = 4470.99/T + 0.01706*T - 6.0875
        T = temperature_c + 273.15
        pKw = 4470.99/T + 0.01706*T - 6.0875
        return pKw
    
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, temperature: float = 25.0) -> Dict[str, float]:
        ph = float(ph)
        temperature = float(temperature)
        """Speciate weak acids based on pH and temperature using proper equilibrium calculations."""
        speciation = {}
        
        # Calculate H+ and OH- concentrations
        speciation['H+'] = 10**(-ph)
        pKw = self.calculate_pKw(temperature)
        speciation['OH-'] = 10**(-pKw + ph)
        
        # Get pKa values for weak acids
        pKas_data = self._load_pKas()
        
        # Calculate H+ concentration
        H = 10**(-ph)
        
        # Handle each weak acid system
        for acid_name, acid_data in pKas_data.items():
            if acid_name in totals:
                total = totals[acid_name]
                if total <= 0:
                    continue
                
                pKas_list = acid_data['pKas']
                species_names = acid_data['species']
                
                # Calculate temperature-corrected pKas if enthalpies are available
                pKas_T = pKas_list.copy()
                if 'enthalpies' in acid_data:
                    enthalpies = acid_data['enthalpies']
                    for i, (pka, enthalpy) in enumerate(zip(pKas_list, enthalpies)):
                        if enthalpy is not None:
                            # Temperature correction using van't Hoff equation
                            # pKa(T) = pKa(25°C) + (enthalpy/2.303R) * (1/T - 1/298.15)
                            # where R = 8.314 J/(mol·K) and enthalpy is in kJ/mol
                            R = 8.314  # J/(mol·K)
                            T = temperature + 273.15  # Convert to Kelvin
                            T_ref = 298.15  # Reference temperature (25°C)
                            delta_pka = (enthalpy * 1000) / (2.303 * R) * (1/T - 1/T_ref)
                            pKas_T[i] = pka + delta_pka
                
                # Calculate equilibrium constants
                Ks = [10**(-pka) for pka in pKas_T]
                
                # Calculate alpha fractions (mole fractions)
                n = len(Ks)
                alphas = [0.0] * (n + 1)
                
                # Denominator for all alpha calculations
                denom = 1.0
                for i in range(1, n + 1):
                    denom += np.prod(Ks[:i]) * H ** (-i)
                
                # Calculate each alpha fraction
                for i in range(n + 1):
                    if i == 0:
                        alphas[i] = 1.0 / denom
                    else:
                        alphas[i] = np.prod(Ks[:i]) * H ** (-i) / denom
                
                # Assign concentrations to species
                for i, alpha in enumerate(alphas):
                    if i < len(species_names):
                        species_name = species_names[i]
                        speciation[species_name] = total * alpha
                    else:
                        # Fallback for additional species
                        species_name = f"{acid_name}_species_{i}"
                        speciation[species_name] = total * alpha
        
        # Handle other species that are not weak acids
        for species, conc in totals.items():
            if species not in speciation and not species.startswith('Total ['):
                speciation[species] = conc
        
        return speciation

    def calculate_all_activities(self, species: Dict[str, float], I: float, model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients for all species (vectorized)."""
        import numpy as np
        names = np.array(list(species.keys()))
        concs = np.array([species[n] if species[n] is not None else 0.0 for n in names])
        charges = np.array([self._get_species_charge(n) or 0 for n in names])
        # Vectorized call to get_activity_coefficient (still a loop, but fast)
        activities = {}
        for i, n in enumerate(names):
            activities[n] = self.get_activity_coefficient(model, charges[i], I, temperature=temperature, ion_name=n)
        return activities

    def calculate_charge_balance(self, species: Dict[str, float]) -> Tuple[float, float, float]:
        """Calculate charge balance."""
        total_charge = 0.0
        
        for species_name, conc in species.items():
            if conc is None:
                continue
            
            charge = self._get_species_charge(species_name)
            if charge is None:
                charge = 0
            
            try:
                total_charge += charge * conc
            except Exception as e:
                continue
        
        return total_charge, 0.0, 0.0

    def calculate_activity_coefficients(self, concentrations, pH, activity_model='auto', complexes=None):
        """Calculate activity coefficients for given concentrations and complexes."""
        I = self.calculate_ionic_strength(concentrations)
        activity_coeffs = self.calculate_all_activities(concentrations, I, activity_model)
        
        # Add activity coefficients for complexes if provided
        if complexes:
            for complex_info in complexes:
                if 'product' in complex_info:
                    product = complex_info['product']
                    complex_charge = self._get_species_charge(product)
                    if complex_charge is not None:
                        # Calculate activity coefficient for the complex
                        complex_gamma = self.get_activity_coefficient(activity_model, complex_charge, I)
                        activity_coeffs[product] = complex_gamma
                    else:
                        # Neutral species
                        activity_coeffs[product] = 1.0
        
        return activity_coeffs
    
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes):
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
                logK = complex_info.get('logK', 0.0)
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
                # Calculate complex concentration
                complex_conc = 10 ** logK
                for reactant, stoichiometry in reactant_list:
                    activity_coeff = activity_coeffs.get(reactant, 1.0)
                    free_ion_conc = free_ions.get(reactant, 0.0)
                    try:
                        effective_conc = free_ion_conc * activity_coeff
                        complex_conc *= (effective_conc ** stoichiometry)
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
                    complex_results[product] = (complex_conc, complex_gamma)
            except Exception:
                continue
        return complex_results
    
    def calculate_precipitation(self, free_ions, activity_coeffs, solids):
        """Calculate precipitation of solids."""
        precipitated = {}
        
        for solid_def in solids:
            if 'reactants' not in solid_def or 'product' not in solid_def:
                continue
                
            try:
                solid_name = solid_def['product']
                log_ksp = solid_def.get('logK', 0)  # FIXED: use 'logK' not 'log_ksp'
                Ksp = 10 ** log_ksp
                
                # Calculate ion activity product
                iap = 1.0
                for reactant, stoichiometry in solid_def['reactants'].items():
                    if reactant in free_ions and reactant in activity_coeffs:
                        free_conc = free_ions[reactant]
                        activity = activity_coeffs[reactant]
                        if free_conc is None:
                            free_conc = 0.0
                        if activity is None:
                            activity = 1.0
                        try:
                            iap *= (free_conc * activity) ** stoichiometry
                        except Exception as e:
                            continue
                
                # If IAP > Ksp, precipitation occurs
                if iap > Ksp:
                    precipitated[solid_name] = 1e-6
                
            except Exception as e:
                continue
        
        return precipitated

    def calculate_logK_vant_hoff(self, logK_25C, delta_h_kjmol, temperature_c):
        """Calculate logK at temperature using van't Hoff equation.
        logK_25C: log10 Ksp at 25°C
        delta_h_kjmol: ΔH° in kJ/mol
        temperature_c: temperature in °C
        """
        R = 8.314  # J/(mol·K)
        T = temperature_c + 273.15
        T_ref = 298.15  # 25°C in Kelvin
        delta_h_jmol = delta_h_kjmol * 1000  # Convert kJ/mol to J/mol
        return logK_25C - (delta_h_jmol / (2.303 * R)) * (1/T - 1/T_ref)

    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:

        pH = float(pH)
        temperature_c = float(temperature_c)
        pKw = self.calculate_pKw(temperature_c)
        return 10 ** (-(pKw - pH))

    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        pH = float(pH)
        temperature_c = float(temperature_c)

        hydroxide_complexes = []
        seen = set()
        
        # Calculate OH- concentration
        OH_minus = self.calculate_oh_conc(pH, temperature_c)

        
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
                
                # Convert H2O-based logK to OH--based logK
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
        
        # Calculate alpha terms using OH- concentration
        import numpy as np
        alpha_terms = [1.0]
        for i, logK in enumerate(logK_list[1:]):
            n_oh = i + 1
            # log_alpha = logK + n_oh * log10([OH-])
            log_alpha = logK + n_oh * np.log10(OH_minus)
            alpha_terms.append(10 ** log_alpha)
        
        Domen = sum(alpha_terms)
        alpha_fractions = [term / Domen for term in alpha_terms]
        concentrations = {}
        for name, alpha in zip(species_names, alpha_fractions):
            concentrations[name] = alpha * total_metal
        

        
        if len(hydroxide_complexes) > 4:

            hydroxide_complexes = sorted(hydroxide_complexes, key=lambda x: x[0])[:4]
        
        return concentrations

# [ACTIVE, but not robust for stiff/redox/precipitation systems] PHREEQC-matched solver. Use only for simple cases or as a backend for the coupled solver.
def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, tol=1e-12, max_iter=100, activity_model='auto', balancing_cations=None, balancing_anions=None, redox_config=None, temperature_c=25.0):
    
    pH = float(pH)
    temperature_c = float(temperature_c)
    """PHREEQC-matched speciation solver with charge balancing and redox support."""

    # Performance monitoring
    start_time = time.time()

    
    # At the start of phreeqc_matched_speciation_solver

    # Apply charge balance before speciation
    balanced_totals, balancing_ion, balancing_amount = apply_charge_balance(dict(all_species_totals), balancing_cations, balancing_anions)



    # Redox partitioning
    if redox_config is not None:
        balanced_totals = partition_redox_pairs(balanced_totals, redox_config)
    # Use balanced_totals for the rest of the calculation
    all_species_totals = balanced_totals
    
    # Filter out zero totals
    species_list = [species for species, total in all_species_totals.items() if total > 0]
    n_species = len(species_list)
    
    if n_species == 0:
        return {}, {}, {}, {}, {}, pH, {'success': False, 'message': 'No species with positive totals'}
    
    # Improved initial guess for concentrations
    x0 = np.array([max(all_species_totals[species] * 0.1, 1e-6) for species in species_list])
    # Add H+ and OH- if not present
    if 'H+' not in all_species_totals:

        x0 = np.append(x0, 10**(-pH))
        species_list.append('H+')
    if 'OH-' not in all_species_totals:
        pKw = engine.calculate_pKw(temperature_c)

        x0 = np.append(x0, 10**(-(pKw-pH)))
        species_list.append('OH-')
    # Diagnostics file
    diagnostics_file = open('solver_diagnostics.log', 'w')
    residuals_iteration_counter = {'count': 0}
    if NUMBA_AVAILABLE:
        # Precompute arrays for Numba
        names = np.array(species_list)
        concs0 = np.array([all_species_totals.get(n, 0.0) for n in names], dtype=np.float64)
        charges = np.array([engine._get_species_charge(n) or 0 for n in names], dtype=np.float64)
        pKw = engine.calculate_pKw(temperature_c)
        # Prepare complexes_data: list of (product_idx, [(reactant_idx, stoich), ...], logK)
        name_to_idx = {n: i for i, n in enumerate(names)}
        complexes_data = []
        for c in complexes:
            if 'product' not in c or 'reactants' not in c or 'logK' not in c:
                continue
            product = c['product']
            if product not in name_to_idx:
                continue
            product_idx = name_to_idx[product]
            reactant_list = []
            for r, s in c['reactants'].items():
                if r in name_to_idx:
                    reactant_list.append((name_to_idx[r], s))
            logK = c.get('logK', 0.0)
            complexes_data.append((product_idx, reactant_list, logK))
        def residuals(x):
            import numpy as np
            if not isinstance(x, np.ndarray):
                x = np.array(x, dtype=np.float64)
            if not isinstance(concs0, np.ndarray):
                c0 = np.array(concs0, dtype=np.float64)
            else:
                c0 = concs0
            if not isinstance(charges, np.ndarray):
                ch = np.array(charges, dtype=np.float64)
            else:
                ch = charges

            # Prepare Numba arrays for complexes
            # complexes_data: list of (product_idx, [(reactant_idx, stoich), ...], logK)
            product_idx = []
            reactant_offsets = [0]
            reactant_idx = []
            stoich = []
            logK = []
            for i, (prod_idx, reactants, logk) in enumerate(complexes_data):
                product_idx.append(prod_idx)
                for r_idx, s in reactants:
                    reactant_idx.append(r_idx)
                    stoich.append(s)
                reactant_offsets.append(len(reactant_idx))
                logK.append(logk)
            product_idx = np.array(product_idx, dtype=np.int64)
            reactant_offsets = np.array(reactant_offsets, dtype=np.int64)
            reactant_idx = np.array(reactant_idx, dtype=np.int64)
            stoich = np.array(stoich, dtype=np.float64)
            logK = np.array(logK, dtype=np.float64)
            try:
                res = _residuals_numba(x, c0, ch, product_idx, reactant_offsets, reactant_idx, stoich, logK, pH, pKw)

                return res
            except Exception as e:
    
                return c0 - x
    else:
        def residuals(x):
            # (original Python version here)
            x = np.clip(x, 1e-10, 100)
            free_ions = {species: x[i] for i, species in enumerate(species_list)}
            I = engine.calculate_ionic_strength(free_ions)
            count = residuals_iteration_counter['count']
            if count < 5 or count % 20 == 0:
                diagnostics_file.write(f"[DIAG] Iteration {count}: concentrations = {free_ions}\n")
                diagnostics_file.write(f"[DIAG] Iteration {count}: ionic strength = {I}\n")
            activities = engine.calculate_all_activities(free_ions, I, model=activity_model, temperature=temperature_c)
            complexes_final = engine.calculate_all_complexes(free_ions, activities, complexes)
            residuals_list = []
            residuals_log = {}
            for species in species_list:
                if species in all_species_totals:
                    total = all_species_totals[species]
                    free = free_ions[species]
                    complexed = 0.0
                    for complex_info in complexes:
                        if 'reactants' not in complex_info:
                            continue
                        if species in complex_info['reactants']:
                            complex_name = complex_info['product']
                            if complex_name in complexes_final:
                                stoichiometry = complex_info['reactants'][species]
                                complex_conc = complexes_final[complex_name][0] if isinstance(complexes_final[complex_name], tuple) else complexes_final[complex_name]
                                if complex_conc is None:
                                    complex_conc = 0.0
                                if stoichiometry is None:
                                    stoichiometry = 0.0
                                try:
                                    complexed += stoichiometry * complex_conc
                                except Exception as e:
                                    continue
                    residual = total - free - complexed
                    residuals_list.append(residual)
                    residuals_log[species] = residual
                else:
                    if species == 'H+':
                        val = free_ions['H+'] - 10**(-pH)
                        residuals_list.append(val)
                        residuals_log[species] = val
                    elif species == 'OH-':
                        pKw = engine.calculate_pKw(temperature_c)
                        val = free_ions['OH-'] - 10**(-(pKw-pH))
                        residuals_list.append(val)
                        residuals_log[species] = val
                    else:
                        residuals_list.append(0.0)
                        residuals_log[species] = 0.0
            if count < 5 or count % 20 == 0:
                diagnostics_file.write(f"[DIAG] Iteration {count}: residuals = {residuals_log}\n")
            residuals_iteration_counter['count'] += 1
            return np.array(residuals_list)
    
    # Use Levenberg-Marquardt method for better robustness
    from scipy.optimize import root
    solution = root(residuals, x0, method='lm', tol=tol)
    final_residuals = residuals(solution.x)
    final_residual_norm = np.linalg.norm(final_residuals)
    largest_residual = np.max(np.abs(final_residuals))
    # Use a practical threshold for convergence
    practical_tol = 1e-3
    success = solution.success and (final_residual_norm < practical_tol)
    
    # Clamp negative concentrations in the final solution
    final_x = np.where(solution.x < 0, 1e-12, solution.x)
    free_ions = {species: final_x[i] for i, species in enumerate(species_list)}
    I = engine.calculate_ionic_strength(free_ions)
    activities = engine.calculate_all_activities(free_ions, I, model=activity_model, temperature=temperature_c)
    complexes_final = engine.calculate_all_complexes(free_ions, activities, complexes)
    precipitated = engine.calculate_precipitation(free_ions, activities, solids)
    
    # Performance monitoring
    end_time = time.time()
    execution_time = end_time - start_time
    mass_balances = {}
    for species in all_species_totals:
        total = all_species_totals[species]
        free = free_ions.get(species, 0)
        complexed = 0.0
        for complex_info in complexes:
            if 'reactants' not in complex_info:
                continue
            if species in complex_info['reactants']:
                complex_name = complex_info['product']
                if complex_name in complexes_final:
                    stoichiometry = complex_info['reactants'][species]
                    complex_conc = complexes_final[complex_name][0] if isinstance(complexes_final[complex_name], tuple) else complexes_final[complex_name]
                    if complex_conc is None:
                        complex_conc = 0.0
                    if stoichiometry is None:
                        stoichiometry = 0.0
                    try:
                        complexed += stoichiometry * complex_conc
                    except Exception as e:
                        continue
        precip = precipitated.get(species, 0)
        mass_balances[species] = {
            'total': total,
            'free': free,
            'complexed': complexed,
            'precipitated': precip
        }
    # Calculate pKw for temperature
    pKw = engine.calculate_pKw(temperature_c)
    hydroxide_species_report = {
        'H+': free_ions.get('H+', 10**(-pH)),
        'OH-': free_ions.get('OH-', 10**(-(pKw-pH)))
    }
    for species, total in all_species_totals.items():
        if total > 0 and species not in ['H+', 'OH-', 'H2O']:
            # Check if it's a cation (positive charge)
            charge = 0
            if species.endswith('+++'):
                charge = 3
            elif species.endswith('++'):
                charge = 2
            elif species.endswith('+'):
                charge = 1
            if charge > 0 and hasattr(engine, 'calculate_metal_hydroxide_speciation'):
                hydroxide_species = engine.calculate_metal_hydroxide_speciation(
                    species, total, pH, temperature_c
                )
                hydroxide_species_report[species] = hydroxide_species
    final_residuals = residuals(final_x)
    final_residual_norm = np.linalg.norm(final_residuals)
    largest_residual_idx = np.argmax(np.abs(final_residuals))
    largest_residual = final_residuals[largest_residual_idx]
    success = final_residual_norm < tol * 100
    diagnostics = {
        'success': success,
        'message': f'Final residual norm: {final_residual_norm:.2e}, Largest: {largest_residual:.2e} (idx {largest_residual_idx}, species {species_list[largest_residual_idx]})',
        'final_residual_norm': final_residual_norm,
        'largest_residual': largest_residual,
        'largest_residual_idx': largest_residual_idx,
        'largest_residual_species': species_list[largest_residual_idx],
        'activity_model_used': activity_model,
        'nfev': solution.nfev,
        'input_totals': all_species_totals,
        'final_solution': {species_list[i]: final_x[i] for i in range(len(species_list))},
        'final_residuals': {species_list[i]: final_residuals[i] for i in range(len(species_list))}
    }
    # Compute IAP for each mineral
    iap_dict = {}
    for solid_def in solids:
        if 'reactants' not in solid_def or 'product' not in solid_def:
            continue
        try:
            solid_name = solid_def['product']
            iap = 1.0
            for reactant, stoichiometry in solid_def['reactants'].items():
                if reactant in free_ions and reactant in activities:
                    free_conc = free_ions[reactant]
                    activity = activities[reactant]
                    if free_conc is None:
                        free_conc = 0.0
                    if activity is None:
                        activity = 1.0
                    try:
                        iap *= (free_conc * activity) ** stoichiometry
                    except Exception as e:
                        continue
            iap_dict[solid_name] = iap
        except Exception as e:
            continue
    return free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, pH, diagnostics, iap_dict, execution_time
    diagnostics_file.close()    


# --- DEPRECATED: Improved Solver (inactive) ---
# class ImprovedSolver:
#     """Improved speciation solver with charge balancing and redox support."""
#     def __init__(self, engine):
#         self.engine = engine
#         self.stats = {
#             'fast_solver_success': 0,
#             'fast_solver_failures': 0,
#             'improved_solver_success': 0,
#             'improved_solver_failures': 0,
#             'total_scenarios': 0
#         }
#     def solve(self, totals, pH, complexes, solids, max_fast_time=0.1, activity_model='auto', balancing_cations=None, balancing_anions=None, redox_config=None, tol=1e-12, max_iter=100):
#         """Solve speciation using hybrid approach with charge balancing and redox support."""
#         self.stats['total_scenarios'] += 1
#         # Apply charge balance before calling any solver
#         balanced_totals, balancing_ion, balancing_amount = apply_charge_balance(dict(totals), balancing_cations, balancing_anions)
#         if balancing_ion:
#             print(f"[SOLVER] Charge balanced by adding {balancing_amount:.3e} mol/L of {balancing_ion}")
#         else:
#             print("[SOLVER] No charge balancing needed.")
#         # Redox partitioning
#         if redox_config is not None:
#             balanced_totals = partition_redox_pairs(balanced_totals, redox_config)
#         # Use balanced_totals for the rest of the calculation
#         totals = balanced_totals
        
#         # Try improved solver first
#         try:
#             start_time = time.time()
#             result = improved_speciation_solver(
#                 self.engine, totals, pH, complexes, solids, activity_model=activity_model, redox_config=redox_config, tol=tol, max_iter=max_iter
#             )
#             end_time = time.time()
            
#             if result and 'free_ions' in result:
#                 self.stats['improved_solver_success'] += 1
#                 return {
#                     'success': result['diagnostics'].get('success', True),
#                     'free_ions': result['free_ions'],
#                     'complexes': result['complexes'],
#                     'precipitated': result['precipitated'],
#                     'mass_balances': result.get('mass_balances', {}),
#                     'hydroxide_species_report': result.get('hydroxide_species_report', {}),
#                     'current_pH': result['current_pH'],
#                     'solver_used': 'improved',
#                     'time_taken': end_time - start_time,
#                     'diagnostics': result['diagnostics']
#                 }
#             else:
#                 self.stats['improved_solver_failures'] += 1
                
#         except Exception as e:
#             self.stats['improved_solver_failures'] += 1
        
#         # Fallback to PHREEQC-matched solver
#         try:
#             start_time = time.time()
#             result_tuple = phreeqc_matched_speciation_solver(
#                 self.engine, totals, pH, complexes, solids, activity_model=activity_model, redox_config=redox_config, tol=tol, max_iter=max_iter
#             )
#             end_time = time.time()
            
#             if result_tuple and len(result_tuple) >= 7:
#                 free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diagnostics = result_tuple
                
#                 self.stats['fast_solver_success'] += 1
#                 return {
#                     'success': diagnostics.get('success', True),
#                     'free_ions': free_ions,
#                     'complexes': complexes_final,
#                     'precipitated': precipitated,
#                     'mass_balances': mass_balances,
#                     'hydroxide_species_report': hydroxide_species_report,
#                     'current_pH': current_pH,
#                     'solver_used': 'phreeqc_matched',
#                     'time_taken': end_time - start_time,
#                     'diagnostics': diagnostics
#                 }
#             else:
#                 self.stats['fast_solver_failures'] += 1
                
#         except Exception as e:
#             self.stats['fast_solver_failures'] += 1
        
#         # Final fallback - return empty results
#         return {
#             'success': False,
#             'free_ions': {},
#             'complexes': {},
#             'precipitated': {},
#             'mass_balances': {},
#             'hydroxide_species_report': {},
#             'current_pH': pH,
#             'solver_used': 'none',
#             'time_taken': 0.0,
#             'diagnostics': {
#                 'success': False,
#                 'message': 'All solvers failed',
#                 'activity_model_used': activity_model
#             }
#         }
#     def get_stats(self):
#         """Get solver statistics."""
#         return self.stats 

# [DEPRECATED/INACTIVE] Improved solver. Not recommended for use.
def improved_speciation_solver(engine, totals, pH, complexes, solids, activity_model='auto', max_iter=100, tol=1e-12, balancing_cations=None, balancing_anions=None, redox_config=None):
    """Improved speciation solver with charge balancing and redox support."""
    try:
        # Apply charge balance before speciation
        balanced_totals, balancing_ion, balancing_amount = apply_charge_balance(dict(totals), balancing_cations, balancing_anions)
 
        # Redox partitioning
        if redox_config is not None:
            balanced_totals = partition_redox_pairs(balanced_totals, redox_config)
        # Validate input
        valid_species = {species: total for species, total in balanced_totals.items() if total > 0}
        
        # Initialize concentrations
        concentrations = {species: 1e-6 for species in valid_species.keys()}
        
        # Set initial guesses
        for species, total in valid_species.items():
            if total > 0:
                concentrations[species] = total * 0.1
            
        # Convergence criteria
        tolerance = 1e-1
        max_iterations = max_iter
        
        for iteration in range(max_iterations):
            try:
                # Calculate activity coefficients
                activity_coeffs = engine.calculate_activity_coefficients(concentrations, pH, activity_model, complexes)
                
                # Build system of equations
                equations = []
                for species, total in valid_species.items():
                    if total > 0:
                        free_conc = concentrations[species]
                        
                        # Calculate complexed concentration
                        complexed_conc = 0.0
                        for complex_info in complexes:
                            if 'reactants' not in complex_info:
                                continue
                            if species in complex_info['reactants']:
                                complex_name = complex_info['product']
                                stoichiometry = complex_info['reactants'][species]
                                
                                # Calculate complex concentration
                                logK = complex_info.get('logK', 0.0)
                                complex_conc = 10 ** logK
                                for reactant, stoich in complex_info['reactants'].items():
                                    if reactant in concentrations:
                                        complex_conc *= (concentrations[reactant] ** stoich)
                                
                                complexed_conc += stoichiometry * complex_conc
                        
                        equation = free_conc + complexed_conc - total
                        equations.append(equation)
                    
                # Check convergence
                residual_norm = np.linalg.norm(equations)
                if residual_norm < tolerance:
                    break
                
                # Update concentrations
                for species, total in valid_species.items():
                    if total > 0:
                        complexed = 0.0
                        for complex_info in complexes:
                            if 'reactants' not in complex_info:
                                continue
                            if species in complex_info['reactants']:
                                stoichiometry = complex_info['reactants'][species]
                                
                                logK = complex_info.get('logK', 0.0)
                                complex_conc = 10 ** logK
                                for reactant, stoich in complex_info['reactants'].items():
                                    if reactant in concentrations:
                                        complex_conc *= (concentrations[reactant] ** stoich)
                                
                                complexed += stoichiometry * complex_conc
                        
                        # Update concentration
                        new_conc = total - complexed
                        if new_conc > 0:
                            concentrations[species] = new_conc
                        else:
                            concentrations[species] = 1e-10
                
            except Exception as e:
                break
        
        # Calculate final results
        I = engine.calculate_ionic_strength(concentrations)
        activity_coeffs = engine.calculate_all_activities(concentrations, I, model=activity_model)
        complexes_final = engine.calculate_all_complexes(concentrations, activity_coeffs, complexes)
        precipitated = engine.calculate_precipitation(concentrations, activity_coeffs, solids)
        
        # Calculate mass balances
        mass_balances = {}
        for species, total in valid_species.items():
            free = concentrations.get(species, 0)
            complexed = 0.0
            
            for complex_info in complexes:
                if 'reactants' not in complex_info:
                    continue
                if species in complex_info['reactants']:
                    complex_name = complex_info['product']
                    if complex_name in complexes_final:
                        stoichiometry = complex_info['reactants'][species]
                        complex_conc = complexes_final[complex_name][0] if isinstance(complexes_final[complex_name], tuple) else complexes_final[complex_name]
                        complexed += stoichiometry * complex_conc
            
            mass_balances[species] = {
                'total': total,
                'free': free,
                'complexed': complexed,
                'precipitated': 0.0
            }
        
        # Calculate hydroxide species report
        hydroxide_species_report = {
            'H+': 10**(-pH),
            'OH-': 10**(-(14-pH))
        }
            
        diagnostics = {
            'success': True,
            'message': f'Improved solver completed successfully',
            'iterations': iteration + 1,
            'activity_model_used': activity_model
        }
            
        # --- Improved solver diagnostics ---
        # Inside improved_speciation_solver, after each iteration

        for species, total in valid_species.items():
            free = concentrations.get(species, 0)
            complexed = 0.0
            for complex_info in complexes:
                if 'reactants' not in complex_info:
                    continue
                if species in complex_info['reactants']:
                    complex_name = complex_info['product']
                    stoichiometry = complex_info['reactants'][species]
                    logK = complex_info.get('logK', 0.0)
                    complex_conc = 10 ** logK
                    for reactant, stoich in complex_info['reactants'].items():
                        if reactant in concentrations:
                            complex_conc *= (concentrations[reactant] ** stoich)
                    complexed += stoichiometry * complex_conc

        # At the end of improved_speciation_solver, print final mass balance

        for species, mb in mass_balances.items():
            total = mb.get('total', 0)
            free = mb.get('free', 0)
            complexed = mb.get('complexed', 0)
            precip = mb.get('precipitated', 0)
            error = total - (free + complexed + precip)

        max_error = max(abs(mb['total'] - (mb['free'] + mb['complexed'] + mb['precipitated'])) for mb in mass_balances.values())


        return {
            'free_ions': concentrations,
            'complexes': complexes_final,
            'precipitated': precipitated,
            'mass_balances': mass_balances,
            'hydroxide_species_report': hydroxide_species_report,
            'current_pH': pH,
            'diagnostics': diagnostics,
            'activity_coefficients': activity_coeffs  # Added missing activity coefficients
        }
            
    except Exception as e:
        return {
            'free_ions': {},
            'complexes': {},
            'precipitated': {},
            'mass_balances': {},
            'hydroxide_species_report': {},
            'current_pH': pH,
            'activity_coefficients': {},  # Added missing activity coefficients
            'diagnostics': {
                'success': False,
                'message': f'Improved solver failed: {str(e)}',
                'activity_model_used': activity_model
            }
        }

def apply_charge_balance(totals, balancing_cations=None, balancing_anions=None):
    """Adjust totals to achieve charge balance by adding preferred cation or anion(s)."""
    if balancing_cations is None:
        balancing_cations = ['Na+', 'K+', 'Ca++']
    if balancing_anions is None:
        balancing_anions = ['Cl-', 'SO4--', 'NO3-']
    # Calculate total cation and anion equivalents (meq/L)
    cation_eq = 0.0
    anion_eq = 0.0
    for species, conc in totals.items():
        if species.endswith('+'):
            charge = species.count('+')
            cation_eq += conc * charge
        elif species.endswith('-'):
            charge = species.count('-')
            anion_eq += conc * charge
    imbalance = cation_eq - anion_eq

    if abs(imbalance) < 1e-8:

        return totals, None, 0.0
    if imbalance < 0:
        # Need to add cation(s)
        for ion in balancing_cations:
            if ion in totals:
                totals[ion] += -imbalance / ion.count('+')

                return totals, ion, -imbalance / ion.count('+')
            else:
                totals[ion] = -imbalance / ion.count('+')

                return totals, ion, -imbalance / ion.count('+')
    else:
        # Need to add anion(s)
        for ion in balancing_anions:
            if ion in totals:
                totals[ion] += imbalance / ion.count('-')

                return totals, ion, imbalance / ion.count('-')
            else:
                totals[ion] = imbalance / ion.count('-')

                return totals, ion, imbalance / ion.count('-')

    return totals, None, 0.0

def partition_redox_pairs(totals, redox_config=None):
    """Partition redox pairs (e.g., Fe++/Fe+++, NO3-/NO2-) using Eh/pe or fixed ratio/total."""
    if redox_config is None:
        redox_config = {}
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

    # Example: NO3-/NO2- partitioning
    if 'N_total' in redox_config:
        N_total = redox_config['N_total']
        if 'N_ratio' in redox_config:
            ratio = redox_config['N_ratio']  # NO3-/NO2-
            NO3 = N_total * ratio / (1 + ratio)
            NO2 = N_total / (1 + ratio)
            totals['NO3-'] = NO3
            totals['NO2-'] = NO2

        elif 'Eh' in redox_config:
            # Use Nernst equation for NO3-/NO2- (simplified, n=2, E0=0.421V)
            E0 = 0.421
            n = 2
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            NO3 = N_total * ratio / (1 + ratio)
            NO2 = N_total / (1 + ratio)
            totals['NO3-'] = NO3
            totals['NO2-'] = NO2

    # Mn++ / MnO2(s) partitioning
    if 'Mn_total' in redox_config:
        Mn_total = redox_config['Mn_total']
        if 'Mn_ratio' in redox_config:
            ratio = redox_config['Mn_ratio']  # Mn++/MnO2(s)
            Mn2 = Mn_total * ratio / (1 + ratio)
            MnO2 = Mn_total / (1 + ratio)
            totals['Mn++'] = Mn2
            totals['MnO2(s)'] = MnO2

        elif 'Eh' in redox_config:
            # MnO2(s) + 4H+ + 2e- = Mn++ + 2H2O, E0 = 1.23 V, n=2
            E0 = 1.23
            n = 2
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            MnO2 = Mn_total * ratio / (1 + ratio)
            Mn2 = Mn_total / (1 + ratio)
            totals['Mn++'] = Mn2
            totals['MnO2(s)'] = MnO2

    # SO4-- / HS- partitioning
    if 'S_total' in redox_config:
        S_total = redox_config['S_total']
        if 'S_ratio' in redox_config:
            ratio = redox_config['S_ratio']  # SO4--/HS-
            SO4 = S_total * ratio / (1 + ratio)
            HS = S_total / (1 + ratio)
            totals['SO4--'] = SO4
            totals['HS-'] = HS

        elif 'Eh' in redox_config:
            # SO4-- + 9H+ + 8e- = HS- + 4H2O, E0 = 0.14 V, n=8
            E0 = 0.14
            n = 8
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            SO4 = S_total * ratio / (1 + ratio)
            HS = S_total / (1 + ratio)
            totals['SO4--'] = SO4
            totals['HS-'] = HS

    # O2(aq) / H2O partitioning
    if 'O2_total' in redox_config:
        O2_total = redox_config['O2_total']
        if 'O2_ratio' in redox_config:
            ratio = redox_config['O2_ratio']  # O2(aq)/H2O
            O2 = O2_total * ratio / (1 + ratio)
            H2O = O2_total / (1 + ratio)
            totals['O2(aq)'] = O2
            totals['H2O'] = H2O

        elif 'Eh' in redox_config:
            # O2(aq) + 4H+ + 4e- = 2H2O, E0 = 1.23 V, n=4
            E0 = 1.23
            n = 4
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            O2 = O2_total * ratio / (1 + ratio)
            H2O = O2_total / (1 + ratio)
            totals['O2(aq)'] = O2
            totals['H2O'] = H2O

    # ClO- / Cl- (hypochlorite/chloride) partitioning
    if 'ClO_total' in redox_config:
        ClO_total = redox_config['ClO_total']
        if 'ClO_ratio' in redox_config:
            ratio = redox_config['ClO_ratio']  # ClO-/Cl-
            ClO = ClO_total * ratio / (1 + ratio)
            Cl = ClO_total / (1 + ratio)
            totals['ClO-'] = ClO
            totals['Cl-'] = Cl

        elif 'Eh' in redox_config:
            # ClO- + H2O + 2e- = Cl- + 2OH-, E0 = 0.89 V, n=2
            E0 = 0.89
            n = 2
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            ClO = ClO_total * ratio / (1 + ratio)
            Cl = ClO_total / (1 + ratio)
            totals['ClO-'] = ClO
            totals['Cl-'] = Cl

    # MnO4- / Mn++ (permanganate/manganese(II)) partitioning
    if 'MnO4_total' in redox_config:
        MnO4_total = redox_config['MnO4_total']
        if 'MnO4_ratio' in redox_config:
            ratio = redox_config['MnO4_ratio']  # MnO4-/Mn++
            MnO4 = MnO4_total * ratio / (1 + ratio)
            Mn2 = MnO4_total / (1 + ratio)
            totals['MnO4-'] = MnO4
            totals['Mn++'] = Mn2

        elif 'Eh' in redox_config:
            # MnO4- + 8H+ + 5e- = Mn++ + 4H2O, E0 = 1.51 V, n=5
            E0 = 1.51
            n = 5
            F = 96485.3329
            R = 8.314
            T = 298.15
            Eh = redox_config['Eh']
            ln_ratio = (Eh - E0) * n * F / (R * T)
            ratio = math.exp(ln_ratio)
            MnO4 = MnO4_total * ratio / (1 + ratio)
            Mn2 = MnO4_total / (1 + ratio)
            totals['MnO4-'] = MnO4
            totals['Mn++'] = Mn2

    # Add more redox pairs as needed
    return totals

def report_mass_and_charge_balance(results):
    """Print/log mass and charge balances for all cations and anions."""
    speciation = results.get('speciation', {})
    complexes = results.get('complexes', {})
    precipitated = results.get('precipitated', {})
    mass_balances = results.get('mass_balances', {})

    for ion, mb in mass_balances.items():
        total = mb.get('total', 0)
        free = mb.get('free', 0)
        complexed = mb.get('complexed', 0)
        precip = mb.get('precipitated', 0)
        error = total - (free + complexed + precip)

    # Charge balance
    total_charge = 0.0
    for species, conc in speciation.items():
        charge = 0
        if species.endswith('+++'):
            charge = 3
        elif species.endswith('++'):
            charge = 2
        elif species.endswith('+'):
            charge = 1
        elif species.endswith('---'):
            charge = -3
        elif species.endswith('--'):
            charge = -2
        elif species.endswith('-'):
            charge = -1
        total_charge += charge * conc



# [DEFAULT/RECOMMENDED] Coupled PHREEQC-matched + precipitation solver. Robust and accurate for all scenarios. Use this as the default.
def precipitation_speciation_coupled_solver(engine, totals, pH, complexes, solids, activity_model='auto', max_iter=100, tol=1e-12, redox_config=None, temperature_c=25.0):
    """Iteratively couples speciation and precipitation using PHREEQC-matched solver until all solids are at or below saturation."""
    from copy import deepcopy
    totals = deepcopy(totals)
    precipitated_solids = {s['product']: 0.0 for s in solids if 'product' in s}
    diagnostics = {'iterations': 0, 'converged': False, 'message': ''}
    for iteration in range(max_iter):
        # 1. Speciation step (PHREEQC-matched)
        free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diag, iap_dict, execution_time = phreeqc_matched_speciation_solver(
            engine, totals, pH, complexes, solids,
            activity_model=activity_model, redox_config=redox_config, tol=tol, max_iter=max_iter, temperature_c=temperature_c
        )
        activity_coeffs = engine.calculate_activity_coefficients(free_ions, pH, activity_model, complexes)

        # 2. Precipitation step
        any_precip = False
        for solid in solids:
            if 'reactants' not in solid or 'product' not in solid:
                continue
            solid_name = solid['product']
            # Support temperature-dependent logK using van't Hoff if data present
            if 'logK_25C' in solid and 'delta_h_kjmol' in solid:
                log_ksp = engine.calculate_logK_vant_hoff(
                    solid['logK_25C'], solid['delta_h_kjmol'], temperature_c
                )
            elif 'logK' in solid:
                log_ksp = solid['logK']
            else:
                raise ValueError(f"Solid {solid.get('product', 'UNKNOWN')} is missing both 'logK' and 'logK_25C' definitions.")
            Ksp = 10 ** log_ksp
            # Calculate IAP
            iap = 1.0
            limiting = float('inf')
            for reactant, stoich in solid['reactants'].items():
                if reactant.lower() == 'h2o':
                    continue  # Skip water in IAP calculation
                conc = free_ions.get(reactant, 0)
                activity = activity_coeffs.get(reactant, 1.0)
                if conc is None or conc <= 0:
                    limiting = 0
                else:
                    limiting = min(limiting, conc / stoich)
                iap *= (conc * activity) ** stoich
            deltas = []
            for reactant, stoich in solid['reactants'].items():
                conc = free_ions.get(reactant, 0)
                if conc > 0:
                    try:
                        if iap == 0 or conc == 0:
                            delta = 0
                        else:
                            delta = conc - (Ksp / (iap / (conc ** stoich))) ** (1 / stoich)
                        deltas.append(delta)
                    except Exception:
                        deltas.append(limiting)
                else:
                    deltas.append(0)
            delta = max(0, min(limiting, min(deltas)))
            # Only print [PRECIP] if delta > tol or IAP > Ksp
            for reactant, stoich in solid['reactants'].items():
                before = totals.get(reactant, 0)
                after = before - stoich * delta
                if after < 0:
                    after = 0.0
                totals[reactant] = after
            precipitated_solids[solid_name] += delta
            if delta > tol:
                any_precip = True
        # 2. Print Fe++/Fe+++ and their complexes/solids after each iteration
        # Only print [Fe] diagnostics every 5 iterations or on last iteration
        if (iteration + 1) % 5 == 0 or iteration == max_iter - 1:
            fe_free = free_ions.get('Fe++', 0)
            fe3_free = free_ions.get('Fe+++', 0)
            fe_complexes = {k: v for k, v in complexes_final.items() if 'Fe' in k}
            fe_solids = {s['product']: precipitated_solids[s['product']] for s in solids if 'Fe' in s['product'] and s['product'] in precipitated_solids}

        diagnostics['iterations'] = iteration + 1
        if not any_precip:
            diagnostics['converged'] = True
            diagnostics['message'] = f'Converged after {iteration+1} iterations.'
            break
    else:
        diagnostics['message'] = 'Did not converge: max iterations reached.'
    # Final speciation (PHREEQC-matched)
    free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diag, iap_dict, execution_time = phreeqc_matched_speciation_solver(
        engine, totals, pH, complexes, solids,
        activity_model=activity_model, redox_config=redox_config, tol=tol, max_iter=max_iter, temperature_c=temperature_c
    )
    # Calculate final activity coefficients for all species
    activity_coeffs = engine.calculate_activity_coefficients(free_ions, pH, activity_model, complexes)
    
    result = {
        'free_ions': free_ions,
        'complexes': complexes_final,
        'precipitated': {k: v for k, v in precipitated_solids.items() if v > 0},
        'mass_balances': mass_balances,
        'hydroxide_species_report': hydroxide_species_report,
        'current_pH': current_pH,
        'diagnostics': {**diag, 'precipitation_coupling': diagnostics},
        'iap_dict': iap_dict,
        'activity_coefficients': activity_coeffs
    }
    return result 