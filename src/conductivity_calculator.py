#!/usr/bin/env python3
"""
Enhanced Conductivity Calculator
===============================

Calculates solution conductivity using PHREEQC/MINTEQ compatible models.
Uses database manager for all conductivity data.
"""

import math
import numpy as np
from typing import Dict, Optional, Any
from database_manager import db_manager


class EnhancedConductivityCalculator:
    """Enhanced conductivity calculator with database-driven species data."""
    
    def __init__(self):
        """Initialize the enhanced conductivity calculator."""
        # Use database manager for all conductivity data
        self.db_manager = db_manager
        
        # Temperature-dependent properties
        self.dielectric_constants = {
            0: 87.9, 5: 85.8, 10: 83.8, 15: 81.7, 20: 79.8, 25: 78.4,
            30: 76.8, 35: 75.1, 40: 73.2, 45: 71.3, 50: 69.5,
            60: 66.0, 70: 62.4, 80: 58.9, 90: 55.5, 100: 52.2
        }
        
        self.water_viscosities = {
            0: 1.792, 5: 1.519, 10: 1.307, 15: 1.140, 20: 1.002, 25: 0.890,
            30: 0.798, 35: 0.720, 40: 0.653, 45: 0.596, 50: 0.547,
            60: 0.467, 70: 0.406, 80: 0.355, 90: 0.315, 100: 0.282
        }
        
        self.water_densities = {
            0: 0.9998, 5: 0.9999, 10: 0.9997, 15: 0.9991, 20: 0.9982, 25: 0.9970,
            30: 0.9956, 35: 0.9940, 40: 0.9922, 45: 0.9902, 50: 0.9880,
            60: 0.9832, 70: 0.9778, 80: 0.9718, 90: 0.9653, 100: 0.9584
        }
    
    def get_limiting_conductivity(self, species: str) -> float:
        """Get limiting molar conductivity from database."""
        return self.db_manager.get_limiting_conductivity(species)
    
    def get_molecular_weight(self, species: str) -> float:
        """Get molecular weight from database."""
        return self.db_manager.get_molecular_weight(species)
    
    def get_onsager_coefficient(self, species: str) -> float:
        """Get Onsager coefficient from database."""
        return self.db_manager.get_onsager_coefficient(species)
    
    def calculate_tds_from_species(self, speciation: Dict[str, float]) -> float:
        """Calculate TDS from species concentrations using database molecular weights."""
        return self.db_manager.calculate_tds_from_species(speciation)
    
    def _get_dielectric_constant(self, temperature: float) -> float:
        """Get dielectric constant at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.dielectric_constants.get(temp_rounded, 78.4)
    
    def _get_water_viscosity(self, temperature: float) -> float:
        """Get water viscosity at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.water_viscosities.get(temp_rounded, 0.890)
    
    def _estimate_water_density(self, temperature: float) -> float:
        """Get water density at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.water_densities.get(temp_rounded, 0.9970)
    
    def _onsager_temperature_correction(self, limiting_conductivity: float, 
                                       temperature: float, species: str) -> float:
        """Apply Onsager temperature correction with PHREEQC/MINTEQ enhancements."""
        # Get viscosities
        eta_25 = self.water_viscosities[25]
        eta_T = self._get_water_viscosity(temperature)
        
        # Temperature ratio (Kelvin)
        temp_ratio = (temperature + 273.15) / 298.15
        
        # Much more conservative temperature factors based on experimental data
        # The viscosity effect is already strong, so we use minimal additional factors
        if species in ['H+', 'OH-']:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        elif species in ['SO4--', 'CO3--', 'PO4---']:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        else:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        
        corrected_conductivity = limiting_conductivity * (eta_25 / eta_T) * temp_ratio * temp_factor
        return corrected_conductivity
    
    def _debye_huckel_onsager_correction(self, species: str, ionic_strength: float,
                                         temperature: float, dielectric_constant: float,
                                         water_viscosity: float) -> float:
        """Apply Debye-Hückel-Onsager ionic strength correction."""
        if ionic_strength <= 0:
            return 1.0
        
        onsager_coeff = self.get_onsager_coefficient(species)
        sqrt_I = math.sqrt(ionic_strength)
        
        # Enhanced correction for polyvalent ions
        if species in ['SO4--', 'CO3--', 'PO4---', 'HPO4--']:
            correction_factor = 1.0 - onsager_coeff * sqrt_I * (1.0 + 0.3 * sqrt_I)
        else:
            correction_factor = 1.0 - onsager_coeff * sqrt_I
        
        return max(correction_factor, 0.1)
    
    def _ph_dependent_correction(self, species: str, pH: float, concentration: float) -> float:
        """Apply pH-dependent correction for weak acids/bases."""
        if concentration <= 0:
            return 1.0
        
        # pH-dependent corrections for weak acids/bases
        if species in ['HCO3-', 'H2CO3', 'CO3--']:
            if pH < 6.0:
                return 0.8  # More undissociated at low pH
            elif pH > 8.0:
                return 1.2  # More dissociated at high pH
            else:
                return 1.0
        elif species in ['H2PO4-', 'HPO4--', 'PO4---']:
            if pH < 7.0:
                return 0.7  # More undissociated at low pH
            elif pH > 9.0:
                return 1.3  # More dissociated at high pH
            else:
                return 1.0
        else:
            return 1.0
    
    def calculate_conductivity(self, speciation_results: Dict[str, float],
                              temperature: float = 25.0,
                              model: str = 'phreeqc',
                              include_activity_correction: bool = True,
                              activity_coefficients: Optional[Dict[str, float]] = None,
                              pH: float = 7.0) -> Dict[str, Any]:
        """Calculate conductivity using the specified model."""
        
        if model in ['phreeqc', 'minteq']:
            return self._phreeqc_minteq_model(speciation_results, temperature,
                                             include_activity_correction, activity_coefficients, pH)
        elif model == 'kohlrausch':
            return self._kohlrausch_model(speciation_results, temperature)
        elif model == 'limiting':
            return self._limiting_law_model(speciation_results, temperature)
        elif model == 'extended':
            return self._extended_model(speciation_results, temperature)
        else:
            raise ValueError(f"Unknown model: {model}")
    
    def _phreeqc_minteq_model(self, speciation_results: Dict[str, float],
                              temperature: float,
                              include_activity_correction: bool,
                              activity_coefficients: Optional[Dict[str, float]],
                              pH: float) -> Dict[str, Any]:
        """PHREEQC/MINTEQ compatible conductivity model."""
        
        total_conductivity = 0.0
        species_contributions = {}
        ionic_strength = 0.0
        
        # Calculate ionic strength
        for species, concentration in speciation_results.items():
            if concentration > 0:
                charge = self._get_species_charge(species)
                ionic_strength += 0.5 * concentration * charge * charge
        
        # Get temperature-dependent properties
        dielectric_constant = self._get_dielectric_constant(temperature)
        water_viscosity = self._get_water_viscosity(temperature)
        
        # Calculate conductivity for each species
        for species, concentration in speciation_results.items():
            if concentration > 0:
                # Get limiting conductivity from database
                limiting_conductivity = self.get_limiting_conductivity(species)
                
                if limiting_conductivity > 0:
                    # Apply temperature correction
                    temp_corrected_conductivity = self._onsager_temperature_correction(
                        limiting_conductivity, temperature, species
                    )
                    
                    # Apply ionic strength correction
                    ionic_correction = self._debye_huckel_onsager_correction(
                        species, ionic_strength, temperature, dielectric_constant, water_viscosity
                    )
                    
                    # Apply pH-dependent correction
                    ph_correction = self._ph_dependent_correction(species, pH, concentration)
                    
                    # Apply activity coefficient correction if requested
                    activity_correction = 1.0
                    if include_activity_correction and activity_coefficients:
                        activity_correction = activity_coefficients.get(species, 1.0)
                    
                    # Calculate species contribution
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    species_contribution = (concentration * temp_corrected_conductivity * 
                                          ionic_correction * ph_correction * activity_correction * 1000)
                    
                    species_contributions[species] = species_contribution
                    total_conductivity += species_contribution
        
        # Calculate TDS from species concentrations
        tds = self.calculate_tds_from_species(speciation_results)
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'ionic_strength': ionic_strength,
            'temperature': temperature,
            'tds': tds,
            'model': 'phreeqc'
        }
    
    def _kohlrausch_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Kohlrausch's law model."""
        total_conductivity = 0.0
        species_contributions = {}
        
        for species, concentration in speciation_results.items():
            if concentration > 0:
                limiting_conductivity = self.get_limiting_conductivity(species)
                if limiting_conductivity > 0:
                    # Simple Kohlrausch model: κ = Σ(ci × λi)
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    contribution = concentration * limiting_conductivity * 1000
                    species_contributions[species] = contribution
                    total_conductivity += contribution
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'model': 'kohlrausch'
        }
    
    def _limiting_law_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Limiting law model."""
        return self._kohlrausch_model(speciation_results, temperature)
    
    def _extended_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Extended model with temperature corrections."""
        total_conductivity = 0.0
        species_contributions = {}
        
        for species, concentration in speciation_results.items():
            if concentration > 0:
                limiting_conductivity = self.get_limiting_conductivity(species)
                if limiting_conductivity > 0:
                    # Apply temperature correction
                    temp_corrected_conductivity = self._onsager_temperature_correction(
                        limiting_conductivity, temperature, species
                    )
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    contribution = concentration * temp_corrected_conductivity * 1000
                    species_contributions[species] = contribution
                    total_conductivity += contribution
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'model': 'extended'
        }
    
    def _get_species_charge(self, species: str) -> int:
        """Get the charge of a species from its name."""
        plus_count = species.count('+')
        minus_count = species.count('-')
        
        if plus_count > 0 and minus_count == 0:
            return plus_count
        elif minus_count > 0 and plus_count == 0:
            return -minus_count
        elif plus_count > 0 and minus_count > 0:
            if species.endswith('+'):
                return plus_count
            elif species.endswith('-'):
                return -minus_count
            else:
                return plus_count - minus_count
        else:
            return 0
    
    def get_conductivity_summary(self, speciation_results: Dict[str, float],
                                temperature: float = 25.0,
                                activity_coefficients: Optional[Dict[str, float]] = None,
                                pH: float = 7.0) -> Dict[str, Any]:
        """Get conductivity summary for all models."""
        
        models = ['phreeqc', 'kohlrausch', 'limiting', 'extended']
        results = {}
        
        for model in models:
            results[model] = self.calculate_conductivity(
                speciation_results, temperature, model, True, activity_coefficients, pH
            )
        
        # Calculate TDS from species concentrations
        tds = self.calculate_tds_from_species(speciation_results)
        
        # Calculate viscosity and density for the summary
        water_viscosity = self._get_water_viscosity(temperature)
        dielectric_constant = self._get_dielectric_constant(temperature)
        
        # Estimate solution density (simplified - could be enhanced with ionic strength)
        # Pure water density at temperature
        water_density = self._estimate_water_density(temperature)
        
        return {
            **results,
            'summary': {
                'recommended_model': 'phreeqc',
                'total_conductivity': results['phreeqc']['total_conductivity'],
                'tds': tds,
                'temperature': temperature,
                'pH': pH,
                'water_viscosity_cp': water_viscosity,  # centipoise
                'dielectric_constant': dielectric_constant,
                'water_density_g_ml': water_density  # g/mL
            }
        }


