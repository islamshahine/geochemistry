#!/usr/bin/env python3
"""
Clean Reference Engine - Fixed Indentation Version
Based on the original engine.py from github_benchmark/phreeqpy_engine/
"""

from collections import defaultdict
import math
import random
from typing import Dict, List, Tuple
from dataclasses import dataclass
import os, json
import numpy as np
import time
from scipy.optimize import root

try:
    from numba import njit
    NUMBA_AVAILABLE = True
except ImportError:
    NUMBA_AVAILABLE = False

# Debug flags
DEBUG = False
FRONTENDDEBUG = False
BACKENDDEBUG = False

if DEBUG:
    print("RUNNING ENGINE FROM:", __file__)

if NUMBA_AVAILABLE:
    @njit(cache=True)
    def calc_residuals_and_jacobian_numba(species_list, primary_totals, primary_frees, complexes_stoich, complex_concs, eps):
        n = len(species_list)
        m = len(complexes_stoich)
        residuals = np.zeros(n)
        for i in range(n):
            total_complexed = 0.0
            for cidx in range(m):
                stoich = complexes_stoich[cidx]
                if stoich[i] != 0:
                    total_complexed += stoich[i] * complex_concs[cidx]
            residuals[i] = primary_frees[i] + total_complexed - primary_totals[i]
        jacobian = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                orig2 = primary_frees[j]
                primary_frees[j] = orig2 + eps
                # Recompute complex_concs for perturbed free
                # (Assume complex_concs is updated externally for Numba simplicity)
                total_complexed2 = 0.0
                for cidx in range(m):
                    stoich = complexes_stoich[cidx]
                    if stoich[i] != 0:
                        total_complexed2 += stoich[i] * complex_concs[cidx]
                residual2 = primary_frees[i] + total_complexed2 - primary_totals[i]
                deriv = (residual2 - residuals[i]) / eps
                jacobian[i, j] = deriv
                primary_frees[j] = orig2  # restore
        return residuals, jacobian


@dataclass
class SpeciesInfo:
    name: str
    charge: int
    molar_mass: float  # g/mol

@dataclass
class ThermodynamicData:
    pKa: float = 0.0

