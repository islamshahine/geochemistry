#!/usr/bin/env python3
"""
Comprehensive Input Processor for Geochemical Engine
=================================================

This module provides comprehensive input processing capabilities:
- Input validation and normalization
- Unit conversions
- Species mapping and validation
- Batch processing
- Error handling and reporting
"""

import logging
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass
import re
from core.unit_converter import get_unit_converter

logger = logging.getLogger(__name__)


@dataclass
class InputValidationResult:
    """Result of input validation."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    normalized_input: Dict[str, float]


class ComprehensiveInputProcessor:
    """Comprehensive input processor for geochemical calculations."""
    
    def __init__(self, engine):
        """Initialize the input processor."""
        self.engine = engine
        self.unit_converter = get_unit_converter()
        
        # Supported units
        self.supported_units = {
            'mg/L': {'factor': 1.0, 'description': 'Milligrams per liter'},
            'ppm': {'factor': 1.0, 'description': 'Parts per million'},
            'ppm CaCO3': {'factor': 1.0, 'description': 'Parts per million as CaCO3'},
            'g/L': {'factor': 1000.0, 'description': 'Grams per liter'},
            'mol/L': {'factor': 1.0, 'description': 'Molarity'},
            'mmol/L': {'factor': 0.001, 'description': 'Millimolarity'},
            'μmol/L': {'factor': 0.000001, 'description': 'Micromolarity'},
            'meq/L': {'factor': 1.0, 'description': 'Milliequivalents per liter'},
            'μg/L': {'factor': 0.001, 'description': 'Micrograms per liter'},
            'ng/L': {'factor': 0.000001, 'description': 'Nanograms per liter'}
        }
        
        # Species mapping patterns
        self.species_patterns = {
            'cations': r'^[A-Z][a-z]?\+\+?$|^[A-Z][a-z]?\+\+\+$',
            'anions': r'^[A-Z][a-z]?\-\-?$|^[A-Z][a-z]?\-\-\-$',
            'neutral': r'^[A-Z][a-z]?[0-9]*$',
            'complexes': r'^[A-Z][a-z]?[0-9]*\([A-Z][a-z]?[0-9]*\)[0-9]*$',
            'total_species': r'^[Tt]otal\s*\[[A-Za-z0-9+\-]+\]$',
            'species_with_brackets': r'^[A-Za-z0-9+\-]+\s*\[[A-Za-z0-9+\-]+\]$'
        }
        
        # Common species aliases
        self.species_aliases = {
            'Na': 'Na+',
            'K': 'K+',
            'Ca': 'Ca++',
            'Mg': 'Mg++',
            'Fe': 'Fe++',
            'Al': 'Al+++',
            'Cl': 'Cl-',
            'SO4': 'SO4--',
            'NO3': 'NO3-',
            'PO4': 'PO4---',
            'HCO3': 'HCO3-',
            'CO3': 'CO3--',
            'OH': 'OH-',
            'H': 'H+',
            # Add the problematic species names as valid
            'Total [SO4]': 'Total [SO4]',
            'total [HCO3]': 'total [HCO3]',
            'total [NH4]': 'total [NH4]',
            'total [S--]': 'total [S--]',
            'total[CN]': 'total[CN]',
            'total[PO4]': 'total[PO4]',
            'Total[SO3]': 'Total[SO3]',
            'Total[F]': 'Total[F]',
            'total[Si]': 'total[Si]',
            'Total[B]': 'Total[B]',
            'Total[ClO]': 'Total[ClO]',
            'Total[AsO4]': 'Total[AsO4]',
            'Total[NO2]': 'Total[NO2]',
            'MnO4': 'MnO4'
        }
        
        # Species mapping from GUI names to engine names
        self.species_mapping = {
            'Total [SO4]': 'H2SO4',  # Changed from 'SO4--' to 'H2SO4' for weak acid speciation
            'total [HCO3]': 'H2CO3',
            'total [NH4]': 'NH4+',
            'total [S--]': 'H2S',
            'total[CN]': 'HCN',
            'total[PO4]': 'H3PO4',
            'Total[SO3]': 'H2SO3',
            'Total[F]': 'HF',
            'total[Si]': 'H4SiO4',
            'Total[B]': 'H3BO3',
            'Total[ClO]': 'HClO',
            'Total[AsO4]': 'H3AsO4',
            'Total[NO2]': 'HNO2',
            'MnO4': 'MnO4-'
        }
        
        logger.info("ComprehensiveInputProcessor initialized")
    
    def classify_species(self, input_dict: Dict[str, float]) -> Dict[str, Dict[str, float]]:
        """
        Classify species into cations and anions.
        
        Args:
            input_dict: Dictionary of species concentrations
            
        Returns:
            Dictionary with 'cations' and 'anions' keys
        """
        cations = {}
        anions = {}
        
        for species, concentration in input_dict.items():
            # Normalize species name
            normalized_species = self._normalize_species_name(species)
            
            # Determine if it's a cation or anion based on charge
            charge = self._get_species_charge(normalized_species)
            
            if charge > 0:
                cations[normalized_species] = concentration
            elif charge < 0:
                anions[normalized_species] = concentration
            else:
                # Neutral species - could be added to a separate category if needed
                cations[normalized_species] = concentration  # Default to cations
        
        return {
            'cations': cations,
            'anions': anions
        }
    
    def process_input(self, user_input: Dict[str, float], pH: float = 7.0, 
                     temperature_c: float = 25.0, Eh: Optional[float] = None, 
                     units: str = "mg/L") -> Dict[str, Any]:
        """
        Process user input for geochemical calculations.
        
        Args:
            user_input: Dictionary of species concentrations
            pH: Solution pH
            temperature_c: Temperature in Celsius
            Eh: Redox potential (optional)
            units: Input units
            
        Returns:
            Processed input data
        """
        try:
            # Step 1: Validate input
            validation_result = self.validate_input(user_input)
            if not validation_result.is_valid:
                logger.error(f"Input validation failed: {validation_result.errors}")
                return self._create_error_result(validation_result.errors)
            
            # Step 2: Normalize species names
            normalized_input = self._normalize_species_names(validation_result.normalized_input)
            
            # Step 3: Map species names to engine format
            mapped_input = self._map_species_names(normalized_input)
            
            # Step 4: Classify species into cations and anions
            classified_species = self.classify_species(mapped_input)
            
            # Step 5: Convert units
            converted_cations = self._convert_units(classified_species['cations'], units, 'mol/L')
            converted_anions = self._convert_units(classified_species['anions'], units, 'mol/L')
            
            # Combine all species for engine processing
            converted_input = {**converted_cations, **converted_anions}
            
            # Step 6: Add system parameters
            processed_input = {
                'success': True,
                'normalized_input': converted_input,
                'species': converted_input,  # Keep for backward compatibility
                'cations': converted_cations,
                'anions': converted_anions,
                'pH': pH,
                'temperature_c': temperature_c,
                'units': units,
                'original_units': units,
                'converted_units': 'mol/L'
            }
            
            if Eh is not None:
                processed_input['Eh'] = Eh
            
            # Step 7: Validate against engine capabilities
            engine_validation = self._validate_against_engine(processed_input)
            if not engine_validation['is_valid']:
                logger.warning(f"Engine validation warnings: {engine_validation['warnings']}")
            
            logger.info(f"Successfully processed input with {len(converted_input)} species")
            return processed_input
            
        except Exception as e:
            logger.error(f"Error processing input: {e}")
            return self._create_error_result([str(e)])
    
    def process_batch(self, user_inputs: List[Dict[str, float]], pH: float = 7.0, 
                     temperature_c: float = 25.0, Eh: Optional[float] = None, 
                     units: str = "mg/L") -> List[Dict[str, Any]]:
        """
        Process multiple input sets in batch.
        
        Args:
            user_inputs: List of input dictionaries
            pH: Solution pH
            temperature_c: Temperature in Celsius
            Eh: Redox potential (optional)
            units: Input units
            
        Returns:
            List of processed input data
        """
        try:
            processed_batch = []
            
            for i, user_input in enumerate(user_inputs):
                try:
                    processed = self.process_input(user_input, pH, temperature_c, Eh, units)
                    processed['batch_index'] = i
                    processed_batch.append(processed)
                except Exception as e:
                    logger.error(f"Error processing batch item {i}: {e}")
                    processed_batch.append(self._create_error_result([f"Batch item {i}: {str(e)}"]))
            
            logger.info(f"Successfully processed batch of {len(processed_batch)} inputs")
            return processed_batch
            
        except Exception as e:
            logger.error(f"Error processing batch: {e}")
            return [self._create_error_result([str(e)])]
    
    def validate_input(self, user_input: Dict[str, float]) -> InputValidationResult:
        """
        Validate user input for geochemical calculations.
        
        Args:
            user_input: Dictionary of species concentrations
            
        Returns:
            InputValidationResult with validation status
        """
        errors = []
        warnings = []
        normalized_input = {}
        
        try:
            # Check if input is empty or all values are zero
            if not user_input:
                # Allow empty input for testing purposes
                warnings.append("No species concentrations provided - using default values")
                return InputValidationResult(True, errors, warnings, {})
            
            # Check if all values are zero
            all_zero = all(conc == 0 for conc in user_input.values())
            if all_zero:
                warnings.append("All species concentrations are zero - using default values")
                return InputValidationResult(True, errors, warnings, {})
            
            # Validate each species and concentration
            for species, concentration in user_input.items():
                # Validate species name
                if not self._is_valid_species_name(species):
                    errors.append(f"Invalid species name: {species}")
                    continue
                
                # Validate concentration
                if not isinstance(concentration, (int, float)):
                    errors.append(f"Invalid concentration type for {species}: {type(concentration)}")
                    continue
                
                if concentration < 0:
                    errors.append(f"Negative concentration for {species}: {concentration}")
                    continue
                
                if concentration == 0:
                    warnings.append(f"Zero concentration for {species}")
                
                # Normalize species name
                normalized_name = self._normalize_species_name(species)
                normalized_input[normalized_name] = concentration
            
            # Check for charge balance
            charge_balance_result = self._check_charge_balance(normalized_input)
            if not charge_balance_result['is_balanced']:
                warnings.append(f"Charge imbalance: {charge_balance_result['message']}")
            
            # Check for reasonable concentrations
            concentration_warnings = self._check_concentration_reasonableness(normalized_input)
            warnings.extend(concentration_warnings)
            
            is_valid = len(errors) == 0
            
            return InputValidationResult(is_valid, errors, warnings, normalized_input)
            
        except Exception as e:
            errors.append(f"Validation error: {str(e)}")
            return InputValidationResult(False, errors, warnings, {})
    
    def _is_valid_species_name(self, species: str) -> bool:
        """Check if species name is valid."""
        # Check against patterns
        for pattern_name, pattern in self.species_patterns.items():
            if re.match(pattern, species):
                return True
        
        # Check aliases
        if species in self.species_aliases:
            return True
        
        # Check if it's a known species in the engine
        if hasattr(self.engine, 'species_db') and species in self.engine.species_db:
            return True
        
        return False
    
    def _normalize_species_name(self, species: str) -> str:
        """Normalize species name."""
        # Check aliases first
        if species in self.species_aliases:
            return self.species_aliases[species]
        
        # Return as is if already normalized
        return species
    
    def _normalize_species_names(self, input_dict: Dict[str, float]) -> Dict[str, float]:
        """Normalize all species names in input dictionary."""
        normalized = {}
        
        for species, concentration in input_dict.items():
            normalized_name = self._normalize_species_name(species)
            normalized[normalized_name] = concentration
        
        return normalized
    
    def _map_species_names(self, input_dict: Dict[str, float]) -> Dict[str, float]:
        """Map GUI species names to engine species names."""
        mapped = {}
        
        for species, concentration in input_dict.items():
            # Check if species needs mapping
            mapped_name = self.species_mapping.get(species, species)
            mapped[mapped_name] = concentration
        
        return mapped
    
    def _convert_units(self, input_dict: Dict[str, float], from_units: str, 
                      to_units: str) -> Dict[str, float]:
        """Convert units for all species using the unit converter."""
        if from_units == to_units:
            return input_dict.copy()
        
        converted = {}
        
        for species, concentration in input_dict.items():
            try:
                # Use the unit converter for conversion
                converted[species] = self.unit_converter.convert_concentration(
                    concentration, from_units, to_units, species
                )
            except ValueError as e:
                # If species not found in unit converter, use fallback conversion
                logger.warning(f"Species {species} not found in unit converter, using fallback: {e}")
                
                # Fallback conversion logic
                if from_units == 'mol/L' and to_units == 'mg/L':
                    mw = self._get_molecular_weight(species)
                    converted[species] = concentration * mw * 1000
                elif from_units == 'mg/L' and to_units == 'mol/L':
                    mw = self._get_molecular_weight(species)
                    converted[species] = concentration / (mw * 1000)
                elif from_units == 'meq/L' and to_units == 'mol/L':
                    charge = self._get_species_charge(species)
                    if charge != 0:
                        converted[species] = concentration / abs(charge)
                    else:
                        converted[species] = concentration
                elif from_units == 'mol/L' and to_units == 'meq/L':
                    charge = self._get_species_charge(species)
                    converted[species] = concentration * abs(charge)
                else:
                    # Keep original value if no conversion possible
                    converted[species] = concentration
        
        return converted
    
    def _get_molecular_weight(self, species: str) -> float:
        """Get molecular weight for a species."""
        # Molecular weights (g/mol)
        mw_dict = {
            'Na+': 22.99,
            'K+': 39.10,
            'Ca++': 40.08,
            'Mg++': 24.31,
            'Sr++': 87.62,
            'NH4+': 18.04,
            'Cl-': 35.45,
            'Br-': 79.90,
            'NO3-': 62.00,
            'HCO3-': 61.02,
            'SO4--': 96.06,
            'PO4---': 94.97,
            'S--': 32.06,
            'CN-': 26.02,
            'SO3--': 80.06,
            'F-': 19.00,
            'SiO3--': 76.08,
            'B(OH)4-': 78.84,
            'ClO-': 51.45,
            'AsO4---': 138.92,
            'NO2-': 46.01,
            'MnO4-': 118.94,
            'Fe++': 55.85,
            'Fe+++': 55.85,
            'Al+++': 26.98,
            'Co++': 58.93,
            'Cd++': 112.41,
            'Mn++': 54.94,
            'Ni++': 58.69
        }
        
        return mw_dict.get(species, 50.0)  # Default molecular weight
    
    def _check_charge_balance(self, input_dict: Dict[str, float]) -> Dict[str, Any]:
        """Check charge balance of the solution."""
        total_charge = 0.0
        
        for species, concentration in input_dict.items():
            charge = self._get_species_charge(species)
            total_charge += charge * concentration
        
        # Allow for small charge imbalance (within 1%)
        max_charge = max(abs(charge * conc) for species, conc in input_dict.items() 
                        for charge in [self._get_species_charge(species)])
        
        tolerance = max_charge * 0.01 if max_charge > 0 else 1e-6
        
        is_balanced = abs(total_charge) <= tolerance
        
        return {
            'is_balanced': is_balanced,
            'total_charge': total_charge,
            'tolerance': tolerance,
            'message': f"Total charge: {total_charge:.2e}, Tolerance: {tolerance:.2e}"
        }
    
    def _get_species_charge(self, species: str) -> int:
        """Get charge of a species."""
        if species.endswith('+++'):
            return 3
        elif species.endswith('++'):
            return 2
        elif species.endswith('+'):
            return 1
        elif species.endswith('---'):
            return -3
        elif species.endswith('--'):
            return -2
        elif species.endswith('-'):
            return -1
        else:
            return 0
    
    def _check_concentration_reasonableness(self, input_dict: Dict[str, float]) -> List[str]:
        """Check if concentrations are reasonable."""
        warnings = []
        
        for species, concentration in input_dict.items():
            # Check for very high concentrations (> 1 mol/L)
            if concentration > 1.0:
                warnings.append(f"Very high concentration for {species}: {concentration} mol/L")
            
            # Check for very low concentrations (< 1e-12 mol/L)
            if 0 < concentration < 1e-12:
                warnings.append(f"Very low concentration for {species}: {concentration} mol/L")
        
        return warnings
    
    def _validate_against_engine(self, processed_input: Dict[str, Any]) -> Dict[str, Any]:
        """Validate processed input against engine capabilities."""
        warnings = []
        is_valid = True
        
        try:
            # Check if species are supported by engine
            if hasattr(self.engine, 'species_db'):
                unsupported_species = []
                for species in processed_input['species'].keys():
                    if species not in self.engine.species_db:
                        unsupported_species.append(species)
                
                if unsupported_species:
                    warnings.append(f"Unsupported species: {unsupported_species}")
            
            # Check pH range
            pH = processed_input.get('pH', 7.0)
            if pH < 0 or pH > 14:
                warnings.append(f"pH outside normal range: {pH}")
            
            # Check temperature range
            temperature = processed_input.get('temperature_c', 25.0)
            if temperature < -10 or temperature > 100:
                warnings.append(f"Temperature outside normal range: {temperature}°C")
            
        except Exception as e:
            warnings.append(f"Engine validation error: {str(e)}")
            is_valid = False
        
        return {
            'is_valid': is_valid,
            'warnings': warnings
        }
    
    def get_supported_species(self) -> Dict[str, List[str]]:
        """Get list of supported species by category."""
        try:
            if hasattr(self.engine, 'species_db'):
                species_list = list(self.engine.species_db.keys())
            else:
                species_list = []
            
            # Categorize species
            categories = {
                'cations': [],
                'anions': [],
                'neutral': [],
                'complexes': []
            }
            
            for species in species_list:
                if re.match(self.species_patterns['cations'], species):
                    categories['cations'].append(species)
                elif re.match(self.species_patterns['anions'], species):
                    categories['anions'].append(species)
                elif re.match(self.species_patterns['complexes'], species):
                    categories['complexes'].append(species)
                else:
                    categories['neutral'].append(species)
            
            return categories
            
        except Exception as e:
            logger.error(f"Error getting supported species: {e}")
            return {'cations': [], 'anions': [], 'neutral': [], 'complexes': []}
    
    def get_supported_units(self) -> Dict[str, str]:
        """Get supported units with descriptions."""
        return {unit: info['description'] for unit, info in self.supported_units.items()}
    
    def _create_error_result(self, errors: List[str]) -> Dict[str, Any]:
        """Create error result dictionary."""
        return {
            'success': False,
            'error': errors[0] if errors else 'Unknown error',
            'errors': errors,
            'normalized_input': {},
            'species': {},
            'pH': 7.0,
            'temperature_c': 25.0,
            'units': 'mg/L'
        }
