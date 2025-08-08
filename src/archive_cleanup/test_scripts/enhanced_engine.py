#!/usr/bin/env python3
"""
Enhanced Geochemical Engine with Full Integration
==============================================

This enhanced engine integrates all specialized components:
- SpeciationEngine for speciation calculations
- PrecipitationEngine for mineral precipitation
- HybridSolver for multiple solver approaches
- AdvancedOptimizer for performance optimization
- DatabaseManager for unified data access
- PerformanceMonitor for execution tracking

Maintains compatibility with engine_optimized.py while leveraging
all specialized components for maximum performance and modularity.
"""

import json
import os
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import time
import math
import logging
from functools import wraps
from dataclasses import dataclass
from datetime import datetime

# Import specialized components
from engines.speciation_engine import SpeciationEngine
from engines.precipitation_engine import PrecipitationEngine
from solvers.hybrid_solver import HybridSolver
from optimization.advanced_optimizer import AdvancedOptimizer
from optimization.performance_monitor import PerformanceMonitor, performance_timer, memory_monitor
from databases.database_manager import GeochemicalDatabaseManager
from input_processor import ComprehensiveInputProcessor

# Global logging setup
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)


@dataclass
class EnhancedCalculationResult:
    """Enhanced data class for calculation results with full integration metrics."""
    free_ions: Dict[str, float]
    complex_concentrations: Dict[str, float]
    precipitation_results: Dict[str, float]
    mass_balances: Dict[str, float]
    performance_metrics: Dict[str, Any]
    execution_time: float
    memory_usage_mb: float
    convergence: bool
    solver_used: str
    optimization_level: str
    error_count: int = 0