class AdvancedChemistryEngine:
    def __init__(self):
        self.name = "Unified Chemistry Engine"
        self.species_db = self._get_species_database()
        self.thermo_db = self._get_thermo_database()
        # Load minerals from solids.json
        solids_path = os.path.join(os.path.dirname(__file__), '..', 'phreeqpy-engine', 'solids.json')
        with open(solids_path, 'r') as f:
            self.mineral_data = {entry['product']: entry for entry in json.load(f)}
        if DEBUG: 
            print("[DEBUG] Loaded minerals:", self.mineral_data)

    def _get_species_database(self) -> Dict[str, SpeciesInfo]:
        """Load species database from JSON file with fallback to hardcoded values."""
        import json
        import os
        
        # Try to load from species_db.json
        json_paths = [
            os.path.join(os.path.dirname(__file__), 'jsons', 'species_db.json'),
            os.path.join(os.path.dirname(__file__), 'species_db.json'),
            os.path.join(os.path.dirname(__file__), '..', '..', 'phreeqpy_engine', 'jsons', 'species_db.json')
        ]
        
        species_db = {}
        
        for json_path in json_paths:
            try:
                if os.path.exists(json_path):
                    with open(json_path, 'r') as f:
                        data = json.load(f)
                    
                    # Convert JSON data to SpeciesInfo objects
                    for species_name, species_data in data.items():
                        if species_name == '_meta':  # Skip metadata
                            continue
                        
                        # Extract required fields with validation
                        charge = species_data.get('charge', 0)
                        molar_mass = species_data.get('molar_mass', 0.0)
                        
                        # Validate data
                        if not isinstance(charge, (int, float)) or not isinstance(molar_mass, (int, float)):
                            print(f"Warning: Invalid data for species {species_name} in {json_path}")
                            continue
                        
                        species_db[species_name] = SpeciesInfo(
                            name=species_name,
                            charge=int(charge),
                            molar_mass=float(molar_mass)
                        )
                    
                    print(f"Loaded {len(species_db)} species from {json_path}")
                    break  # Use first successful load
                    
            except (json.JSONDecodeError, IOError, KeyError) as e:
                print(f"Warning: Could not load species database from {json_path}: {e}")
                continue
        
        # Fallback to hardcoded values if JSON loading failed
        if not species_db:
            print("Warning: Using hardcoded species database as fallback")
            species_db = {
                # Cations
                'H+': SpeciesInfo('H+', 1, 1.008),
                'Na+': SpeciesInfo('Na+', 1, 22.990),
                'K+': SpeciesInfo('K+', 1, 39.098),
                'NH4+': SpeciesInfo('NH4+', 1, 18.04),
                'Ca++': SpeciesInfo('Ca++', 2, 40.078),
                'Mg++': SpeciesInfo('Mg++', 2, 24.305),
                'Fe++': SpeciesInfo('Fe++', 2, 55.845),
                'Fe+++': SpeciesInfo('Fe+++', 3, 55.845),
                'Al+++': SpeciesInfo('Al+++', 3, 26.982),
                'Ba++': SpeciesInfo('Ba++', 2, 137.327),
                'Sr++': SpeciesInfo('Sr++', 2, 87.62),
                # Anions
                'OH-': SpeciesInfo('OH-', -1, 17.007),
                'Cl-': SpeciesInfo('Cl-', -1, 35.453),
                'HCO3-': SpeciesInfo('HCO3-', -1, 61.017),
                'CO3--': SpeciesInfo('CO3--', -2, 60.009),
                'SO4--': SpeciesInfo('SO4--', -2, 96.06),
                'HSO4-': SpeciesInfo('HSO4-', -1, 97.07),
                'H2PO4-': SpeciesInfo('H2PO4-', -1, 96.987),
                'HPO4--': SpeciesInfo('HPO4--', -2, 95.977),
                'PO4---': SpeciesInfo('PO4---', -3, 94.971),
                'NO3-': SpeciesInfo('NO3-', -1, 62.004),
                'SiO3--': SpeciesInfo('SiO3--', -2, 60.0843),
                'B(OH)4-': SpeciesInfo('B(OH)4-', -1, 78.82),
                'SO3--': SpeciesInfo('SO3--', -2, 80.0632),
                'F-': SpeciesInfo('F-', -1, 18.998),
                'HS-': SpeciesInfo('HS-', -1, 33.07),
                'SiO2': SpeciesInfo('SiO2', 0, 60.0843),
                # Neutral
                'CO2(aq)': SpeciesInfo('CO2(aq)', 0, 44.01),
                'O2': SpeciesInfo('O2', 0, 32.00),
                'N2': SpeciesInfo('N2', 0, 28.013),
                'H2S': SpeciesInfo('H2S', 0, 34.08),
                'HCN': SpeciesInfo('HCN', 0, 27.03),
                'SO2': SpeciesInfo('SO2', 0, 64.07),
                'CO2': SpeciesInfo('CO2', 0, 44.01),
                'H2CO3': SpeciesInfo('H2CO3', 0, 62.025),
                'H2O': SpeciesInfo('H2O', 0, 18.015),
                'NH3': SpeciesInfo('NH3', 0, 17.031),
                'H4SiO4': SpeciesInfo('H4SiO4', 0, 96.11),
                'H3SiO4-': SpeciesInfo('H3SiO4-', -1, 95.10),
                'B(OH)3': SpeciesInfo('B(OH)3', 0, 61.83),
                'H3BO3': SpeciesInfo('H3BO3', 0, 61.83),
                'CN-': SpeciesInfo('CN-', -1, 26.02),
            }
        
        return species_db

    def _get_thermo_database(self) -> Dict[str, List[float]]:
        return {
            "carbonate": [6.35, 10.33],      # H2CO3 -> HCO3- -> CO3--
            "sulfate": [1.99],              # HSO4- -> SO4--
            "ammonia": [9.25],              # NH4+ -> NH3
            "silica": [9.5, 12.7],          # H4SiO4 -> H3SiO4- -> SiO3--
            "boron": [9.24],                # B(OH)3 -> B(OH)4-
            "phosphate": [2.15, 7.20, 12.35], # H3PO4 -> H2PO4- -> HPO4-- -> PO4---
            "cyanide": [9.21],              # HCN -> CN-
            "fluoride": [3.18],             # HF -> F-
            "sulfurous": [1.77, 7.2],       # H2SO3 -> HSO3- -> SO3--
            "sulfide": [7.0, 12.9],         # H2S -> HS- -> S--
            "borate": [9.24],               # B(OH)3 -> B(OH)4- (alias for boron)
        }

    def get_species_info(self, species_name: str) -> SpeciesInfo:
        return self.species_db.get(species_name)

    def convert_concentration(self, value: float, from_unit: str, to_unit: str, species_name: str) -> float:
        species = self.get_species_info(species_name)
        if not species or species.molar_mass == 0:
            return 0.0
        charge = abs(species.charge) if species.charge != 0 else 1
        mmol_l = 0
        if from_unit == 'mmol/L':
            mmol_l = value
        elif from_unit == 'mg/L':
            mmol_l = value / species.molar_mass
        elif from_unit == 'meq/L':
            mmol_l = value / charge
        if to_unit == 'mmol/L':
            return mmol_l
        elif to_unit == 'mg/L':
            return mmol_l * species.molar_mass
        elif to_unit == 'meq/L':
            return mmol_l * charge
        return 0.0

    # --- DETAILED SPECIATION LOGIC ---
    def _speciate_polyprotic(self, total_concentration: float, pH: float, pKa_values: List[float]) -> List[float]:
        H = 10**-pH
        Ks = [10**-pKa for pKa in pKa_values]
        n = len(Ks)
        # Denominator
        denom = sum(
            math.prod(Ks[:i]) * H**(n - i)
            for i in range(n + 1)
        )
        # Numerators
        return [
            (math.prod(Ks[:i]) * H**(n - i) * total_concentration) / denom
            for i in range(n + 1)
        ]

    def _speciate_monoprotic(self, total, pH, pKa):
        H = 10 ** (-pH)
        K = 10 ** (-pKa)
        alpha0 = H / (H + K)
        alpha1 = K / (H + K)
        return [alpha0 * total, alpha1 * total]

    def calculate_speciation(self, species_data, pH=7.0, activity_model='davies', return_activity_coeffs=False):
        results = {}
        activity_coeffs = {}
        # Calculate ionic strength for activity coefficients
        I = self.calculate_ionic_strength(species_data, unit='mmol/L')
        # Map input names to acid systems
        input_to_system = {
            'Total [HCO3]': 'carbonate',
            'Total [PO4]': 'phosphate',
            'Total [SO4]': 'sulfate',
            'Total [Sulfite]': 'sulfurous',
            'Total [Sulfide]': 'sulfide',
            'Total [B]': 'borate',
            'Total Si (as SiO2)': 'silica',
            'Total [CN]': 'cyanide',
            'Total [F]': 'fluoride',
            'Total [NH4+]': 'ammonia',
            'Total [Ammonia]': 'ammonia',
            'Total [Boric Acid]': 'borate',
            'Total [Sulfurous Acid]': 'sulfurous',
            'NH4+': 'ammonia',
        }
        # Initialize totals for each system
        system_totals = {system: 0 for system in self.thermo_db}
        for species_name, conc in species_data:
            # Use mapping if present
            system_name = input_to_system.get(species_name, None)
            if system_name and system_name in self.thermo_db:
                system_totals[system_name] += conc
            else:
                # Only check for species in dicts with 'species' key
                for sys, data in self.thermo_db.items():
                    if isinstance(data, dict) and 'species' in data:
                        if species_name in data['species']:
                            system_totals[sys] += conc
        # Calculate speciation for each system with a nonzero total
        for system_name, total_conc in system_totals.items():
            if total_conc > 0:
                pKas = self.thermo_db[system_name]['pKas'] if isinstance(self.thermo_db[system_name], dict) and 'pKas' in self.thermo_db[system_name] else self.thermo_db[system_name]
                species_names = self.thermo_db[system_name]['species'] if isinstance(self.thermo_db[system_name], dict) and 'species' in self.thermo_db[system_name] else []
                if not species_names:
                    # Fallback for older format
                    if system_name == 'carbonate':
                        species_names = ['H2CO3', 'HCO3-', 'CO3--']
                    elif system_name == 'phosphate':
                        species_names = ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---']
                    elif system_name == 'sulfate':
                        species_names = ['HSO4-', 'SO4--']
                    elif system_name == 'ammonia':
                        species_names = ['NH4+', 'NH3']
                    elif system_name == 'borate':
                        species_names = ['B(OH)3', 'B(OH)4-']
                    elif system_name == 'silica':
                        species_names = ['H4SiO4', 'H3SiO4-', 'SiO3--']
                    elif system_name == 'cyanide':
                        species_names = ['HCN', 'CN-']
                    elif system_name == 'sulfurous':
                        species_names = ['H2SO3', 'HSO3-', 'SO3--']
                    elif system_name == 'sulfide':
                        species_names = ['H2S', 'HS-', 'S--']
                    elif system_name == 'fluoride':
                        species_names = ['HF', 'F-']
                # Calculate activity coefficients for each species
                gammas = []
                for sp in species_names:
                    info = self.get_species_info(sp)
                    z = info.charge if info else 0
                    gamma = self.get_activity_coefficient(z, I, model=activity_model)
                    gammas.append(gamma)
                    activity_coeffs[sp] = gamma
                # Use activities in speciation (approximate: multiply total by gamma for each species)
                if len(pKas) == 1:
                    concs = self._speciate_monoprotic(total_conc, pH, pKas[0])
                elif len(pKas) > 1:
                    concs = self._speciate_polyprotic(total_conc, pH, pKas)
                # Apply activity coefficients to each species
                for name, concentration, gamma in zip(species_names, concs, gammas):
                    results[name] = concentration  # Store raw concentration
                    activity_coeffs[name] = gamma  # Store gamma separately
                # Add debug print for carbonate system
                if system_name == 'carbonate':
                    if DEBUG:
                        print(f"[DEBUG] Carbonate speciation: H2CO3={results.get('H2CO3')}, HCO3-={results.get('HCO3-')}, CO3--={results.get('CO3--')}, total_input={total_conc}, pH={pH}")

        # After acid/base speciation, add all free cations/anions from input if not already present
        for species_name, conc in species_data:
            if species_name not in results:
                results[species_name] = conc
        if return_activity_coeffs:
            return results, activity_coeffs, I
        return results

print("[ENGINE DEBUG] RUNNING CORRECT engine.py from github_benchmark/phreeqpy_engine/engine.py") 