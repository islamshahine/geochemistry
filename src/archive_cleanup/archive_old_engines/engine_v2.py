#!/usr/bin/env python3
"""
Enhanced Geochemical Engine V2 - Integrated with specialized engines and hybrid solver.
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from core.constants import *
from core.unit_converter import UnitConverter
from databases.database_manager import GeochemicalDatabaseManager
from engines.speciation_engine import SpeciationEngine
from engines.precipitation_engine import PrecipitationEngine
from solvers.hybrid_solver import HybridSolver


class EnhancedGeochemicalEngineV2:
    """Enhanced geochemical engine with specialized engines and hybrid solver."""
    
    def __init__(self, database_manager: Optional[GeochemicalDatabaseManager] = None):
        """Initialize the enhanced geochemical engine."""
        self.db_manager = database_manager or GeochemicalDatabaseManager()
        self.unit_converter = UnitConverter()
        
        # Initialize specialized engines
        self.speciation_engine = SpeciationEngine(database_manager)
        self.precipitation_engine = PrecipitationEngine(database_manager)
        
        # Initialize hybrid solver
        self.hybrid_solver = HybridSolver(database_manager)
        
        # Engine configuration
        self.config = {
            'default_solver': 'auto',
            'activity_model': 'davies',
            'temperature_c': 25.0,
            'enable_optimization': True,
            'enable_parallel': False,
            'max_iterations': 100,
            'tolerance': 1e-12
        }
    
    def solve_complete_system(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Solve complete geochemical system using hybrid approach."""
        
        # Extract input parameters
        totals = input_data.get('totals', {})
        pH = input_data.get('pH', 7.0)
        temperature_c = input_data.get('temperature_c', self.config['temperature_c'])
        solver_type = input_data.get('solver_type', self.config['default_solver'])
        activity_model = input_data.get('activity_model', self.config['activity_model'])
        
        # Validate inputs
        self._validate_inputs(totals, pH, temperature_c)
        
        # Convert units if needed
        totals_mol_l = self._convert_input_units(totals)
        
        # Solve using hybrid solver
        results = self.hybrid_solver.solve_complete_system(
            totals_mol_l, pH, temperature_c, solver_type
        )
        
        # Add engine metadata
        results['engine_version'] = 'V2'
        results['input_data'] = input_data
        results['config'] = self.config.copy()
        
        return results
    
    def calculate_speciation_only(self, totals: Dict[str, float], pH: float, 
                                temperature_c: float = 25.0, 
                                activity_model: str = 'davies') -> Dict[str, Any]:
        """Calculate speciation only using specialized speciation engine."""
        
        # Validate inputs
        self._validate_inputs(totals, pH, temperature_c)
        
        # Convert units
        totals_mol_l = self._convert_input_units(totals)
        
        # Calculate speciation
        results = self.speciation_engine.calculate_speciation(
            totals_mol_l, pH, temperature_c, activity_model
        )
        
        return results
    
    def calculate_precipitation_only(self, free_concs: Dict[str, float], 
                                  activity_coeffs: Dict[str, float],
                                  temperature_c: float = 25.0) -> Dict[str, Any]:
        """Calculate precipitation only using specialized precipitation engine."""
        
        # Validate inputs
        if temperature_c < -50 or temperature_c > 150:
            raise ValueError(f"Temperature {temperature_c}°C is outside valid range (-50 to 150°C)")
        
        # Calculate precipitation
        results = self.precipitation_engine.calculate_precipitation(
            free_concs, activity_coeffs, temperature_c
        )
        
        return results
    
    def calculate_saturation_indices(self, free_concs: Dict[str, float], 
                                   activity_coeffs: Dict[str, float],
                                   temperature_c: float = 25.0) -> Dict[str, float]:
        """Calculate saturation indices for all solids."""
        
        return self.precipitation_engine.calculate_saturation_indices(
            free_concs, activity_coeffs, temperature_c
        )
    
    def identify_precipitating_solids(self, free_concs: Dict[str, float], 
                                    activity_coeffs: Dict[str, float],
                                    temperature_c: float = 25.0) -> List[str]:
        """Identify which solids are precipitating."""
        
        return self.precipitation_engine.identify_precipitating_solids(
            free_concs, activity_coeffs, temperature_c
        )
    
    def get_solver_stats(self) -> Dict[str, Any]:
        """Get solver statistics and performance metrics."""
        
        stats = self.hybrid_solver.get_solver_stats()
        stats['engine_version'] = 'V2'
        stats['specialized_engines'] = {
            'speciation_engine': 'available',
            'precipitation_engine': 'available'
        }
        
        return stats
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """Update engine configuration."""
        self.config.update(config)
        
        # Update hybrid solver config if provided
        if 'solver_config' in config:
            self.hybrid_solver.set_solver_config(config['solver_config'])
    
    def get_config(self) -> Dict[str, Any]:
        """Get current engine configuration."""
        return self.config.copy()
    
    def validate_database(self) -> Dict[str, Any]:
        """Validate database integrity."""
        return self.db_manager.validate_database_integrity()
    
    def _validate_inputs(self, totals: Dict[str, float], pH: float, temperature_c: float) -> None:
        """Validate input parameters."""
        
        if not totals:
            raise ValueError("No species concentrations provided")
        
        if pH < 0 or pH > 14:
            raise ValueError(f"pH {pH} is outside valid range (0 to 14)")
        
        if temperature_c < -50 or temperature_c > 150:
            raise ValueError(f"Temperature {temperature_c}°C is outside valid range (-50 to 150°C)")
        
        # Check for negative concentrations
        for species, concentration in totals.items():
            if concentration < 0:
                raise ValueError(f"Negative concentration for {species}: {concentration}")
    
    def _convert_input_units(self, totals: Dict[str, float]) -> Dict[str, float]:
        """Convert input concentrations to mol/L if needed."""
        
        # Assume inputs are in mg/L and convert to mol/L
        totals_mol_l = {}
        
        for species, concentration in totals.items():
            # Get molecular weight from database or constants
            mw = self._get_molecular_weight(species)
            
            if mw > 0:
                # Convert mg/L to mol/L using molecular weight directly
                mol_l = concentration / mw  # mg/L ÷ MW = mol/L
                totals_mol_l[species] = mol_l
            else:
                # Assume already in mol/L
                totals_mol_l[species] = concentration
        
        return totals_mol_l
    
    def _get_molecular_weight(self, species: str) -> float:
        """Get molecular weight for a species."""
        
        # Check constants first
        if species in MOLECULAR_WEIGHTS:
            return MOLECULAR_WEIGHTS[species]
        
        # Check database
        species_data = self.db_manager.get_species_data(species)
        if species_data and 'molar_mass' in species_data:
            return species_data['molar_mass']
        
        # Default molecular weights for common species
        default_mw = {
            'H+': 1.008,
            'OH-': 17.008,
            'Ca+2': 40.078,
            'Mg+2': 24.305,
            'Na+': 22.990,
            'K+': 39.098,
            'Cl-': 35.453,
            'SO4-2': 96.064,
            'HCO3-': 61.017,
            'CO3-2': 60.009,
            'NO3-': 62.005,
            'PO4-3': 94.971
        }
        
        return default_mw.get(species, 0.0)
    
    def run_legacy_speciation(self, totals: Dict[str, float], pH: float, 
                             temperature_c: float = 25.0) -> Tuple[Dict[str, float], Dict[str, float], float]:
        """Run legacy speciation method for backward compatibility."""
        
        # Convert to new format
        input_data = {
            'totals': totals,
            'pH': pH,
            'temperature_c': temperature_c,
            'solver_type': 'phreeqc_matched'
        }
        
        # Solve using new engine
        results = self.solve_complete_system(input_data)
        
        # Extract legacy format results
        speciation_results = results.get('speciation_results', {})
        free_concs = speciation_results.get('free_concentrations', {})
        complex_concs = speciation_results.get('complex_concentrations', {})
        ionic_strength = speciation_results.get('ionic_strength', 0.0)
        
        return free_concs, complex_concs, ionic_strength
    
    def calculate_all_complexes(self, free_concs: Dict[str, float], 
                              activity_coeffs: Dict[str, float],
                              temperature_c: float = 25.0) -> Dict[str, float]:
        """Calculate all complexes using speciation engine."""
        
        # Use speciation engine's complex calculation
        return self.speciation_engine._calculate_complexes(
            free_concs, activity_coeffs, temperature_c
        )
    
    def get_activity_coefficient(self, species: str, ionic_strength: float, 
                               temperature_c: float = 25.0, model: str = 'davies') -> float:
        """Get activity coefficient for a species."""
        
        # Create temporary concentration dict
        temp_concs = {species: 1.0}
        
        # Calculate activity coefficients
        activity_coeffs = self.speciation_engine._calculate_activity_coefficients(
            temp_concs, 7.0, ionic_strength, model, temperature_c
        )
        
        return activity_coeffs.get(species, 1.0)
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        return self.speciation_engine._calculate_pKw(temperature_c)
    
    def calculate_logK_vant_hoff(self, logK_25C: float, delta_h_kjmol: float, 
                                temperature_c: float) -> float:
        """Calculate logK at different temperature using van't Hoff equation."""
        return self.speciation_engine._calculate_logK_vant_hoff(logK_25C, delta_h_kjmol, temperature_c) 
 