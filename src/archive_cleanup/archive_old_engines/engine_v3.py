#!/usr/bin/env python3
"""
Enhanced Geochemical Engine V3 - Integrated with specialized engines and hybrid solver.
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from core.constants import *
from core.unit_converter import UnitConverter
from databases.database_manager import GeochemicalDatabaseManager
from engines.speciation_engine import SpeciationEngine
from engines.precipitation_engine import PrecipitationEngine
from solvers.hybrid_solver import HybridSolver
from optimization.advanced_optimizer import AdvancedOptimizer


class EnhancedGeochemicalEngineV3:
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
        
        # Initialize advanced optimizer
        self.advanced_optimizer = AdvancedOptimizer()
        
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
        
        # Configure optimizer with engine settings
        optimizer_config = {
            'enable_caching': self.config['enable_optimization'],
            'enable_parallel': self.config['enable_parallel'],
            'max_workers': 4,
            'enable_adaptive_solver': True,
            'performance_threshold': 0.1,
            'complexity_threshold': 0.5
        }
        self.advanced_optimizer.set_optimization_config(optimizer_config)
    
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
        results['engine_version'] = 'V3'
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
        """Calculate saturation indices for all minerals."""
        return self.precipitation_engine.calculate_saturation_indices(
            free_concs, activity_coeffs, temperature_c
        )
    
    def identify_precipitating_solids(self, free_concs: Dict[str, float], 
                                    activity_coeffs: Dict[str, float],
                                    temperature_c: float = 25.0) -> List[str]:
        """Identify which solids are likely to precipitate."""
        return self.precipitation_engine.identify_precipitating_solids(
            free_concs, activity_coeffs, temperature_c
        )
    
    def get_solver_stats(self) -> Dict[str, Any]:
        """Get solver performance statistics."""
        stats = self.hybrid_solver.get_solver_stats()
        stats['engine_version'] = 'V3'
        stats['config'] = self.config.copy()
        return stats
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """Update engine configuration."""
        self.config.update(config)
        
        # Update solver config if provided
        if 'solver_config' in config:
            self.hybrid_solver.set_config(config['solver_config'])
    
    def get_config(self) -> Dict[str, Any]:
        """Get current engine configuration."""
        return self.config.copy()
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get engine status and version information."""
        db_info = self.db_manager.get_database_info()
        return {
            'version': 'V3',
            'status': 'ready',
            'database_loaded': len(db_info['cache_status']['cached_databases']) > 0,
            'database_info': db_info,
            'config': self.config.copy(),
            'solver_stats': self.get_solver_stats(),
            'optimization_enabled': self.config['enable_optimization'],
            'optimization_metrics': self.get_optimization_metrics()
        }
    
    def validate_database(self) -> Dict[str, Any]:
        """Validate database integrity and availability."""
        return self.db_manager.validate_database()
    
    def _validate_inputs(self, totals: Dict[str, float], pH: float, temperature_c: float) -> None:
        """Validate input parameters."""
        if not totals:
            raise ValueError("Totals dictionary cannot be empty")
        
        if pH < 0 or pH > 14:
            raise ValueError(f"pH {pH} is outside valid range (0-14)")
        
        if temperature_c < -50 or temperature_c > 150:
            raise ValueError(f"Temperature {temperature_c}°C is outside valid range (-50 to 150°C)")
        
        # Check for negative concentrations
        for species, conc in totals.items():
            if conc < 0:
                raise ValueError(f"Concentration for {species} cannot be negative: {conc}")
    
    def _convert_input_units(self, totals: Dict[str, float]) -> Dict[str, float]:
        """Convert input concentrations from mg/L to mol/L if needed."""
        converted = {}
        
        for species, conc in totals.items():
            # Check if concentration is already in mol/L (typically < 1)
            if conc > 1.0:  # Likely in mg/L
                # Convert mg/L to mol/L
                mol_weight = self._get_molecular_weight(species)
                if mol_weight > 0:
                    converted[species] = conc / (mol_weight * 1000)  # mg/L to mol/L
                else:
                    converted[species] = conc  # Keep as is if molecular weight unknown
            else:
                converted[species] = conc  # Already in mol/L
        
        return converted
    
    def _get_molecular_weight(self, species: str) -> float:
        """Get molecular weight for a species in g/mol."""
        # Common molecular weights (g/mol)
        molecular_weights = {
            'Ca': 40.08,
            'Mg': 24.31,
            'Na': 22.99,
            'K': 39.10,
            'Cl': 35.45,
            'SO4': 96.06,
            'HCO3': 61.02,
            'CO3': 60.01,
            'OH': 17.01,
            'H': 1.01,
            'Fe': 55.85,
            'Al': 26.98,
            'Si': 28.09,
            'PO4': 94.97,
            'NO3': 62.01,
            'NH4': 18.04,
            'F': 19.00,
            'Br': 79.90,
            'I': 126.90,
            'Li': 6.94,
            'Sr': 87.62,
            'Ba': 137.33,
            'Mn': 54.94,
            'Cu': 63.55,
            'Zn': 65.38,
            'Pb': 207.20,
            'Cd': 112.41,
            'As': 74.92,
            'Se': 78.96,
            'Cr': 52.00,
            'Ni': 58.69,
            'Co': 58.93,
            'Mo': 95.94,
            'V': 50.94,
            'U': 238.03,
            'Th': 232.04,
            'Ra': 226.03,
            'Rn': 222.02
        }
        
        return molecular_weights.get(species, 0.0)
    
    def run_legacy_speciation(self, totals: Dict[str, float], pH: float, 
                             temperature_c: float = 25.0) -> Tuple[Dict[str, float], Dict[str, float], float]:
        """Run legacy speciation calculation for compatibility."""
        
        # Validate inputs
        self._validate_inputs(totals, pH, temperature_c)
        
        # Convert units
        totals_mol_l = self._convert_input_units(totals)
        
        # Run speciation
        speciation_results = self.speciation_engine.calculate_speciation(
            totals_mol_l, pH, temperature_c
        )
        
        free_concs = speciation_results.get('free_concentrations', {})
        activity_coeffs = speciation_results.get('activity_coefficients', {})
        ionic_strength = speciation_results.get('ionic_strength', 0.0)
        
        return free_concs, activity_coeffs, ionic_strength
    
    def calculate_all_complexes(self, free_concs: Dict[str, float], 
                              activity_coeffs: Dict[str, float],
                              temperature_c: float = 25.0) -> Dict[str, float]:
        """Calculate all complex concentrations."""
        return self.speciation_engine.calculate_all_complexes(
            free_concs, activity_coeffs, temperature_c
        )
    
    def get_activity_coefficient(self, species: str, ionic_strength: float, 
                               temperature_c: float = 25.0, model: str = 'davies') -> float:
        """Calculate activity coefficient for a species."""
        return self.speciation_engine.get_activity_coefficient(
            species, ionic_strength, temperature_c, model
        )
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        return self.speciation_engine.calculate_pKw(temperature_c)
    
    def calculate_logK_vant_hoff(self, logK_25C: float, delta_h_kjmol: float, 
                               temperature_c: float) -> float:
        """Calculate logK at temperature using van't Hoff equation."""
        return self.speciation_engine.calculate_logK_vant_hoff(
            logK_25C, delta_h_kjmol, temperature_c
        )
    
    def solve_complete_system_optimized(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Solve complete geochemical system using advanced optimization."""
        return self.advanced_optimizer.optimize_complete_system(input_data, self)
    
    def calculate_speciation_only_optimized(self, totals: Dict[str, float], pH: float, 
                                          temperature_c: float = 25.0, 
                                          activity_model: str = 'davies') -> Dict[str, Any]:
        """Calculate speciation only using advanced optimization."""
        input_data = {
            'totals': totals,
            'pH': pH,
            'temperature_c': temperature_c,
            'activity_model': activity_model
        }
        return self.advanced_optimizer.optimize_speciation_calculation(input_data, self)
    
    def calculate_precipitation_only_optimized(self, free_concs: Dict[str, float], 
                                            activity_coeffs: Dict[str, float],
                                            temperature_c: float = 25.0) -> Dict[str, Any]:
        """Calculate precipitation only using advanced optimization."""
        input_data = {
            'free_concentrations': free_concs,
            'activity_coefficients': activity_coeffs,
            'temperature_c': temperature_c
        }
        return self.advanced_optimizer.optimize_precipitation_calculation(input_data, self)
    
    def get_optimization_metrics(self) -> Dict[str, Any]:
        """Get advanced optimization performance metrics."""
        return {
            'performance_metrics': self.advanced_optimizer.get_performance_metrics(),
            'solver_performance': self.advanced_optimizer.get_solver_performance(),
            'cache_stats': self.advanced_optimizer.get_cache_stats(),
            'optimization_config': self.advanced_optimizer.get_optimization_config()
        }
    
    def set_optimization_config(self, config: Dict[str, Any]) -> None:
        """Set advanced optimization configuration."""
        self.advanced_optimizer.set_optimization_config(config)
        
        # Update engine config if optimization settings are provided
        if 'enable_optimization' in config:
            self.config['enable_optimization'] = config['enable_optimization']
        if 'enable_parallel' in config:
            self.config['enable_parallel'] = config['enable_parallel']
    
    def clear_optimization_cache(self) -> None:
        """Clear the advanced optimizer cache."""
        self.advanced_optimizer.clear_cache()
    
    # Solver methods for advanced optimizer compatibility
    def phreeqc_matched_speciation_solver(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """PHREEQC-matched speciation solver for advanced optimizer."""
        totals = input_data.get('totals', {})
        pH = input_data.get('pH', 7.0)
        temperature_c = input_data.get('temperature_c', 25.0)
        activity_model = input_data.get('activity_model', 'davies')
        
        return self.calculate_speciation_only(totals, pH, temperature_c, activity_model)
    
    def improved_speciation_solver(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Improved speciation solver for advanced optimizer."""
        totals = input_data.get('totals', {})
        pH = input_data.get('pH', 7.0)
        temperature_c = input_data.get('temperature_c', 25.0)
        activity_model = input_data.get('activity_model', 'davies')
        
        # Use hybrid solver for improved accuracy
        return self.hybrid_solver.solve_speciation_only(totals, pH, temperature_c, activity_model)
    
    def solve_speciation_mass_conserving(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Mass-conserving speciation solver for advanced optimizer."""
        totals = input_data.get('totals', {})
        pH = input_data.get('pH', 7.0)
        temperature_c = input_data.get('temperature_c', 25.0)
        activity_model = input_data.get('activity_model', 'davies')
        
        # Use complete system solver with mass conservation
        return self.solve_complete_system(input_data) 
 