# Backward compatibility
ConductivityCalculator = EnhancedConductivityCalculator 
"""
Enhanced Conductivity Calculator
===============================

Calculates solution conductivity using PHREEQC/MINTEQ compatible models.
Uses database manager for all conductivity data.
"""

import math
import numpy as np
from typing import Dict, Optional, Any
from database_manager import db_manager


class EnhancedConductivityCalculator:
    """Enhanced conductivity calculator with database-driven species data."""
    
    def __init__(self):
        """Initialize the enhanced conductivity calculator."""
        # Use database manager for all conductivity data
        self.db_manager = db_manager
        
        # Temperature-dependent properties
        self.dielectric_constants = {
            0: 87.9, 5: 85.8, 10: 83.8, 15: 81.7, 20: 79.8, 25: 78.4,
            30: 76.8, 35: 75.1, 40: 73.2, 45: 71.3, 50: 69.5,
            60: 66.0, 70: 62.4, 80: 58.9, 90: 55.5, 100: 52.2
        }
        
        self.water_viscosities = {
            0: 1.792, 5: 1.519, 10: 1.307, 15: 1.140, 20: 1.002, 25: 0.890,
            30: 0.798, 35: 0.720, 40: 0.653, 45: 0.596, 50: 0.547,
            60: 0.467, 70: 0.406, 80: 0.355, 90: 0.315, 100: 0.282
        }
        
        self.water_densities = {
            0: 0.9998, 5: 0.9999, 10: 0.9997, 15: 0.9991, 20: 0.9982, 25: 0.9970,
            30: 0.9956, 35: 0.9940, 40: 0.9922, 45: 0.9902, 50: 0.9880,
            60: 0.9832, 70: 0.9778, 80: 0.9718, 90: 0.9653, 100: 0.9584
        }
    
    def get_limiting_conductivity(self, species: str) -> float:
        """Get limiting molar conductivity from database."""
        return self.db_manager.get_limiting_conductivity(species)
    
    def get_molecular_weight(self, species: str) -> float:
        """Get molecular weight from database."""
        return self.db_manager.get_molecular_weight(species)
    
    def get_onsager_coefficient(self, species: str) -> float:
        """Get Onsager coefficient from database."""
        return self.db_manager.get_onsager_coefficient(species)
    
    def calculate_tds_from_species(self, speciation: Dict[str, float]) -> float:
        """Calculate TDS from species concentrations using database molecular weights."""
        return self.db_manager.calculate_tds_from_species(speciation)
    
    def _get_dielectric_constant(self, temperature: float) -> float:
        """Get dielectric constant at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.dielectric_constants.get(temp_rounded, 78.4)
    
    def _get_water_viscosity(self, temperature: float) -> float:
        """Get water viscosity at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.water_viscosities.get(temp_rounded, 0.890)
    
    def _estimate_water_density(self, temperature: float) -> float:
        """Get water density at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.water_densities.get(temp_rounded, 0.9970)
    
    def _onsager_temperature_correction(self, limiting_conductivity: float, 
                                       temperature: float, species: str) -> float:
        """Apply Onsager temperature correction with PHREEQC/MINTEQ enhancements."""
        # Get viscosities
        eta_25 = self.water_viscosities[25]
        eta_T = self._get_water_viscosity(temperature)
        
        # Temperature ratio (Kelvin)
        temp_ratio = (temperature + 273.15) / 298.15
        
        # Much more conservative temperature factors based on experimental data
        # The viscosity effect is already strong, so we use minimal additional factors
        if species in ['H+', 'OH-']:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        elif species in ['SO4--', 'CO3--', 'PO4---']:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        else:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        
        corrected_conductivity = limiting_conductivity * (eta_25 / eta_T) * temp_ratio * temp_factor
        return corrected_conductivity
    
    def _debye_huckel_onsager_correction(self, species: str, ionic_strength: float,
                                         temperature: float, dielectric_constant: float,
                                         water_viscosity: float) -> float:
        """Apply Debye-Hückel-Onsager ionic strength correction."""
        if ionic_strength <= 0:
            return 1.0
        
        onsager_coeff = self.get_onsager_coefficient(species)
        sqrt_I = math.sqrt(ionic_strength)
        
        # Enhanced correction for polyvalent ions
        if species in ['SO4--', 'CO3--', 'PO4---', 'HPO4--']:
            correction_factor = 1.0 - onsager_coeff * sqrt_I * (1.0 + 0.3 * sqrt_I)
        else:
            correction_factor = 1.0 - onsager_coeff * sqrt_I
        
        return max(correction_factor, 0.1)
    
    def _ph_dependent_correction(self, species: str, pH: float, concentration: float) -> float:
        """Apply pH-dependent correction for weak acids/bases."""
        if concentration <= 0:
            return 1.0
        
        # pH-dependent corrections for weak acids/bases
        if species in ['HCO3-', 'H2CO3', 'CO3--']:
            if pH < 6.0:
                return 0.8  # More undissociated at low pH
            elif pH > 8.0:
                return 1.2  # More dissociated at high pH
            else:
                return 1.0
        elif species in ['H2PO4-', 'HPO4--', 'PO4---']:
            if pH < 7.0:
                return 0.7  # More undissociated at low pH
            elif pH > 9.0:
                return 1.3  # More dissociated at high pH
            else:
                return 1.0
        else:
            return 1.0
    
    def calculate_conductivity(self, speciation_results: Dict[str, float],
                              temperature: float = 25.0,
                              model: str = 'phreeqc',
                              include_activity_correction: bool = True,
                              activity_coefficients: Optional[Dict[str, float]] = None,
                              pH: float = 7.0) -> Dict[str, Any]:
        """Calculate conductivity using the specified model."""
        
        if model in ['phreeqc', 'minteq']:
            return self._phreeqc_minteq_model(speciation_results, temperature,
                                             include_activity_correction, activity_coefficients, pH)
        elif model == 'kohlrausch':
            return self._kohlrausch_model(speciation_results, temperature)
        elif model == 'limiting':
            return self._limiting_law_model(speciation_results, temperature)
        elif model == 'extended':
            return self._extended_model(speciation_results, temperature)
        else:
            raise ValueError(f"Unknown model: {model}")
    
    def _phreeqc_minteq_model(self, speciation_results: Dict[str, float],
                              temperature: float,
                              include_activity_correction: bool,
                              activity_coefficients: Optional[Dict[str, float]],
                              pH: float) -> Dict[str, Any]:
        """PHREEQC/MINTEQ compatible conductivity model."""
        
        total_conductivity = 0.0
        species_contributions = {}
        ionic_strength = 0.0
        
        # Calculate ionic strength
        for species, concentration in speciation_results.items():
            if concentration > 0:
                charge = self._get_species_charge(species)
                ionic_strength += 0.5 * concentration * charge * charge
        
        # Get temperature-dependent properties
        dielectric_constant = self._get_dielectric_constant(temperature)
        water_viscosity = self._get_water_viscosity(temperature)
        
        # Calculate conductivity for each species
        for species, concentration in speciation_results.items():
            if concentration > 0:
                # Get limiting conductivity from database
                limiting_conductivity = self.get_limiting_conductivity(species)
                
                if limiting_conductivity > 0:
                    # Apply temperature correction
                    temp_corrected_conductivity = self._onsager_temperature_correction(
                        limiting_conductivity, temperature, species
                    )
                    
                    # Apply ionic strength correction
                    ionic_correction = self._debye_huckel_onsager_correction(
                        species, ionic_strength, temperature, dielectric_constant, water_viscosity
                    )
                    
                    # Apply pH-dependent correction
                    ph_correction = self._ph_dependent_correction(species, pH, concentration)
                    
                    # Apply activity coefficient correction if requested
                    activity_correction = 1.0
                    if include_activity_correction and activity_coefficients:
                        activity_correction = activity_coefficients.get(species, 1.0)
                    
                    # Calculate species contribution
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    species_contribution = (concentration * temp_corrected_conductivity * 
                                          ionic_correction * ph_correction * activity_correction * 1000)
                    
                    species_contributions[species] = species_contribution
                    total_conductivity += species_contribution
        
        # Calculate TDS from species concentrations
        tds = self.calculate_tds_from_species(speciation_results)
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'ionic_strength': ionic_strength,
            'temperature': temperature,
            'tds': tds,
            'model': 'phreeqc'
        }
    
    def _kohlrausch_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Kohlrausch's law model."""
        total_conductivity = 0.0
        species_contributions = {}
        
        for species, concentration in speciation_results.items():
            if concentration > 0:
                limiting_conductivity = self.get_limiting_conductivity(species)
                if limiting_conductivity > 0:
                    # Simple Kohlrausch model: κ = Σ(ci × λi)
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    contribution = concentration * limiting_conductivity * 1000
                    species_contributions[species] = contribution
                    total_conductivity += contribution
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'model': 'kohlrausch'
        }
    
    def _limiting_law_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Limiting law model."""
        return self._kohlrausch_model(speciation_results, temperature)
    
    def _extended_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Extended model with temperature corrections."""
        total_conductivity = 0.0
        species_contributions = {}
        
        for species, concentration in speciation_results.items():
            if concentration > 0:
                limiting_conductivity = self.get_limiting_conductivity(species)
                if limiting_conductivity > 0:
                    # Apply temperature correction
                    temp_corrected_conductivity = self._onsager_temperature_correction(
                        limiting_conductivity, temperature, species
                    )
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    contribution = concentration * temp_corrected_conductivity * 1000
                    species_contributions[species] = contribution
                    total_conductivity += contribution
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'model': 'extended'
        }
    
    def _get_species_charge(self, species: str) -> int:
        """Get the charge of a species from its name."""
        plus_count = species.count('+')
        minus_count = species.count('-')
        
        if plus_count > 0 and minus_count == 0:
            return plus_count
        elif minus_count > 0 and plus_count == 0:
            return -minus_count
        elif plus_count > 0 and minus_count > 0:
            if species.endswith('+'):
                return plus_count
            elif species.endswith('-'):
                return -minus_count
            else:
                return plus_count - minus_count
        else:
            return 0
    
    def get_conductivity_summary(self, speciation_results: Dict[str, float],
                                temperature: float = 25.0,
                                activity_coefficients: Optional[Dict[str, float]] = None,
                                pH: float = 7.0) -> Dict[str, Any]:
        """Get conductivity summary for all models."""
        
        models = ['phreeqc', 'kohlrausch', 'limiting', 'extended']
        results = {}
        
        for model in models:
            results[model] = self.calculate_conductivity(
                speciation_results, temperature, model, True, activity_coefficients, pH
            )
        
        # Calculate TDS from species concentrations
        tds = self.calculate_tds_from_species(speciation_results)
        
        # Calculate viscosity and density for the summary
        water_viscosity = self._get_water_viscosity(temperature)
        dielectric_constant = self._get_dielectric_constant(temperature)
        
        # Estimate solution density (simplified - could be enhanced with ionic strength)
        # Pure water density at temperature
        water_density = self._estimate_water_density(temperature)
        
        return {
            **results,
            'summary': {
                'recommended_model': 'phreeqc',
                'total_conductivity': results['phreeqc']['total_conductivity'],
                'tds': tds,
                'temperature': temperature,
                'pH': pH,
                'water_viscosity_cp': water_viscosity,  # centipoise
                'dielectric_constant': dielectric_constant,
                'water_density_g_ml': water_density  # g/mL
            }
        }


