# =============================================================================
# UNIT CONVERTER
# =============================================================================
# Unified unit conversion utilities for the geochemical engine

import numpy as np
from typing import Dict, List, Union, Optional, Tuple
from .constants import MOLECULAR_WEIGHTS, VALENCE, UNIT_CONVERSIONS

class UnitConverter:
    """
    Unified unit converter for geochemical calculations.
    
    This class provides comprehensive unit conversion capabilities for:
    - Concentration units (mg/L, mol/L, mmol/L, meq/L, ppm, ppm CaCO3)
    - Temperature units (°C, K)
    - Pressure units (atm, bar, psi, Pa)
    - Charge balance calculations
    - Ionic strength calculations
    """
    
    def __init__(self):
        """Initialize the unit converter."""
        self.molecular_weights = MOLECULAR_WEIGHTS
        self.valence = VALENCE
        self.conversion_factors = UNIT_CONVERSIONS
    
    def convert_concentration(self, value: float, from_unit: str, to_unit: str, 
                           species: str = None) -> float:
        """
        Convert concentration between different units.
        
        Args:
            value: Concentration value to convert
            from_unit: Source unit ('mg/L', 'mol/L', 'mmol/L', 'meq/L', 'ppm', 'ppm_CaCO3')
            to_unit: Target unit ('mg/L', 'mol/L', 'mmol/L', 'meq/L', 'ppm', 'ppm_CaCO3')
            species: Species name for molecular weight/valence lookup
            
        Returns:
            Converted concentration value
            
        Raises:
            ValueError: If units are not supported or species not found
        """
        if from_unit == to_unit:
            return value
        
        # Handle direct conversions that don't need mol/L as intermediate
        if from_unit == 'mg/L' and to_unit == 'mmol/L':
            if species is None:
                raise ValueError("Species name required for mg/L to mmol/L conversion")
            mw = self.molecular_weights.get(species)
            if mw is None:
                raise ValueError(f"Molecular weight not found for species: {species}")
            return value / mw  # Direct conversion: mg/L ÷ MW = mmol/L
        
        elif from_unit == 'mmol/L' and to_unit == 'mg/L':
            if species is None:
                raise ValueError("Species name required for mmol/L to mg/L conversion")
            mw = self.molecular_weights.get(species)
            if mw is None:
                raise ValueError(f"Molecular weight not found for species: {species}")
            return value * mw  # Direct conversion: mmol/L × MW = mg/L
        
        elif from_unit == 'mg/L' and to_unit == 'mol/L':
            if species is None:
                raise ValueError("Species name required for mg/L to mol/L conversion")
            mw = self.molecular_weights.get(species)
            if mw is None:
                raise ValueError(f"Molecular weight not found for species: {species}")
            return value / (mw * 1000)  # Direct conversion: mg/L ÷ (MW × 1000) = mol/L
        
        elif from_unit == 'mol/L' and to_unit == 'mg/L':
            if species is None:
                raise ValueError("Species name required for mol/L to mg/L conversion")
            mw = self.molecular_weights.get(species)
            if mw is None:
                raise ValueError(f"Molecular weight not found for species: {species}")
            return value * mw * 1000  # Direct conversion: mol/L × (MW × 1000) = mg/L
        
        # For other conversions, use mol/L as intermediate unit
        mol_per_l = self._to_mol_per_l(value, from_unit, species)
        return self._from_mol_per_l(mol_per_l, to_unit, species)
    
    def _to_mol_per_l(self, value: float, unit: str, species: str = None) -> float:
        """Convert any unit to mol/L."""
        if unit == 'mol/L':
            return value
        elif unit == 'mmol/L':
            return value * 0.001
        elif unit == 'mg/L':
            if species is None:
                raise ValueError("Species name required for mg/L conversion")
            mw = self.molecular_weights.get(species)
            if mw is None:
                raise ValueError(f"Molecular weight not found for species: {species}")
            return value / mw
        elif unit == 'meq/L':
            if species is None:
                raise ValueError("Species name required for meq/L conversion")
            valence = self.valence.get(species)
            if valence is None:
                raise ValueError(f"Valence not found for species: {species}")
            return value / (valence * 1000)  # meq/L to mol/L: divide by (valence * 1000)
        elif unit == 'ppm':
            return value / 1000  # Assuming ppm as mg/L
        elif unit == 'ppm_CaCO3' or unit == 'ppm CaCO3':
            # Correct formula: ppm CaCO3 = mg/L × (MW CaCO3 × Valency Ion) / (MW Ion × 2)
            # So: mg/L = ppm CaCO3 × (MW Ion × 2) / (MW CaCO3 × Valency Ion)
            # Then: mol/L = mg/L / MW
            if species is None:
                raise ValueError("Species name required for ppm CaCO3 conversion")
            mw = self.molecular_weights.get(species)
            valence = self.valence.get(species)
            if mw is None or valence is None:
                raise ValueError(f"Molecular weight or valence not found for species: {species}")
            # MW CaCO3 = 100, factor of 2 for divalent CaCO3
            # Reverse the formula: mg/L = ppm CaCO3 × (MW Ion × 2) / (MW CaCO3 × Valency Ion)
            mg_l = value * (mw * 2) / (100 * abs(valence))
            return mg_l / mw  # Convert mg/L to mol/L
        else:
            raise ValueError(f"Unsupported unit: {unit}")
    
    def _from_mol_per_l(self, mol_per_l: float, unit: str, species: str = None) -> float:
        """Convert from mol/L to any unit."""
        if unit == 'mol/L':
            return mol_per_l
        elif unit == 'mmol/L':
            return mol_per_l * 1000
        elif unit == 'mg/L':
            if species is None:
                raise ValueError("Species name required for mg/L conversion")
            mw = self.molecular_weights.get(species)
            if mw is None:
                raise ValueError(f"Molecular weight not found for species: {species}")
            return mol_per_l * mw
        elif unit == 'meq/L':
            if species is None:
                raise ValueError("Species name required for meq/L conversion")
            valence = self.valence.get(species)
            if valence is None:
                raise ValueError(f"Valence not found for species: {species}")
            return mol_per_l * valence * 1000  # mol/L to meq/L: multiply by (valence * 1000)
        elif unit == 'ppm':
            return mol_per_l * 1000  # Assuming ppm as mg/L
        elif unit == 'ppm_CaCO3' or unit == 'ppm CaCO3':
            # Correct formula: ppm CaCO3 = mg/L × (MW CaCO3 × Valency Ion) / (MW Ion × 2)
            # So: ppm CaCO3 = mol/L × (MW CaCO3 × Valency Ion) / 2
            if species is None:
                raise ValueError("Species name required for ppm CaCO3 conversion")
            valence = self.valence.get(species)
            if valence is None:
                raise ValueError(f"Valence not found for species: {species}")
            # MW CaCO3 = 100, factor of 2 for divalent CaCO3
            return mol_per_l * (100 * abs(valence)) / 2
        else:
            raise ValueError(f"Unsupported unit: {unit}")
    
    def convert_temperature(self, value: float, from_unit: str, to_unit: str) -> float:
        """
        Convert temperature between different units.
        
        Args:
            value: Temperature value to convert
            from_unit: Source unit ('C', 'K')
            to_unit: Target unit ('C', 'K')
            
        Returns:
            Converted temperature value
        """
        if from_unit == to_unit:
            return value
        
        # Convert to Kelvin as intermediate unit
        if from_unit == 'C':
            kelvin = value + 273.15
        elif from_unit == 'K':
            kelvin = value
        else:
            raise ValueError(f"Unsupported temperature unit: {from_unit}")
        
        # Convert from Kelvin to target unit
        if to_unit == 'C':
            return kelvin - 273.15
        elif to_unit == 'K':
            return kelvin
        else:
            raise ValueError(f"Unsupported temperature unit: {to_unit}")
    
    def convert_pressure(self, value: float, from_unit: str, to_unit: str) -> float:
        """
        Convert pressure between different units.
        
        Args:
            value: Pressure value to convert
            from_unit: Source unit ('atm', 'bar', 'psi', 'Pa')
            to_unit: Target unit ('atm', 'bar', 'psi', 'Pa')
            
        Returns:
            Converted pressure value
        """
        if from_unit == to_unit:
            return value
        
        # Convert to Pa as intermediate unit
        if from_unit == 'atm':
            pa = value * 101325.0
        elif from_unit == 'bar':
            pa = value * 100000.0
        elif from_unit == 'psi':
            pa = value * 6894.76
        elif from_unit == 'Pa':
            pa = value
        else:
            raise ValueError(f"Unsupported pressure unit: {from_unit}")
        
        # Convert from Pa to target unit
        if to_unit == 'atm':
            return pa / 101325.0
        elif to_unit == 'bar':
            return pa / 100000.0
        elif to_unit == 'psi':
            return pa / 6894.76
        elif to_unit == 'Pa':
            return pa
        else:
            raise ValueError(f"Unsupported pressure unit: {to_unit}")
    
    def calculate_charge_balance(self, cations: Dict[str, float], 
                               anions: Dict[str, float]) -> Tuple[float, float]:
        """
        Calculate charge balance and error percentage.
        
        Args:
            cations: Dictionary of cation concentrations in meq/L
            anions: Dictionary of anion concentrations in meq/L
            
        Returns:
            Tuple of (charge_balance, error_percentage)
        """
        total_cations = sum(cations.values())
        total_anions = sum(anions.values())
        
        charge_balance = total_cations - total_anions
        total_charge = total_cations + total_anions
        
        if total_charge > 0:
            error_percentage = (abs(charge_balance) / total_charge) * 100
        else:
            error_percentage = 0.0
        
        return charge_balance, error_percentage
    
    def calculate_ionic_strength(self, concentrations: Dict[str, float], 
                               units: str = 'mol/L') -> float:
        """
        Calculate ionic strength from concentrations.
        
        Args:
            concentrations: Dictionary of species concentrations
            units: Units of concentration ('mol/L', 'mg/L', etc.)
            
        Returns:
            Ionic strength in mol/L
        """
        ionic_strength = 0.0
        
        for species, concentration in concentrations.items():
            # Convert to mol/L if needed
            if units != 'mol/L':
                concentration = self.convert_concentration(concentration, units, 'mol/L', species)
            
            # Get valence
            valence = self.valence.get(species, 0)
            
            # Add to ionic strength: I = 0.5 * sum(ci * zi^2)
            ionic_strength += 0.5 * concentration * (valence ** 2)
        
        return ionic_strength
    
    def convert_batch_concentrations(self, concentrations: Dict[str, float], 
                                   from_unit: str, to_unit: str) -> Dict[str, float]:
        """
        Convert a batch of concentrations between units.
        
        Args:
            concentrations: Dictionary of species concentrations
            from_unit: Source unit
            to_unit: Target unit
            
        Returns:
            Dictionary of converted concentrations
        """
        converted = {}
        
        for species, concentration in concentrations.items():
            try:
                converted[species] = self.convert_concentration(
                    concentration, from_unit, to_unit, species
                )
            except ValueError as e:
                # If species not found, try without species-specific conversion
                if 'mg/L' in from_unit and 'mol/L' in to_unit:
                    # Use a default molecular weight of 50 g/mol
                    converted[species] = concentration / 50
                elif 'mol/L' in from_unit and 'mg/L' in to_unit:
                    # Use a default molecular weight of 50 g/mol
                    converted[species] = concentration * 50
                else:
                    converted[species] = concentration  # Keep original value
        
        return converted
    
    def get_available_units(self) -> Dict[str, List[str]]:
        """
        Get available units for different types of measurements.
        
        Returns:
            Dictionary of measurement types and their available units
        """
        return {
            'concentration': ['mg/L', 'mol/L', 'mmol/L', 'meq/L', 'ppm', 'ppm CaCO3'],
            'temperature': ['C', 'K'],
            'pressure': ['atm', 'bar', 'psi', 'Pa']
        }
    
    def validate_conversion(self, value: float, from_unit: str, to_unit: str, 
                          species: str = None) -> bool:
        """
        Validate if a unit conversion is possible.
        
        Args:
            value: Value to convert
            from_unit: Source unit
            to_unit: Target unit
            species: Species name (required for some conversions)
            
        Returns:
            True if conversion is valid, False otherwise
        """
        try:
            self.convert_concentration(value, from_unit, to_unit, species)
            return True
        except (ValueError, KeyError):
            return False

