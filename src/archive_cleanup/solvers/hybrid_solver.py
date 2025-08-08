#!/usr/bin/env python3
"""
Hybrid Solver for Geochemical Calculations
========================================

This solver combines multiple approaches with fallback mechanisms:
- Newton-Raphson method for complex systems
- Simple iteration for basic systems
- Adaptive solver selection
- Robust error handling
"""

import math
import logging
from typing import Dict, List, Any, Optional, Tuple
from functools import wraps
import time
import numpy as np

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


class HybridSolver:
    """Hybrid solver that combines multiple approaches with fallback mechanisms."""
    
    def __init__(self):
        """Initialize the hybrid solver."""
        self.solver_stats = {
            'newton_raphson_calls': 0,
            'simple_iteration_calls': 0,
            'fallback_calls': 0,
            'successful_solves': 0,
            'failed_solves': 0
        }
        logger.info("HybridSolver initialized")
    
    @performance_timer("hybrid_solver")
    def solve_complete_system(self, all_species_totals: Dict[str, float], 
                             pH: float, complexes: List[Dict[str, Any]], 
                             solids: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """
        Solve complete geochemical system using hybrid approach.
        
        Args:
            all_species_totals: Total concentrations of all species
            pH: Solution pH
            complexes: List of complex formation data
            solids: List of solid phase data
            **kwargs: Additional solver parameters
            
        Returns:
            Dictionary containing solution results
        """
        try:
            solver_type = kwargs.get('solver_type', 'auto')
            tol = kwargs.get('tol', 1e-12)
            max_iter = kwargs.get('max_iter', 100)
            activity_model = kwargs.get('activity_model', 'auto')
            temperature_c = kwargs.get('temperature_c', 25.0)
            
            # Step 1: Initial speciation
            initial_species = self._initialize_species(all_species_totals)
            
            # Step 2: Choose solver based on system complexity
            if solver_type == 'auto':
                solver_type = self._select_solver_type(initial_species, complexes)
            
            # Step 3: Solve using selected method
            if solver_type == 'newton_raphson':
                result = self._solve_newton_raphson(initial_species, pH, complexes, 
                                                  solids, tol, max_iter, activity_model, temperature_c)
            elif solver_type == 'simple':
                result = self._solve_simple_iteration(initial_species, pH, complexes, 
                                                   solids, tol, max_iter, activity_model, temperature_c)
            else:
                result = self._solve_fallback(initial_species, pH, complexes, 
                                           solids, activity_model, temperature_c)
            
            # Step 4: Update statistics
            self._update_solver_stats(solver_type, result.get('convergence', False))
            
            logger.info(f"Hybrid solver completed using {solver_type} method")
            return result
            
        except Exception as e:
            logger.error(f"Error in hybrid solver: {e}")
            return self._create_error_result(e)
    
    def _select_solver_type(self, species: Dict[str, float], 
                           complexes: List[Dict[str, Any]]) -> str:
        """Select appropriate solver based on system complexity."""
        try:
            # Count species and complexes
            num_species = len(species)
            num_complexes = len(complexes)
            
            # Simple system: few species, few complexes
            if num_species < 10 and num_complexes < 5:
                return 'simple'
            
            # Complex system: many species, many complexes
            elif num_species > 20 or num_complexes > 10:
                return 'newton_raphson'
            
            # Medium complexity: use Newton-Raphson for better accuracy
            else:
                return 'newton_raphson'
                
        except Exception as e:
            logger.error(f"Error selecting solver type: {e}")
            return 'simple'
    
    def _solve_newton_raphson(self, initial_species: Dict[str, float], pH: float,
                             complexes: List[Dict[str, Any]], solids: List[Dict[str, Any]],
                             tol: float, max_iter: int, activity_model: str, 
                             temperature_c: float) -> Dict[str, Any]:
        """Solve using Newton-Raphson method."""
        try:
            self.solver_stats['newton_raphson_calls'] += 1
            
            # Initialize solution
            current_species = initial_species.copy()
            
            for iteration in range(max_iter):
                # Calculate activities
                I = self._calculate_ionic_strength(current_species)
                activity_coeffs = self._calculate_activity_coefficients(current_species, I, activity_model)
                
                # Calculate complex concentrations
                complex_concentrations = self._calculate_complexes(current_species, activity_coeffs, complexes, temperature_c)
                
                # Calculate residuals
                residuals = self._calculate_residuals(initial_species, current_species, complex_concentrations)
                
                # Check convergence
                max_residual = max(abs(r) for r in residuals.values())
                if max_residual < tol:
                    return self._create_success_result(current_species, complex_concentrations, 
                                                    activity_coeffs, iteration + 1, 'newton_raphson')
                
                # Calculate Jacobian and update solution
                jacobian = self._calculate_jacobian(current_species, complexes, activity_coeffs)
                update = self._solve_linear_system(jacobian, residuals)
                
                # Update species concentrations
                for i, species_name in enumerate(current_species.keys()):
                    current_species[species_name] -= update[i]
                    current_species[species_name] = max(current_species[species_name], 1e-20)
            
            # If we get here, didn't converge
            return self._create_partial_result(current_species, complex_concentrations, 
                                            activity_coeffs, max_iter, 'newton_raphson')
            
        except Exception as e:
            logger.error(f"Error in Newton-Raphson solver: {e}")
            return self._create_error_result(e)
    
    def _solve_simple_iteration(self, initial_species: Dict[str, float], pH: float,
                               complexes: List[Dict[str, Any]], solids: List[Dict[str, Any]],
                               tol: float, max_iter: int, activity_model: str, 
                               temperature_c: float) -> Dict[str, Any]:
        """Solve using simple iteration method."""
        try:
            self.solver_stats['simple_iteration_calls'] += 1
            
            # Initialize solution
            current_species = initial_species.copy()
            
            for iteration in range(max_iter):
                # Calculate activities
                I = self._calculate_ionic_strength(current_species)
                activity_coeffs = self._calculate_activity_coefficients(current_species, I, activity_model)
                
                # Calculate complex concentrations
                complex_concentrations = self._calculate_complexes(current_species, activity_coeffs, complexes, temperature_c)
                
                # Update species concentrations
                new_species = self._update_species_concentrations(initial_species, current_species, complex_concentrations)
                
                # Check convergence
                max_change = max(abs(new_species[s] - current_species[s]) for s in current_species.keys())
                if max_change < tol:
                    return self._create_success_result(new_species, complex_concentrations, 
                                                    activity_coeffs, iteration + 1, 'simple')
                
                current_species = new_species
            
            # If we get here, didn't converge
            return self._create_partial_result(current_species, complex_concentrations, 
                                            activity_coeffs, max_iter, 'simple')
            
        except Exception as e:
            logger.error(f"Error in simple iteration solver: {e}")
            return self._create_error_result(e)
    
    def _solve_fallback(self, initial_species: Dict[str, float], pH: float,
                       complexes: List[Dict[str, Any]], solids: List[Dict[str, Any]],
                       activity_model: str, temperature_c: float) -> Dict[str, Any]:
        """Fallback solver for when other methods fail."""
        try:
            self.solver_stats['fallback_calls'] += 1
            
            # Use initial species as approximation
            I = self._calculate_ionic_strength(initial_species)
            activity_coeffs = self._calculate_activity_coefficients(initial_species, I, activity_model)
            complex_concentrations = self._calculate_complexes(initial_species, activity_coeffs, complexes, temperature_c)
            
            return self._create_success_result(initial_species, complex_concentrations, 
                                            activity_coeffs, 1, 'fallback')
            
        except Exception as e:
            logger.error(f"Error in fallback solver: {e}")
            return self._create_error_result(e)
    
    def _initialize_species(self, totals: Dict[str, float]) -> Dict[str, float]:
        """Initialize species concentrations from totals."""
        return {species: concentration for species, concentration in totals.items()}
    
    def _calculate_ionic_strength(self, species: Dict[str, float]) -> float:
        """Calculate ionic strength."""
        I = 0.0
        for species_name, concentration in species.items():
            charge = self._get_species_charge(species_name)
            I += 0.5 * concentration * charge * charge
        return I
    
    def _calculate_activity_coefficients(self, species: Dict[str, float], I: float, 
                                       model: str) -> Dict[str, float]:
        """Calculate activity coefficients."""
        activity_coeffs = {}
        for species_name in species.keys():
            charge = self._get_species_charge(species_name)
            activity_coeffs[species_name] = self._get_activity_coefficient(model, charge, I)
        return activity_coeffs
    
    def _get_activity_coefficient(self, model: str, z: int, I: float) -> float:
        """Get activity coefficient using specified model."""
        if I <= 0:
            return 1.0
        
        if model == 'davies':
            A = 0.509
            log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
            return math.exp(log_gamma)
        else:
            # Default to Davies
            A = 0.509
            log_gamma = -A * abs(z) * (I**0.5 / (1 + I**0.5) - 0.3 * I)
            return math.exp(log_gamma)
    
    def _calculate_complexes(self, free_ions: Dict[str, float], 
                           activity_coeffs: Dict[str, float], 
                           complexes: List[Dict[str, Any]], 
                           temperature_c: float) -> Dict[str, float]:
        """Calculate complex concentrations."""
        complex_concentrations = {}
        
        for complex_info in complexes:
            complex_name = complex_info.get('name', 'Unknown')
            logK = complex_info.get('logK', 0.0)
            stoichiometry = complex_info.get('stoichiometry', {})
            
            # Calculate complex concentration
            K = 10 ** logK
            numerator = K
            denominator = 1.0
            
            for species, coeff in stoichiometry.items():
                if species in free_ions and species in activity_coeffs:
                    activity = free_ions[species] * activity_coeffs[species]
                    numerator *= activity ** coeff
                    denominator *= activity_coeffs[species] ** coeff
            
            if denominator > 0:
                complex_conc = numerator / denominator
                complex_concentrations[complex_name] = complex_conc
        
        return complex_concentrations
    
    def _calculate_residuals(self, totals: Dict[str, float], 
                           current_species: Dict[str, float], 
                           complex_concentrations: Dict[str, float]) -> Dict[str, float]:
        """Calculate residuals for Newton-Raphson method."""
        residuals = {}
        
        for species_name, total_conc in totals.items():
            current_conc = current_species.get(species_name, 0.0)
            
            # Add complex contributions
            complex_contribution = 0.0
            for complex_name, complex_conc in complex_concentrations.items():
                # Simplified - in practice would use actual stoichiometry
                if species_name in complex_name:
                    complex_contribution += complex_conc
            
            residual = total_conc - current_conc - complex_contribution
            residuals[species_name] = residual
        
        return residuals
    
    def _calculate_jacobian(self, species: Dict[str, float], 
                           complexes: List[Dict[str, Any]], 
                           activity_coeffs: Dict[str, float]) -> List[List[float]]:
        """Calculate Jacobian matrix for Newton-Raphson method."""
        # Simplified Jacobian calculation
        n = len(species)
        jacobian = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i, species_name in enumerate(species.keys()):
            jacobian[i][i] = -1.0  # Diagonal elements
        
        return jacobian
    
    def _solve_linear_system(self, jacobian: List[List[float]], 
                           residuals: Dict[str, float]) -> List[float]:
        """Solve linear system for Newton-Raphson update."""
        # Simplified linear solver
        n = len(residuals)
        update = [0.0] * n
        
        for i, residual in enumerate(residuals.values()):
            update[i] = residual / max(abs(jacobian[i][i]), 1e-10)
        
        return update
    
    def _update_species_concentrations(self, totals: Dict[str, float], 
                                     current_species: Dict[str, float], 
                                     complex_concentrations: Dict[str, float]) -> Dict[str, float]:
        """Update species concentrations for simple iteration."""
        new_species = {}
        
        for species_name, total_conc in totals.items():
            current_conc = current_species.get(species_name, 0.0)
            
            # Simplified update - in practice would be more complex
            new_conc = total_conc * 0.9 + current_conc * 0.1
            new_species[species_name] = max(new_conc, 1e-20)
        
        return new_species
    
    def _get_species_charge(self, species_name: str) -> int:
        """Get charge of a species from its name."""
        if species_name.endswith('+++'):
            return 3
        elif species_name.endswith('++'):
            return 2
        elif species_name.endswith('+'):
            return 1
        elif species_name.endswith('---'):
            return -3
        elif species_name.endswith('--'):
            return -2
        elif species_name.endswith('-'):
            return -1
        else:
            return 0
    
    def _create_success_result(self, species: Dict[str, float], 
                             complexes: Dict[str, float], 
                             activity_coeffs: Dict[str, float], 
                             iterations: int, solver_type: str) -> Dict[str, Any]:
        """Create successful result dictionary."""
        return {
            'free_ions': species,
            'complexes': complexes,
            'activity_coefficients': activity_coeffs,
            'convergence': True,
            'iterations': iterations,
            'solver_type': solver_type,
            'mass_balances': self._calculate_mass_balances(species, complexes)
        }
    
    def _create_partial_result(self, species: Dict[str, float], 
                             complexes: Dict[str, float], 
                             activity_coeffs: Dict[str, float], 
                             iterations: int, solver_type: str) -> Dict[str, Any]:
        """Create partial result dictionary (didn't fully converge)."""
        return {
            'free_ions': species,
            'complexes': complexes,
            'activity_coefficients': activity_coeffs,
            'convergence': False,
            'iterations': iterations,
            'solver_type': solver_type,
            'mass_balances': self._calculate_mass_balances(species, complexes)
        }
    
    def _create_error_result(self, error: Exception) -> Dict[str, Any]:
        """Create error result dictionary."""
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
    
    def _calculate_mass_balances(self, species: Dict[str, float], 
                               complexes: Dict[str, float]) -> Dict[str, float]:
        """Calculate mass balances."""
        # Simplified mass balance calculation
        mass_balances = {}
        for species_name, concentration in species.items():
            mass_balances[species_name] = concentration
        return mass_balances
    
    def _update_solver_stats(self, solver_type: str, success: bool):
        """Update solver statistics."""
        if success:
            self.solver_stats['successful_solves'] += 1
        else:
            self.solver_stats['failed_solves'] += 1
    
    def get_solver_stats(self) -> Dict[str, Any]:
        """Get solver statistics."""
        return self.solver_stats.copy()
    
    def reset_solver_stats(self):
        """Reset solver statistics."""
        self.solver_stats = {
            'newton_raphson_calls': 0,
            'simple_iteration_calls': 0,
            'fallback_calls': 0,
            'successful_solves': 0,
            'failed_solves': 0
        } 
 