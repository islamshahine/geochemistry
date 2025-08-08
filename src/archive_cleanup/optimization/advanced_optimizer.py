#!/usr/bin/env python3
"""
Advanced Optimizer for Geochemical Calculations
============================================

This optimizer provides:
- Intelligent caching for repeated calculations
- Parallel processing for complex systems
- Adaptive solver selection
- Performance monitoring and optimization
"""

import math
import logging
import time
import hashlib
import json
from typing import Dict, List, Any, Optional, Tuple
from functools import wraps, lru_cache
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading

logger = logging.getLogger(__name__)


def performance_timer(func_name: str):
    """Performance timer decorator."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.debug(f"{func_name} executed in {execution_time:.4f} seconds")
            return result
        return wrapper
    return decorator


class AdvancedOptimizer:
    """Advanced optimizer with caching, parallel processing, and adaptive selection."""
    
    def __init__(self, cache_size: int = 1000, enable_parallel: bool = True, 
                 max_workers: int = 4):
        """Initialize the advanced optimizer."""
        self.cache_size = cache_size
        self.enable_parallel = enable_parallel
        self.max_workers = max_workers
        
        # Cache for storing calculation results
        self._cache = {}
        self._cache_lock = threading.Lock()
        
        # Performance tracking
        self.performance_metrics = {
            'cache_hits': 0,
            'cache_misses': 0,
            'parallel_executions': 0,
            'total_calculations': 0,
            'average_execution_time': 0.0,
            'total_execution_time': 0.0
        }
        
        # Configuration
        self.config = {
            'enable_caching': True,
            'cache_size': cache_size,
            'enable_parallel': enable_parallel,
            'max_workers': max_workers,
            'adaptive_solver_selection': True,
            'performance_monitoring': True
        }
        
        logger.info("AdvancedOptimizer initialized")
    
    @performance_timer("optimize_speciation_calculation")
    def optimize_speciation_calculation(self, input_data: Dict[str, Any], 
                                      engine) -> Dict[str, Any]:
        """
        Optimize speciation calculation using advanced techniques.
        
        Args:
            input_data: Input data for calculation
            engine: Engine instance to use for calculations
            
        Returns:
            Optimized calculation result
        """
        try:
            # Generate cache key
            cache_key = self._generate_cache_key(input_data)
            
            # Check cache first
            if self.config['enable_caching']:
                cached_result = self._get_from_cache(cache_key)
                if cached_result is not None:
                    self.performance_metrics['cache_hits'] += 1
                    logger.info("Cache hit - returning cached result")
                    return cached_result
            
            self.performance_metrics['cache_misses'] += 1
            
            # Determine optimal solver
            solver_type = self._select_optimal_solver(input_data)
            
            # Execute calculation
            start_time = time.time()
            
            if self.config['enable_parallel'] and self._should_use_parallel(input_data):
                result = self._execute_parallel_calculation(input_data, engine, solver_type)
            else:
                result = self._execute_sequential_calculation(input_data, engine, solver_type)
            
            execution_time = time.time() - start_time
            
            # Update performance metrics
            self._update_performance_metrics(execution_time)
            
            # Cache result
            if self.config['enable_caching']:
                self._add_to_cache(cache_key, result)
            
            # Add optimization metadata
            result['optimization_metadata'] = {
                'solver_type': solver_type,
                'execution_time': execution_time,
                'cache_used': False,  # Will be True for cache hits
                'parallel_execution': self.config['enable_parallel'] and self._should_use_parallel(input_data)
            }
            
            logger.info(f"Optimized calculation completed in {execution_time:.4f} seconds")
            return result
            
        except Exception as e:
            logger.error(f"Error in optimized calculation: {e}")
            return self._create_error_result(e)
    
    def _generate_cache_key(self, input_data: Dict[str, Any]) -> str:
        """Generate cache key from input data."""
        try:
            # Create a stable representation of input data
            stable_data = json.dumps(input_data, sort_keys=True, default=str)
            return hashlib.md5(stable_data.encode()).hexdigest()
        except Exception as e:
            logger.error(f"Error generating cache key: {e}")
            return str(time.time())
    
    def _get_from_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get result from cache."""
        with self._cache_lock:
            return self._cache.get(cache_key)
    
    def _add_to_cache(self, cache_key: str, result: Dict[str, Any]):
        """Add result to cache."""
        with self._cache_lock:
            # Implement LRU cache behavior
            if len(self._cache) >= self.config['cache_size']:
                # Remove oldest entry (simplified LRU)
                oldest_key = next(iter(self._cache))
                del self._cache[oldest_key]
            
            self._cache[cache_key] = result
    
    def _select_optimal_solver(self, input_data: Dict[str, Any]) -> str:
        """Select optimal solver based on input characteristics."""
        try:
            # Analyze input complexity
            input_size = len(input_data.get('input', {}))
            has_complexes = len(input_data.get('complexes', [])) > 0
            has_solids = len(input_data.get('solids', [])) > 0
            
            # Simple system
            if input_size < 10 and not has_complexes and not has_solids:
                return 'simple'
            
            # Complex system
            elif input_size > 20 or has_complexes or has_solids:
                return 'newton_raphson'
            
            # Medium complexity
            else:
                return 'hybrid'
                
        except Exception as e:
            logger.error(f"Error selecting optimal solver: {e}")
            return 'simple'
    
    def _should_use_parallel(self, input_data: Dict[str, Any]) -> bool:
        """Determine if parallel processing should be used."""
        try:
            input_size = len(input_data.get('input', {}))
            return input_size > 10 and self.config['enable_parallel']
        except Exception as e:
            logger.error(f"Error determining parallel processing: {e}")
            return False
    
    def _execute_parallel_calculation(self, input_data: Dict[str, Any], 
                                    engine, solver_type: str) -> Dict[str, Any]:
        """Execute calculation using parallel processing."""
        try:
            self.performance_metrics['parallel_executions'] += 1
            
            # Split calculation into chunks for parallel processing
            chunks = self._split_calculation_chunks(input_data)
            
            with ThreadPoolExecutor(max_workers=self.config['max_workers']) as executor:
                # Submit tasks
                future_to_chunk = {
                    executor.submit(self._process_calculation_chunk, chunk, engine, solver_type): chunk
                    for chunk in chunks
                }
                
                # Collect results
                results = []
                for future in future_to_chunk:
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        logger.error(f"Error in parallel calculation: {e}")
                        results.append(self._create_error_result(e))
                
                # Combine results
                return self._combine_parallel_results(results)
                
        except Exception as e:
            logger.error(f"Error in parallel calculation: {e}")
            return self._execute_sequential_calculation(input_data, engine, solver_type)
    
    def _execute_sequential_calculation(self, input_data: Dict[str, Any], 
                                      engine, solver_type: str) -> Dict[str, Any]:
        """Execute calculation sequentially."""
        try:
            # Extract calculation parameters
            totals = input_data.get('input', {})
            pH = input_data.get('pH', 7.0)
            temperature_c = input_data.get('temperature', 25.0)
            
            # Execute calculation using engine
            if hasattr(engine, 'phreeqc_matched_speciation_solver'):
                result = engine.phreeqc_matched_speciation_solver(
                    totals, pH, engine.complexes, engine.solids,
                    solver_type=solver_type, temperature_c=temperature_c
                )
            else:
                # Fallback to basic calculation
                result = self._basic_calculation(totals, pH, temperature_c)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in sequential calculation: {e}")
            return self._create_error_result(e)
    
    def _split_calculation_chunks(self, input_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Split calculation into chunks for parallel processing."""
        try:
            totals = input_data.get('input', {})
            species_list = list(totals.keys())
            
            # Split into chunks
            chunk_size = max(1, len(species_list) // self.config['max_workers'])
            chunks = []
            
            for i in range(0, len(species_list), chunk_size):
                chunk_species = species_list[i:i + chunk_size]
                chunk_totals = {species: totals[species] for species in chunk_species}
                
                chunk_data = input_data.copy()
                chunk_data['input'] = chunk_totals
                chunks.append(chunk_data)
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error splitting calculation chunks: {e}")
            return [input_data]
    
    def _process_calculation_chunk(self, chunk_data: Dict[str, Any], 
                                 engine, solver_type: str) -> Dict[str, Any]:
        """Process a single calculation chunk."""
        try:
            return self._execute_sequential_calculation(chunk_data, engine, solver_type)
        except Exception as e:
            logger.error(f"Error processing calculation chunk: {e}")
            return self._create_error_result(e)
    
    def _combine_parallel_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Combine results from parallel calculations."""
        try:
            combined_result = {
                'free_ions': {},
                'complexes': {},
                'activity_coefficients': {},
                'convergence': True,
                'iterations': 0,
                'solver_type': 'parallel',
                'mass_balances': {}
            }
            
            for result in results:
                if result.get('convergence', False):
                    # Combine free ions
                    combined_result['free_ions'].update(result.get('free_ions', {}))
                    
                    # Combine complexes
                    combined_result['complexes'].update(result.get('complexes', {}))
                    
                    # Combine activity coefficients
                    combined_result['activity_coefficients'].update(result.get('activity_coefficients', {}))
                    
                    # Combine mass balances
                    combined_result['mass_balances'].update(result.get('mass_balances', {}))
                else:
                    combined_result['convergence'] = False
            
            return combined_result
            
        except Exception as e:
            logger.error(f"Error combining parallel results: {e}")
            return self._create_error_result(e)
    
    def _basic_calculation(self, totals: Dict[str, float], pH: float, 
                          temperature_c: float) -> Dict[str, Any]:
        """Basic calculation fallback."""
        try:
            # Simplified calculation
            result = {
                'free_ions': totals.copy(),
                'complexes': {},
                'activity_coefficients': {species: 1.0 for species in totals.keys()},
                'convergence': True,
                'iterations': 1,
                'solver_type': 'basic',
                'mass_balances': totals.copy()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in basic calculation: {e}")
            return self._create_error_result(e)
    
    def _update_performance_metrics(self, execution_time: float):
        """Update performance metrics."""
        self.performance_metrics['total_calculations'] += 1
        self.performance_metrics['total_execution_time'] += execution_time
        
        if self.performance_metrics['total_calculations'] > 0:
            self.performance_metrics['average_execution_time'] = (
                self.performance_metrics['total_execution_time'] / 
                self.performance_metrics['total_calculations']
            )
    
    def _create_error_result(self, error: Exception) -> Dict[str, Any]:
        """Create error result."""
        return {
            'free_ions': {},
            'complexes': {},
            'activity_coefficients': {},
            'convergence': False,
            'iterations': 0,
            'solver_type': 'error',
            'error': str(error),
            'mass_balances': {}
        }
    
    def set_optimization_config(self, config: Dict[str, Any]):
        """Set optimization configuration."""
        self.config.update(config)
        logger.info(f"Optimization config updated: {config}")
    
    def get_optimization_config(self) -> Dict[str, Any]:
        """Get current optimization configuration."""
        return self.config.copy()
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        return self.performance_metrics.copy()
    
    def clear_cache(self):
        """Clear the calculation cache."""
        with self._cache_lock:
            self._cache.clear()
        logger.info("Calculation cache cleared")
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Get cache information."""
        with self._cache_lock:
            return {
                'cache_size': len(self._cache),
                'max_cache_size': self.config['cache_size'],
                'cache_hits': self.performance_metrics['cache_hits'],
                'cache_misses': self.performance_metrics['cache_misses'],
                'cache_hit_rate': (
                    self.performance_metrics['cache_hits'] / 
                    max(1, self.performance_metrics['cache_hits'] + self.performance_metrics['cache_misses'])
                )
            }
    
    def reset_performance_metrics(self):
        """Reset performance metrics."""
        self.performance_metrics = {
            'cache_hits': 0,
            'cache_misses': 0,
            'parallel_executions': 0,
            'total_calculations': 0,
            'average_execution_time': 0.0,
            'total_execution_time': 0.0
        }
        logger.info("Performance metrics reset") 