# Global unit converter instance
_unit_converter = None

def get_unit_converter() -> UnitConverter:
    """
    Get the global unit converter instance.
    
    Returns:
        UnitConverter instance
    """
    global _unit_converter
    if _unit_converter is None:
        _unit_converter = UnitConverter()
    return _unit_converter

def convert_concentration(value: float, from_unit: str, to_unit: str, 
                        species: str = None) -> float:
    """
    Convenience function to convert concentration.
    
    Args:
        value: Concentration value
        from_unit: Source unit
        to_unit: Target unit
        species: Species name
        
    Returns:
        Converted concentration
    """
    return get_unit_converter().convert_concentration(value, from_unit, to_unit, species)

def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """
    Convenience function to convert temperature.
    
    Args:
        value: Temperature value
        from_unit: Source unit
        to_unit: Target unit
        
    Returns:
        Converted temperature
    """
    return get_unit_converter().convert_temperature(value, from_unit, to_unit)

def convert_pressure(value: float, from_unit: str, to_unit: str) -> float:
    """
    Convenience function to convert pressure.
    
    Args:
        value: Pressure value
        from_unit: Source unit
        to_unit: Target unit
        
    Returns:
        Converted pressure
    """
    return get_unit_converter().convert_pressure(value, from_unit, to_unit)

