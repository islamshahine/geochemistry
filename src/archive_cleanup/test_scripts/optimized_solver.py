#!/usr/bin/env python3
"""
Optimized Solver for Enhanced Geochemical Engine
===============================================

This module provides optimized versions of the speciation solvers with:
- Performance monitoring and profiling
- Caching mechanisms for expensive calculations
- Vectorized operations where possible
- Adaptive tolerance and iteration limits
- Parallel processing for independent calculations
"""

import sys
import os
# Add the parent directory (src) to sys.path so we can import from enhanced_geochemical_engine
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import time
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Callable
from functools import lru_cache
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

from .performance_monitor import performance_monitor, performance_timer, SolverProfiler
from .engine import Engine, phreeqc_matched_speciation_solver, simple_phreeqc_matched_speciation_solver

logger = logging.getLogger(__name__)


class OptimizedSolver:
    """Optimized solver with performance monitoring and caching."""
    
    def __init__(self, engine: Optional[Engine] = None):
        self.engine = engine or Engine()
        self.profiler = SolverProfiler()
        
        # Caching for expensive calculations
        self._activity_cache = {}
        self._complex_cache = {}
        self._ionic_strength_cache = {}
        self._cache_lock = threading.Lock()
        
        # Performance settings
        self.max_iterations = 100
        self.tolerance = 1e-12
        self.adaptive_tolerance = True
        self.enable_caching = True
        self.enable_parallel = True
        self.max_workers = 4
        
        # Convergence tracking
        self.convergence_history = []
        self.iteration_times = []
        
        # Initialize performance monitoring
        performance_monitor.start_monitoring()
    
    def clear_caches(self):
        """Clear all caches to free memory."""
        with self._cache_lock:
            self._activity_cache.clear()
            self._complex_cache.clear()
            self._ionic_strength_cache.clear()
    
    @lru_cache(maxsize=1024)
    def _cached_activity_coefficient(self, model: str, charge: int, ionic_strength: float, 
                                   temperature: float) -> float:
        """Cached version of activity coefficient calculation."""
        cache_key = (model, charge, round(ionic_strength, 6), round(temperature, 1))
        
        with self._cache_lock:
            if cache_key in self._activity_cache:
                return self._activity_cache[cache_key]
        
        result = self.engine.get_activity_coefficient(model, charge, ionic_strength, 
                                                     temperature=temperature)
        
        with self._cache_lock:
            self._activity_cache[cache_key] = result
        
        return result
    
    def solve(self, totals: Dict[str, float], pH: float, temperature_c: float = 25.0) -> Dict[str, Any]:
        """
        Main solve method that matches the expected interface.
        
        Args:
            totals: Dictionary of total concentrations
            pH: pH value
            temperature_c: Temperature in Celsius
            
        Returns:
            Dictionary with speciation results
        """
        # Get complexes and solids from engine
        complexes = self.engine.complexes
        solids = self.engine.solids
        
        # Use the optimized speciation solver
        result = self.solve_speciation_optimized(totals, pH, complexes, solids, 
                                               activity_model='auto', temperature_c=temperature_c)
        
        # Return in the expected format
        return {
            'free_ions': result.get('free_ions', {}),
            'complexes': result.get('complexes', {}),
            'precipitated': result.get('precipitated', {}),
            'mass_balances': result.get('mass_balances', {}),
            'hydroxide_species_report': result.get('hydroxide_species_report', {}),
            'current_pH': result.get('current_pH', pH),
            'final_pH': result.get('current_pH', pH),  # Added for compatibility
            'diagnostics': result.get('diagnostics', {}),
            'iap_dict': result.get('iap_dict', {}),
            'performance_metrics': result.get('performance_metrics', {}),
            'activity_coefficients': result.get('activity_coefficients', {})  # Added missing activity coefficients
        }
    
    @performance_timer("optimized_speciation_solver")
    def solve_speciation_optimized(self, totals: Dict[str, float], pH: float, 
                                 complexes: List[Dict], solids: List[Dict] = None,
                                 activity_model: str = 'auto', 
                                 temperature_c: float = 25.0) -> Dict[str, Any]:
        """
        Optimized speciation solver with performance monitoring.
        
        Args:
            totals: Dictionary of total concentrations
            pH: pH value
            complexes: List of complex definitions
            solids: List of solid definitions
            activity_model: Activity coefficient model
            temperature_c: Temperature in Celsius
            
        Returns:
            Dictionary with speciation results and performance metrics
        """
        start_time = time.time()
        self.profiler.start_profiling()
        
        try:
            # Use hybrid approach: try fast solver first, fall back to accurate solver
            result = self._hybrid_solve(totals, pH, complexes, solids, activity_model, temperature_c)
            
            # Add performance metrics
            end_time = time.time()
            result['performance_metrics'] = {
                'total_time': end_time - start_time,
                'profiler_data': self.profiler.stop_profiling(),
                'cache_hits': len(self._activity_cache),
                'convergence_history': self.convergence_history,
                'iteration_times': self.iteration_times
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in optimized solver: {e}")
            raise
    
    def _hybrid_solve(self, totals: Dict[str, float], pH: float, complexes: List[Dict], 
                     solids: List[Dict], activity_model: str, temperature_c: float) -> Dict[str, Any]:
        """Hybrid solver that tries fast solver first, then falls back to accurate solver."""
        
        # Try fast solver first (with relaxed tolerance)
        try:
            fast_result = self._fast_solver(totals, pH, complexes, solids, activity_model, temperature_c)
            if fast_result.get('success', False):
                return fast_result
        except Exception as e:
            logger.warning(f"Fast solver failed: {e}")
        
        # Fall back to accurate solver
        logger.info("Falling back to accurate solver")
        return self._accurate_solver(totals, pH, complexes, solids, activity_model, temperature_c)
    
    @performance_timer("fast_solver")
    def _fast_solver(self, totals: Dict[str, float], pH: float, complexes: List[Dict], 
                    solids: List[Dict], activity_model: str, temperature_c: float) -> Dict[str, Any]:
        """Fast solver with relaxed tolerance and simplified calculations."""
        
        # Use relaxed tolerance for speed
        fast_tolerance = max(self.tolerance * 100, 1e-6)
        fast_max_iter = min(self.max_iterations, 20)
        
        # Use the provided activity_model (including 'auto') for proper activity calculations
        # Speed optimization comes from relaxed tolerance and fewer iterations, not activity model simplification
        
        # Use the existing solver with fast parameters
        result_tuple = phreeqc_matched_speciation_solver(
            self.engine, totals, pH, complexes, solids,
            tol=fast_tolerance, max_iter=fast_max_iter,
            activity_model=activity_model, temperature_c=temperature_c
        )
        
        # Convert tuple result to dictionary format
        if len(result_tuple) >= 8:
            free_ions, complexes_final, precipitated, mass_balances, hydroxide_species_report, current_pH, diagnostics, iap_dict, execution_time = result_tuple
            
            # Calculate activity coefficients for the final results
            I = self.engine.calculate_ionic_strength(free_ions)
            activity_coeffs = self.engine.calculate_activity_coefficients(free_ions, current_pH, activity_model, complexes)
            
            result = {
                'success': diagnostics.get('success', False),
                'free_ions': free_ions,
                'complexes': complexes_final,
                'precipitated': precipitated,
                'mass_balances': mass_balances,
                'hydroxide_species_report': hydroxide_species_report,
                'current_pH': current_pH,
                'diagnostics': diagnostics,
                'iap_dict': iap_dict,
                'execution_time': execution_time,
                'residual_norm': diagnostics.get('final_residual_norm', float('inf')),
                'activity_coefficients': activity_coeffs  # Added activity coefficients
            }
            
            # Check if result is acceptable
            if result['success']:
                residual_norm = result['residual_norm']
                if residual_norm < fast_tolerance * 10:  # Accept if residual is reasonable
                    result['solver_type'] = 'fast'
                    return result
        
        return {'success': False, 'message': 'Fast solver failed to converge'}
    
    @performance_timer("accurate_solver")
    def _accurate_solver(self, totals: Dict[str, float], pH: float, complexes: List[Dict], 
                        solids: List[Dict], activity_model: str, temperature_c: float) -> Dict[str, Any]:
        """Accurate solver with full precision."""
        
        # Use the improved solver for accuracy
        result = improved_speciation_solver(
            self.engine, totals, pH, complexes, solids,
            activity_model=activity_model, max_iter=self.max_iterations,
            tol=self.tolerance
        )
        
        # The improved solver returns a dictionary, so we can add solver_type directly
        result['solver_type'] = 'accurate'
        return result
    
    @performance_timer("vectorized_activity_calculation")
    def _vectorized_activity_calculation(self, species: Dict[str, float], 
                                       ionic_strength: float, model: str, 
                                       temperature: float) -> Dict[str, float]:
        """Vectorized activity coefficient calculation for better performance."""
        
        if not species:
            return {}
        
        # Prepare vectors for vectorized calculation
        species_names = list(species.keys())
        charges = np.array([self.engine._get_species_charge(name) or 0 for name in species_names])
        
        # Vectorized activity coefficient calculation
        activities = {}
        for i, (name, charge) in enumerate(zip(species_names, charges)):
            if self.enable_caching:
                activities[name] = self._cached_activity_coefficient(
                    model, charge, ionic_strength, temperature
                )
            else:
                activities[name] = self.engine.get_activity_coefficient(
                    model, charge, ionic_strength, temperature=temperature
                )
        
        return activities
    
    @performance_timer("parallel_complex_calculation")
    def _parallel_complex_calculation(self, free_ions: Dict[str, float], 
                                    activities: Dict[str, float], 
                                    complexes: List[Dict]) -> Dict[str, float]:
        """Parallel complex calculation for independent complexes."""
        
        if not self.enable_parallel or len(complexes) < 4:
            # Use sequential calculation for small number of complexes
            return self.engine.calculate_all_complexes(free_ions, activities, complexes)
        
        # Group complexes by independence (no shared reactants)
        independent_groups = self._group_independent_complexes(complexes)
        
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit tasks for each independent group
            future_to_group = {
                executor.submit(self._calculate_complex_group, free_ions, activities, group): group
                for group in independent_groups
            }
            
            # Collect results
            for future in as_completed(future_to_group):
                try:
                    group_results = future.result()
                    results.update(group_results)
                except Exception as e:
                    logger.error(f"Error in parallel complex calculation: {e}")
        
        return results
    
    def _group_independent_complexes(self, complexes: List[Dict]) -> List[List[Dict]]:
        """Group complexes that can be calculated independently."""
        
        if len(complexes) <= 1:
            return [complexes]
        
        # Simple grouping: complexes with different reactants can be calculated in parallel
        groups = []
        used_reactants = set()
        
        for complex_info in complexes:
            if 'reactants' not in complex_info:
                continue
            
            reactants = set(complex_info['reactants'].keys())
            
            # Check if this complex shares reactants with any existing group
            added_to_group = False
            for group in groups:
                group_reactants = set()
                for c in group:
                    if 'reactants' in c:
                        group_reactants.update(c['reactants'].keys())
                
                if not reactants.intersection(group_reactants):
                    group.append(complex_info)
                    added_to_group = True
                    break
            
            if not added_to_group:
                groups.append([complex_info])
        
        return groups
    
    def _calculate_complex_group(self, free_ions: Dict[str, float], 
                               activities: Dict[str, float], 
                               complexes: List[Dict]) -> Dict[str, float]:
        """Calculate complexes for a single group."""
        return self.engine.calculate_all_complexes(free_ions, activities, complexes)
    
    @performance_timer("adaptive_tolerance_adjustment")
    def _adjust_tolerance(self, iteration: int, residual_norm: float, 
                         convergence_history: List[float]) -> float:
        """Adaptively adjust tolerance based on convergence behavior."""
        
        if not self.adaptive_tolerance:
            return self.tolerance
        
        # If convergence is slow, relax tolerance
        if iteration > 10 and len(convergence_history) > 5:
            recent_improvement = abs(convergence_history[-1] - convergence_history[-5])
            if recent_improvement < 1e-8:
                return min(self.tolerance * 10, 1e-6)
        
        # If convergence is fast, tighten tolerance
        if iteration < 5 and residual_norm < 1e-8:
            return self.tolerance / 10
        
        return self.tolerance
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get a summary of solver performance."""
        return performance_monitor.get_performance_summary()
    
    def optimize_parameters(self, problem_size: int, complexity: str = 'medium') -> Dict[str, Any]:
        """Optimize solver parameters based on problem characteristics."""
        
        recommendations = {
            'max_iterations': self.max_iterations,
            'tolerance': self.tolerance,
            'enable_caching': self.enable_caching,
            'enable_parallel': self.enable_parallel,
            'max_workers': self.max_workers
        }
        
        # Adjust based on problem size
        if problem_size < 10:
            recommendations.update({
                'enable_parallel': False,
                'max_iterations': 50,
                'tolerance': 1e-10
            })
        elif problem_size > 50:
            recommendations.update({
                'enable_parallel': True,
                'max_workers': min(8, problem_size // 10),
                'max_iterations': 200,
                'tolerance': 1e-8
            })
        
        # Adjust based on complexity
        if complexity == 'simple':
            recommendations['tolerance'] = 1e-6
            recommendations['max_iterations'] = 30
        elif complexity == 'complex':
            recommendations['tolerance'] = 1e-14
            recommendations['max_iterations'] = 300
        
        return recommendations
    
    def apply_optimization_parameters(self, params: Dict[str, Any]):
        """Apply optimization parameters to the solver."""
        for key, value in params.items():
            if hasattr(self, key):
                setattr(self, key, value)
                logger.info(f"Applied optimization parameter: {key} = {value}")


class CachedEngine(Engine):
    """Engine with caching for expensive calculations."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache = {}
        self._cache_stats = {'hits': 0, 'misses': 0}
    
    @lru_cache(maxsize=1024)
    def get_activity_coefficient_cached(self, model: str, z: int, I: float, **kwargs) -> float:
        """Cached version of activity coefficient calculation."""
        return self.get_activity_coefficient(model, z, I, **kwargs)
    
    @lru_cache(maxsize=512)
    def calculate_ionic_strength_cached(self, species_tuple: tuple) -> float:
        """Cached version of ionic strength calculation."""
        species = dict(species_tuple)
        return self.calculate_ionic_strength(species)
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        return self._cache_stats.copy()


# Convenience function for quick optimization
def optimize_solver_performance(engine: Engine, problem_data: Dict[str, Any]) -> OptimizedSolver:
    """Create an optimized solver with parameters tuned for the specific problem."""
    
    solver = OptimizedSolver(engine)
    
    # Analyze problem characteristics
    problem_size = len(problem_data.get('totals', {}))
    complexity = 'medium'  # Could be determined by analyzing complexes and solids
    
    # Get optimization recommendations
    recommendations = solver.optimize_parameters(problem_size, complexity)
    
    # Apply recommendations
    solver.apply_optimization_parameters(recommendations)
    
    return solver


# Performance comparison function
@performance_timer("performance_comparison")
def compare_solver_performance(problem_data: Dict[str, Any], 
                             num_runs: int = 5) -> Dict[str, Any]:
    """Compare performance of different solvers."""
    
    results = {
        'optimized_solver': [],
        'standard_solver': [],
        'fast_solver': []
    }
    
    # Test optimized solver
    engine = Engine()
    optimized_solver = OptimizedSolver(engine)
    
    for i in range(num_runs):
        start_time = time.time()
        result = optimized_solver.solve_speciation_optimized(**problem_data)
        end_time = time.time()
        
        results['optimized_solver'].append({
            'time': end_time - start_time,
            'success': result.get('success', False),
            'iterations': result.get('iterations', 0)
        })
    
    # Test standard solver
    for i in range(num_runs):
        start_time = time.time()
        result = improved_speciation_solver(engine, **problem_data)
        end_time = time.time()
        
        results['standard_solver'].append({
            'time': end_time - start_time,
            'success': result.get('success', False),
            'iterations': result.get('iterations', 0)
        })
    
    # Calculate statistics
    stats = {}
    for solver_name, times in results.items():
        if times:
            stats[solver_name] = {
                'mean_time': np.mean([t['time'] for t in times]),
                'std_time': np.std([t['time'] for t in times]),
                'success_rate': sum(1 for t in times if t['success']) / len(times),
                'mean_iterations': np.mean([t['iterations'] for t in times])
            }
    
    return stats 