# Backward compatibility
ConductivityCalculator = EnhancedConductivityCalculator 
"""
Enhanced Conductivity Calculator
===============================

Calculates solution conductivity using PHREEQC/MINTEQ compatible models.
Uses database manager for all conductivity data.
"""

import math
import numpy as np
from typing import Dict, Optional, Any
from database_manager import db_manager


class EnhancedConductivityCalculator:
    """Enhanced conductivity calculator with database-driven species data."""
    
    def __init__(self):
        """Initialize the enhanced conductivity calculator."""
        # Use database manager for all conductivity data
        self.db_manager = db_manager
        
        # Temperature-dependent properties
        self.dielectric_constants = {
            0: 87.9, 5: 85.8, 10: 83.8, 15: 81.7, 20: 79.8, 25: 78.4,
            30: 76.8, 35: 75.1, 40: 73.2, 45: 71.3, 50: 69.5,
            60: 66.0, 70: 62.4, 80: 58.9, 90: 55.5, 100: 52.2
        }
        
        self.water_viscosities = {
            0: 1.792, 5: 1.519, 10: 1.307, 15: 1.140, 20: 1.002, 25: 0.890,
            30: 0.798, 35: 0.720, 40: 0.653, 45: 0.596, 50: 0.547,
            60: 0.467, 70: 0.406, 80: 0.355, 90: 0.315, 100: 0.282
        }
        
        self.water_densities = {
            0: 0.9998, 5: 0.9999, 10: 0.9997, 15: 0.9991, 20: 0.9982, 25: 0.9970,
            30: 0.9956, 35: 0.9940, 40: 0.9922, 45: 0.9902, 50: 0.9880,
            60: 0.9832, 70: 0.9778, 80: 0.9718, 90: 0.9653, 100: 0.9584
        }
    
    def get_limiting_conductivity(self, species: str) -> float:
        """Get limiting molar conductivity from database."""
        return self.db_manager.get_limiting_conductivity(species)
    
    def get_molecular_weight(self, species: str) -> float:
        """Get molecular weight from database."""
        return self.db_manager.get_molecular_weight(species)
    
    def get_onsager_coefficient(self, species: str) -> float:
        """Get Onsager coefficient from database."""
        return self.db_manager.get_onsager_coefficient(species)
    
    def calculate_tds_from_species(self, speciation: Dict[str, float]) -> float:
        """Calculate TDS from species concentrations using database molecular weights."""
        return self.db_manager.calculate_tds_from_species(speciation)
    
    def _get_dielectric_constant(self, temperature: float) -> float:
        """Get dielectric constant at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.dielectric_constants.get(temp_rounded, 78.4)
    
    def _get_water_viscosity(self, temperature: float) -> float:
        """Get water viscosity at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.water_viscosities.get(temp_rounded, 0.890)
    
    def _estimate_water_density(self, temperature: float) -> float:
        """Get water density at given temperature."""
        temp_rounded = round(temperature / 5) * 5
        return self.water_densities.get(temp_rounded, 0.9970)
    
    def _onsager_temperature_correction(self, limiting_conductivity: float, 
                                       temperature: float, species: str) -> float:
        """Apply Onsager temperature correction with PHREEQC/MINTEQ enhancements."""
        # Get viscosities
        eta_25 = self.water_viscosities[25]
        eta_T = self._get_water_viscosity(temperature)
        
        # Temperature ratio (Kelvin)
        temp_ratio = (temperature + 273.15) / 298.15
        
        # Much more conservative temperature factors based on experimental data
        # The viscosity effect is already strong, so we use minimal additional factors
        if species in ['H+', 'OH-']:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        elif species in ['SO4--', 'CO3--', 'PO4---']:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        else:
            temp_factor = 1.0 + 0.001 * (temperature - 25.0)
        
        corrected_conductivity = limiting_conductivity * (eta_25 / eta_T) * temp_ratio * temp_factor
        return corrected_conductivity
    
    def _debye_huckel_onsager_correction(self, species: str, ionic_strength: float,
                                         temperature: float, dielectric_constant: float,
                                         water_viscosity: float) -> float:
        """Apply Debye-Hückel-Onsager ionic strength correction."""
        if ionic_strength <= 0:
            return 1.0
        
        onsager_coeff = self.get_onsager_coefficient(species)
        sqrt_I = math.sqrt(ionic_strength)
        
        # Enhanced correction for polyvalent ions
        if species in ['SO4--', 'CO3--', 'PO4---', 'HPO4--']:
            correction_factor = 1.0 - onsager_coeff * sqrt_I * (1.0 + 0.3 * sqrt_I)
        else:
            correction_factor = 1.0 - onsager_coeff * sqrt_I
        
        return max(correction_factor, 0.1)
    
    def _ph_dependent_correction(self, species: str, pH: float, concentration: float) -> float:
        """Apply pH-dependent correction for weak acids/bases."""
        if concentration <= 0:
            return 1.0
        
        # pH-dependent corrections for weak acids/bases
        if species in ['HCO3-', 'H2CO3', 'CO3--']:
            if pH < 6.0:
                return 0.8  # More undissociated at low pH
            elif pH > 8.0:
                return 1.2  # More dissociated at high pH
            else:
                return 1.0
        elif species in ['H2PO4-', 'HPO4--', 'PO4---']:
            if pH < 7.0:
                return 0.7  # More undissociated at low pH
            elif pH > 9.0:
                return 1.3  # More dissociated at high pH
            else:
                return 1.0
        else:
            return 1.0
    
    def calculate_conductivity(self, speciation_results: Dict[str, float],
                              temperature: float = 25.0,
                              model: str = 'phreeqc',
                              include_activity_correction: bool = True,
                              activity_coefficients: Optional[Dict[str, float]] = None,
                              pH: float = 7.0) -> Dict[str, Any]:
        """Calculate conductivity using the specified model."""
        
        if model in ['phreeqc', 'minteq']:
            return self._phreeqc_minteq_model(speciation_results, temperature,
                                             include_activity_correction, activity_coefficients, pH)
        elif model == 'kohlrausch':
            return self._kohlrausch_model(speciation_results, temperature)
        elif model == 'limiting':
            return self._limiting_law_model(speciation_results, temperature)
        elif model == 'extended':
            return self._extended_model(speciation_results, temperature)
        else:
            raise ValueError(f"Unknown model: {model}")
    
    def _phreeqc_minteq_model(self, speciation_results: Dict[str, float],
                              temperature: float,
                              include_activity_correction: bool,
                              activity_coefficients: Optional[Dict[str, float]],
                              pH: float) -> Dict[str, Any]:
        """PHREEQC/MINTEQ compatible conductivity model."""
        
        total_conductivity = 0.0
        species_contributions = {}
        ionic_strength = 0.0
        
        # Calculate ionic strength
        for species, concentration in speciation_results.items():
            if concentration > 0:
                charge = self._get_species_charge(species)
                ionic_strength += 0.5 * concentration * charge * charge
        
        # Get temperature-dependent properties
        dielectric_constant = self._get_dielectric_constant(temperature)
        water_viscosity = self._get_water_viscosity(temperature)
        
        # Calculate conductivity for each species
        for species, concentration in speciation_results.items():
            if concentration > 0:
                # Get limiting conductivity from database
                limiting_conductivity = self.get_limiting_conductivity(species)
                
                if limiting_conductivity > 0:
                    # Apply temperature correction
                    temp_corrected_conductivity = self._onsager_temperature_correction(
                        limiting_conductivity, temperature, species
                    )
                    
                    # Apply ionic strength correction
                    ionic_correction = self._debye_huckel_onsager_correction(
                        species, ionic_strength, temperature, dielectric_constant, water_viscosity
                    )
                    
                    # Apply pH-dependent correction
                    ph_correction = self._ph_dependent_correction(species, pH, concentration)
                    
                    # Apply activity coefficient correction if requested
                    activity_correction = 1.0
                    if include_activity_correction and activity_coefficients:
                        activity_correction = activity_coefficients.get(species, 1.0)
                    
                    # Calculate species contribution
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    species_contribution = (concentration * temp_corrected_conductivity * 
                                          ionic_correction * ph_correction * activity_correction * 1000)
                    
                    species_contributions[species] = species_contribution
                    total_conductivity += species_contribution
        
        # Calculate TDS from species concentrations
        tds = self.calculate_tds_from_species(speciation_results)
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'ionic_strength': ionic_strength,
            'temperature': temperature,
            'tds': tds,
            'model': 'phreeqc'
        }
    
    def _kohlrausch_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Kohlrausch's law model."""
        total_conductivity = 0.0
        species_contributions = {}
        
        for species, concentration in speciation_results.items():
            if concentration > 0:
                limiting_conductivity = self.get_limiting_conductivity(species)
                if limiting_conductivity > 0:
                    # Simple Kohlrausch model: κ = Σ(ci × λi)
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    contribution = concentration * limiting_conductivity * 1000
                    species_contributions[species] = contribution
                    total_conductivity += contribution
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'model': 'kohlrausch'
        }
    
    def _limiting_law_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Limiting law model."""
        return self._kohlrausch_model(speciation_results, temperature)
    
    def _extended_model(self, speciation_results: Dict[str, float], temperature: float) -> Dict[str, Any]:
        """Extended model with temperature corrections."""
        total_conductivity = 0.0
        species_contributions = {}
        
        for species, concentration in speciation_results.items():
            if concentration > 0:
                limiting_conductivity = self.get_limiting_conductivity(species)
                if limiting_conductivity > 0:
                    # Apply temperature correction
                    temp_corrected_conductivity = self._onsager_temperature_correction(
                        limiting_conductivity, temperature, species
                    )
                    # Convert from S·cm²/mol to μS/cm: multiply by concentration and 1000 for μS
                    contribution = concentration * temp_corrected_conductivity * 1000
                    species_contributions[species] = contribution
                    total_conductivity += contribution
        
        return {
            'total_conductivity': total_conductivity,
            'species_contributions': species_contributions,
            'model': 'extended'
        }
    
    def _get_species_charge(self, species: str) -> int:
        """Get the charge of a species from its name."""
        plus_count = species.count('+')
        minus_count = species.count('-')
        
        if plus_count > 0 and minus_count == 0:
            return plus_count
        elif minus_count > 0 and plus_count == 0:
            return -minus_count
        elif plus_count > 0 and minus_count > 0:
            if species.endswith('+'):
                return plus_count
            elif species.endswith('-'):
                return -minus_count
            else:
                return plus_count - minus_count
        else:
            return 0
    
    def get_conductivity_summary(self, speciation_results: Dict[str, float],
                                temperature: float = 25.0,
                                activity_coefficients: Optional[Dict[str, float]] = None,
                                pH: float = 7.0) -> Dict[str, Any]:
        """Get conductivity summary for all models."""
        
        models = ['phreeqc', 'kohlrausch', 'limiting', 'extended']
        results = {}
        
        for model in models:
            results[model] = self.calculate_conductivity(
                speciation_results, temperature, model, True, activity_coefficients, pH
            )
        
        # Calculate TDS from species concentrations
        tds = self.calculate_tds_from_species(speciation_results)
        
        # Calculate viscosity and density for the summary
        water_viscosity = self._get_water_viscosity(temperature)
        dielectric_constant = self._get_dielectric_constant(temperature)
        
        # Estimate solution density (simplified - could be enhanced with ionic strength)
        # Pure water density at temperature
        water_density = self._estimate_water_density(temperature)
        
        return {
            **results,
            'summary': {
                'recommended_model': 'phreeqc',
                'total_conductivity': results['phreeqc']['total_conductivity'],
                'tds': tds,
                'temperature': temperature,
                'pH': pH,
                'water_viscosity_cp': water_viscosity,  # centipoise
                'dielectric_constant': dielectric_constant,
                'water_density_g_ml': water_density  # g/mL
            }
        }


# Backward compatibility
ConductivityCalculator = EnhancedConductivityCalculator 