def calculate_charge_balance(cations: Dict[str, float], anions: Dict[str, float]) -> Tuple[float, float]:
    """
    Convenience function to calculate charge balance.
    
    Args:
        cations: Cation concentrations in meq/L
        anions: Anion concentrations in meq/L
        
    Returns:
        Tuple of (charge_balance, error_percentage)
    """
    return get_unit_converter().calculate_charge_balance(cations, anions)

def calculate_ionic_strength(concentrations: Dict[str, float], units: str = 'mol/L') -> float:
    """
    Convenience function to calculate ionic strength.
    
    Args:
        concentrations: Species concentrations
        units: Units of concentration
        
    Returns:
        Ionic strength in mol/L
    """
    return get_unit_converter().calculate_ionic_strength(concentrations, units) 
 
        anions: Anion concentrations in meq/L
        
    Returns:
        Tuple of (charge_balance, error_percentage)
    """
    return get_unit_converter().calculate_charge_balance(cations, anions)

def calculate_ionic_strength(concentrations: Dict[str, float], units: str = 'mol/L') -> float:
    """
    Convenience function to calculate ionic strength.
    
    Args:
        concentrations: Species concentrations
        units: Units of concentration
        
    Returns:
        Ionic strength in mol/L
    """
    return get_unit_converter().calculate_ionic_strength(concentrations, units) 
 
        anions: Anion concentrations in meq/L
        
    Returns:
        Tuple of (charge_balance, error_percentage)
    """
    return get_unit_converter().calculate_charge_balance(cations, anions)

def calculate_ionic_strength(concentrations: Dict[str, float], units: str = 'mol/L') -> float:
    """
    Convenience function to calculate ionic strength.
    
    Args:
        concentrations: Species concentrations
        units: Units of concentration
        
    Returns:
        Ionic strength in mol/L
    """
    return get_unit_converter().calculate_ionic_strength(concentrations, units) 
 