class EnhancedEngine:
    """
    Enhanced geochemical engine with full integration of specialized components.
    
    This engine maintains compatibility with engine_optimized.py while leveraging
    all specialized components for maximum performance and modularity.
    """
    
    def __init__(self, database_path: Optional[str] = None):
        """Initialize the enhanced engine with all specialized components."""
        self.engine_dir = os.path.dirname(os.path.abspath(__file__))
        self.databases_dir = os.path.join(self.engine_dir, "databases")
        
        # Initialize specialized engines
        self.speciation_engine = SpeciationEngine()
        self.precipitation_engine = PrecipitationEngine()
        self.hybrid_solver = HybridSolver()
        self.advanced_optimizer = AdvancedOptimizer()
        
        # Initialize database manager
        if database_path:
            self.database_manager = GeochemicalDatabaseManager(database_path)
        else:
            self.database_manager = GeochemicalDatabaseManager(self.databases_dir)
        
        # Initialize performance monitoring
        self.performance_monitor = PerformanceMonitor(enable_monitoring=True)
        
        # Initialize input processor
        self.input_processor = ComprehensiveInputProcessor(self)
        
        # Load databases through database manager
        self.complexes = self._load_complexes()
        self.solids = self._load_solids()
        self.species_db = self._load_species_db()
        self.pKas = self._load_pKas()
        
        # Performance tracking
        self.calculation_history = []
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0,
            'solver_selections': {},
            'optimization_levels': {}
        }
        
        # Charge cache for performance
        self._charge_cache = {}
        
        # Start performance monitoring
        self.performance_monitor.start_monitoring()
        
        logging.info("Enhanced Engine initialized successfully with all specialized components")
    
    @performance_timer("database_loading")
    def _load_complexes(self) -> List[Dict[str, Any]]:
        """Load complexes database using database manager."""
        try:
            complexes = self.database_manager.load_database('complexes')
            logging.info(f"Loaded {len(complexes)} complexes from database manager")
            return complexes
        except Exception as e:
            logging.error(f"Error loading complexes database: {e}")
            return []
    
    @performance_timer("database_loading")
    def _load_solids(self) -> List[Dict[str, Any]]:
        """Load solids database using database manager."""
        try:
            solids = self.database_manager.load_database('solids')
            logging.info(f"Loaded {len(solids)} solids from database manager")
            return solids
        except Exception as e:
            logging.error(f"Error loading solids database: {e}")
            return []
    
    @performance_timer("database_loading")
    def _load_species_db(self) -> Dict[str, Dict[str, Any]]:
        """Load species database using database manager."""
        try:
            species_db = self.database_manager.load_database('species')
            logging.info(f"Loaded {len(species_db)} species from database manager")
            return species_db
        except Exception as e:
            logging.error(f"Error loading species database: {e}")
            return {}
    
    @performance_timer("database_loading")
    def _load_pKas(self) -> Dict[str, Dict[str, Any]]:
        """Load pKa database using database manager."""
        try:
            pKas = self.database_manager.load_database('pkas')
            logging.info(f"Loaded {len(pKas)} pKa entries from database manager")
            return pKas
        except Exception as e:
            logging.error(f"Error loading pKa database: {e}")
            return {}
    
    # =============================================================================
    # DELEGATION METHODS - Integrate with specialized engines
    # =============================================================================
    
    def calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, 
                                            pH: float, temperature_c: float = 25.0):
        """Delegate to speciation engine."""
        return self.speciation_engine.calculate_metal_hydroxide_speciation(
            metal_ion, total_metal, pH, temperature_c
        )
    
    def speciate_weak_acids(self, totals: Dict[str, float], ph: float, 
                            temperature: float = 25.0) -> Dict[str, float]:
        """Delegate to speciation engine."""
        return self.speciation_engine.speciate_weak_acids(totals, ph, temperature)
    
    def calculate_all_complexes(self, free_ions, activity_coeffs, complexes, temperature_c=25.0):
        """Delegate to speciation engine."""
        return self.speciation_engine.calculate_all_complexes(
            free_ions, activity_coeffs, complexes, temperature_c
        )
    
    def calculate_precipitation(self, free_ions, activity_coeffs, solids):
        """Delegate to precipitation engine."""
        return self.precipitation_engine.calculate_precipitation(
            free_ions, activity_coeffs, solids
        )
    
    def phreeqc_matched_speciation_solver(self, all_species_totals, pH, complexes, solids, **kwargs):
        """Delegate to hybrid solver."""
        return self.hybrid_solver.solve_complete_system(
            all_species_totals, pH, complexes, solids, **kwargs
        )
    
    def simple_phreeqc_matched_speciation_solver(self, all_species_totals, pH, complexes, solids, **kwargs):
        """Delegate to hybrid solver with simple mode."""
        kwargs['solver_type'] = 'simple'
        return self.hybrid_solver.solve_complete_system(
            all_species_totals, pH, complexes, solids, **kwargs
        )
    
    def optimize_calculation(self, input_data: Dict[str, Any], calc_type: str) -> Dict[str, Any]:
        """Delegate to advanced optimizer."""
        return self.advanced_optimizer.optimize_speciation_calculation(input_data, self)
    
    # =============================================================================
    # COMPATIBILITY METHODS - Maintain engine_optimized.py interface
    # =============================================================================
    
    @performance_timer("ionic_strength_calculation")
    def calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength - delegate to speciation engine."""
        return self.speciation_engine.calculate_ionic_strength(species)
    
    @performance_timer("activity_calculation")
    def calculate_all_activities(self, species: Dict[str, float], I: float, 
                                model: str = 'auto', temperature: float = 25.0) -> Dict[str, float]:
        """Calculate activity coefficients - delegate to speciation engine."""
        return self.speciation_engine.calculate_all_activities(species, I, model, temperature)
    
    def calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:
        """Calculate OH- concentration - delegate to speciation engine."""
        return self.speciation_engine.calculate_oh_conc(pH, temperature_c)
    
    def calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw - delegate to speciation engine."""
        return self.speciation_engine.calculate_pKw(temperature_c)
    
    def get_activity_coefficient(self, model: str, z: int, I: float, **kwargs) -> float:
        """Get activity coefficient - delegate to speciation engine."""
        return self.speciation_engine.get_activity_coefficient(model, z, I, **kwargs)
    
    def calculate_density(self, species: Dict[str, float], temperature_c: float = 25.0) -> float:
        """Calculate density - delegate to speciation engine."""
        return self.speciation_engine.calculate_density(species, temperature_c)
    
    def molarity_to_molality(self, molarity: float, density: float) -> float:
        """Convert molarity to molality - delegate to speciation engine."""
        return self.speciation_engine.molarity_to_molality(molarity, density)
    
    def molality_to_molarity(self, molality: float, density: float) -> float:
        """Convert molality to molarity - delegate to speciation engine."""
        return self.speciation_engine.molality_to_molarity(molality, density)
    
    # =============================================================================
    # DATABASE MANAGER METHODS - Expose database functionality
    # =============================================================================
    
    def get_species_data(self, species_name: str = None) -> Dict[str, Any]:
        """Get species data using database manager."""
        return self.database_manager.get_species_data(species_name)
    
    def get_complex_data(self, complex_name: str = None) -> Dict[str, Any]:
        """Get complex data using database manager."""
        return self.database_manager.get_complex_data(complex_name)
    
    def get_solid_data(self, solid_name: str = None) -> Dict[str, Any]:
        """Get solid data using database manager."""
        return self.database_manager.get_solid_data(solid_name)
    
    def get_pka_data(self, acid_name: str = None) -> Dict[str, Any]:
        """Get pKa data using database manager."""
        return self.database_manager.get_pka_data(acid_name)
    
    def get_activity_model_parameters(self, model_name: str) -> Dict[str, Any]:
        """Get activity model parameters using database manager."""
        return self.database_manager.get_activity_model_parameters(model_name)
    
    def search_species(self, search_term: str, search_type: str = 'name') -> List[Dict[str, Any]]:
        """Search species using database manager."""
        return self.database_manager.search_species(search_term, search_type)
    
    def search_acids(self, search_term: str, search_type: str = 'name') -> List[Dict[str, Any]]:
        """Search acids using database manager."""
        return self.database_manager.search_acids(search_term, search_type)
    
    def get_complexes_by_metal(self, metal: str) -> List[Dict[str, Any]]:
        """Get complexes by metal using database manager."""
        return self.database_manager.get_complexes_by_metal(metal)
    
    def get_solids_by_cation(self, cation: str) -> List[Dict[str, Any]]:
        """Get solids by cation using database manager."""
        return self.database_manager.get_solids_by_cation(cation)
    
    def validate_database_integrity(self) -> Dict[str, Any]:
        """Validate database integrity using database manager."""
        return self.database_manager.validate_database_integrity()
    
    def clear_database_cache(self):
        """Clear database cache using database manager."""
        return self.database_manager.clear_cache()
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get database info using database manager."""
        return self.database_manager.get_database_info()
    
    # =============================================================================
    # PERFORMANCE MONITORING METHODS
    # =============================================================================
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        stats = self.performance_stats.copy()
        if stats['total_calculations'] > 0:
            stats['average_execution_time'] = stats['total_execution_time'] / stats['total_calculations']
        return stats
    
    def get_calculation_history(self) -> List[Dict[str, Any]]:
        """Get calculation history."""
        return self.calculation_history.copy()
    
    def clear_performance_data(self):
        """Clear performance data."""
        self.calculation_history.clear()
        self.performance_stats = {
            'total_calculations': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'cache_hits': 0,
            'cache_misses': 0,
            'solver_selections': {},
            'optimization_levels': {}
        }
    
    # =============================================================================
    # INPUT PROCESSING METHODS
    # =============================================================================
    
    def process_input(self, user_input: Dict[str, float], pH: float = 7.0, 
                     temperature_c: float = 25.0, Eh: Optional[float] = None, 
                     units: str = "mg/L") -> Dict[str, Any]:
        """Process input using input processor."""
        return self.input_processor.process_input(
            user_input, pH, temperature_c, Eh, units
        )
    
    def process_batch(self, user_inputs, pH=7.0, temperature_c=25.0, 
                     Eh=None, units="mg/L"):
        """Process batch input using input processor."""
        return self.input_processor.process_batch(
            user_inputs, pH, temperature_c, Eh, units
        )
    
    def get_supported_species(self) -> Dict[str, List[str]]:
        """Get supported species using input processor."""
        return self.input_processor.get_supported_species()
    
    def validate_input(self, user_input: Dict[str, float]) -> Tuple[bool, List[str]]:
        """Validate input using input processor."""
        return self.input_processor.validate_input(user_input)
    
    # =============================================================================
    # OPTIMIZATION METHODS
    # =============================================================================
    
    def set_optimization_config(self, config: Dict[str, Any]):
        """Set optimization configuration."""
        self.advanced_optimizer.set_optimization_config(config)
    
    def get_optimization_config(self) -> Dict[str, Any]:
        """Get optimization configuration."""
        return self.advanced_optimizer.get_optimization_config()
    
    def clear_cache(self):
        """Clear optimization cache."""
        self.advanced_optimizer.clear_cache()
    
    def get_optimization_stats(self) -> Dict[str, Any]:
        """Get optimization statistics."""
        return self.advanced_optimizer.get_performance_metrics()
    
    # =============================================================================
    # MAIN SOLVER METHODS - Enhanced with full integration
    # =============================================================================
    
    @performance_timer("enhanced_speciation_solver")
    def solve_enhanced_speciation(self, totals: Dict[str, float], pH: float, 
                                 temperature_c: float = 25.0, 
                                 activity_model: str = 'auto',
                                 enable_optimization: bool = True) -> EnhancedCalculationResult:
        """
        Enhanced speciation solver with full integration.
        
        This method leverages all specialized components for maximum performance
        while maintaining compatibility with the original engine interface.
        """
        start_time = time.time()
        
        try:
            # Step 1: Input processing
            processed_input = self.process_input(totals, pH, temperature_c)
            
            # Step 2: Weak acid speciation
            speciated_input = self.speciate_weak_acids(
                processed_input, pH, temperature_c
            )
            
            # Step 3: Optimize calculation if enabled
            if enable_optimization:
                optimization_result = self.optimize_calculation(
                    {'input': speciated_input, 'pH': pH, 'temperature': temperature_c},
                    'speciation'
                )
                solver_type = optimization_result.get('solver_type', 'hybrid')
            else:
                solver_type = 'hybrid'
            
            # Step 4: Solve speciation
            speciation_result = self.phreeqc_matched_speciation_solver(
                speciated_input, pH, self.complexes, self.solids,
                activity_model=activity_model, temperature_c=temperature_c
            )
            
            # Step 5: Calculate precipitation
            precipitation_result = self.calculate_precipitation(
                speciation_result['free_ions'],
                speciation_result['activity_coefficients'],
                self.solids
            )
            
            # Step 6: Compile results
            execution_time = time.time() - start_time
            
            result = EnhancedCalculationResult(
                free_ions=speciation_result['free_ions'],
                complex_concentrations=speciation_result['complexes'],
                precipitation_results=precipitation_result,
                mass_balances=speciation_result.get('mass_balances', {}),
                performance_metrics=self.get_performance_stats(),
                execution_time=execution_time,
                memory_usage_mb=self.performance_monitor.get_memory_usage(),
                convergence=speciation_result.get('convergence', True),
                solver_used=solver_type,
                optimization_level='enhanced' if enable_optimization else 'standard'
            )
            
            # Update performance stats
            self.performance_stats['total_calculations'] += 1
            self.performance_stats['total_execution_time'] += execution_time
            self.performance_stats['solver_selections'][solver_type] = \
                self.performance_stats['solver_selections'].get(solver_type, 0) + 1
            self.performance_stats['optimization_levels'][result.optimization_level] = \
                self.performance_stats['optimization_levels'].get(result.optimization_level, 0) + 1
            
            self.calculation_history.append({
                'timestamp': datetime.now().isoformat(),
                'input_size': len(totals),
                'execution_time': execution_time,
                'solver_used': solver_type,
                'optimization_level': result.optimization_level,
                'convergence': result.convergence
            })
            
            return result
            
        except Exception as e:
            logging.error(f"Error in enhanced speciation solver: {e}")
            # Return error result
            return EnhancedCalculationResult(
                free_ions={},
                complex_concentrations={},
                precipitation_results={},
                mass_balances={},
                performance_metrics=self.get_performance_stats(),
                execution_time=time.time() - start_time,
                memory_usage_mb=self.performance_monitor.get_memory_usage(),
                convergence=False,
                solver_used='error',
                optimization_level='error',
                error_count=1
            )


# =============================================================================
# COMPATIBILITY FUNCTIONS - Maintain engine_optimized.py interface
# =============================================================================

@performance_timer("phreeqc_matched_solver")
def phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, 
                                     tol=1e-12, max_iter=100, activity_model='auto', 
                                     balancing_cations=None, balancing_anions=None, 
                                     redox_config=None, temperature_c=25.0):
    """Compatibility function for phreeqc_matched_speciation_solver."""
    return engine.phreeqc_matched_speciation_solver(
        all_species_totals, pH, complexes, solids,
        tol=tol, max_iter=max_iter, activity_model=activity_model,
        balancing_cations=balancing_cations, balancing_anions=balancing_anions,
        redox_config=redox_config, temperature_c=temperature_c
    )


@performance_timer("simple_solver")
def simple_phreeqc_matched_speciation_solver(engine, all_species_totals, pH, complexes, solids, 
                                            tol=1e-12, max_iter=10, temperature_c=25.0, 
                                            activity_model='davies'):
    """Compatibility function for simple_phreeqc_matched_speciation_solver."""
    return engine.simple_phreeqc_matched_speciation_solver(
        all_species_totals, pH, complexes, solids,
        tol=tol, max_iter=max_iter, temperature_c=temperature_c,
        activity_model=activity_model
    )


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    # Example usage
    engine = EnhancedEngine()
    
    # Test data
    test_totals = {
        'Na+': 0.1,
        'Ca++': 0.05,
        'Cl-': 0.15,
        'SO4--': 0.02
    }
    
    # Run enhanced speciation
    result = engine.solve_enhanced_speciation(
        test_totals, pH=7.0, temperature_c=25.0, enable_optimization=True
    )
    
    print(f"Enhanced Engine Test Results:")
    print(f"Execution time: {result.execution_time:.4f} seconds")
    print(f"Solver used: {result.solver_used}")
    print(f"Optimization level: {result.optimization_level}")
    print(f"Convergence: {result.convergence}")
    print(f"Free ions: {len(result.free_ions)} species")
    print(f"Complexes: {len(result.complex_concentrations)} species")
    print(f"Precipitation: {len(result.precipitation_results)} solids") 