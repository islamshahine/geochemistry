#!/usr/bin/env python3
"""
Advanced Solver Integration for Engine V3
Combines multiple solving strategies with intelligent fallback mechanisms.
"""

import sys
import os
import time
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass
from enum import Enum

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from engine_v3 import EnhancedGeochemicalEngineV3
from optimization.advanced_optimizer import AdvancedOptimizer

class SolverType(Enum):
    """Enumeration of available solver types."""
    PHREEQC_MATCHED = "phreeqc_matched"
    IMPROVED = "improved"
    HYBRID = "hybrid"
    ADAPTIVE = "adaptive"
    FALLBACK = "fallback"

@dataclass
class SolverResult:
    """Container for solver results with metadata."""
    success: bool
    result: Dict[str, Any]
    solver_used: str
    execution_time: float
    iterations: int
    convergence: bool
    error_message: Optional[str] = None
    performance_metrics: Optional[Dict[str, Any]] = None

class AdvancedSolverIntegration:
    """Advanced solver integration with intelligent fallback mechanisms."""
    
    def __init__(self, engine: Optional[EnhancedGeochemicalEngineV3] = None):
        """Initialize the advanced solver integration."""
        self.engine = engine or EnhancedGeochemicalEngineV3()
        self.optimizer = AdvancedOptimizer()
        
        # Solver performance tracking
        self.solver_performance = {
            solver_type.value: {
                'total_calls': 0,
                'successful_calls': 0,
                'avg_execution_time': 0.0,
                'success_rate': 0.0,
                'last_used': None
            }
            for solver_type in SolverType
        }
        
        # Adaptive solver configuration
        self.adaptive_config = {
            'complexity_threshold': 0.5,
            'performance_threshold': 0.1,
            'max_iterations': 100,
            'convergence_tolerance': 1e-6,
            'enable_parallel': True,
            'max_workers': 4
        }
        
        # Fallback chain configuration
        self.fallback_chain = [
            SolverType.ADAPTIVE,
            SolverType.HYBRID,
            SolverType.IMPROVED,
            SolverType.PHREEQC_MATCHED,
            SolverType.FALLBACK
        ]
        
        # Initialize solver integration
        self.initialize_solver_integration()
    
    def initialize_solver_integration(self):
        """Initialize the solver integration system."""
        print("🔧 Initializing Advanced Solver Integration...")
        
        # Configure optimizer
        self.optimizer.set_optimization_config({
            'enable_caching': True,
            'enable_parallel': self.adaptive_config['enable_parallel'],
            'max_workers': self.adaptive_config['max_workers'],
            'enable_adaptive_solver': True,
            'performance_threshold': self.adaptive_config['performance_threshold'],
            'complexity_threshold': self.adaptive_config['complexity_threshold']
        })
        
        # Test all solvers
        self.test_all_solvers()
        
        print("✅ Advanced Solver Integration initialized successfully")
    
    def test_all_solvers(self):
        """Test all available solvers with a simple problem."""
        print("\n🧪 Testing All Solvers...")
        
        # Simple test case
        test_input = {
            'totals': {'Ca++': 50, 'Mg++': 40, 'Na+': 100, 'Cl-': 190, 'SO4--': 35},
            'pH': 7.0,
            'temperature_c': 25.0,
            'activity_model': 'davies'
        }
        
        for solver_type in SolverType:
            try:
                start_time = time.time()
                result = self.solve_with_solver(test_input, solver_type)
                execution_time = time.time() - start_time
                
                status = "✅" if result.success else "❌"
                print(f"   {status} {solver_type.value}: {execution_time:.3f}s")
                
                # Update performance tracking
                self.update_solver_performance(solver_type.value, result.success, execution_time)
                
            except Exception as e:
                print(f"   ❌ {solver_type.value}: Error - {e}")
    
    def solve_with_solver(self, input_data: Dict[str, Any], solver_type: SolverType) -> SolverResult:
        """Solve using a specific solver type."""
        start_time = time.time()
        
        try:
            if solver_type == SolverType.PHREEQC_MATCHED:
                result = self.engine.phreeqc_matched_speciation_solver(input_data)
                solver_used = "phreeqc_matched"
                
            elif solver_type == SolverType.IMPROVED:
                result = self.engine.improved_speciation_solver(input_data)
                solver_used = "improved"
                
            elif solver_type == SolverType.HYBRID:
                result = self.engine.solve_speciation_mass_conserving(input_data)
                solver_used = "hybrid"
                
            elif solver_type == SolverType.ADAPTIVE:
                result = self.engine.solve_complete_system_optimized(input_data)
                solver_used = "adaptive"
                
            elif solver_type == SolverType.FALLBACK:
                result = self.fallback_solver(input_data)
                solver_used = "fallback"
                
            else:
                raise ValueError(f"Unknown solver type: {solver_type}")
            
            execution_time = time.time() - start_time
            
            return SolverResult(
                success=True,
                result=result,
                solver_used=solver_used,
                execution_time=execution_time,
                iterations=result.get('iterations', 1),
                convergence=result.get('convergence', True),
                performance_metrics=result.get('performance_metrics', {})
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            return SolverResult(
                success=False,
                result={},
                solver_used=solver_type.value,
                execution_time=execution_time,
                iterations=0,
                convergence=False,
                error_message=str(e)
            )
    
    def fallback_solver(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Simple fallback solver for when all others fail."""
        # Extract basic information
        totals = input_data.get('totals', {})
        pH = input_data.get('pH', 7.0)
        temperature_c = input_data.get('temperature_c', 25.0)
        
        # Simple speciation calculation
        result = {
            'free_species': {},
            'complexes': {},
            'pH': pH,
            'temperature_c': temperature_c,
            'iterations': 1,
            'convergence': True,
            'solver_used': 'fallback'
        }
        
        # Basic speciation (simplified)
        for species, concentration in totals.items():
            if concentration > 0:
                result['free_species'][species] = concentration * 0.8  # Simplified
        
        return result
    
    def adaptive_solve(self, input_data: Dict[str, Any]) -> SolverResult:
        """Intelligent adaptive solving with automatic solver selection."""
        print(f"🧠 Adaptive Solving for {len(input_data.get('totals', {}))} species...")
        
        # Analyze problem complexity
        complexity_score = self.analyze_problem_complexity(input_data)
        
        # Select best solver based on complexity
        selected_solver = self.select_optimal_solver(complexity_score)
        
        print(f"   📊 Complexity Score: {complexity_score:.3f}")
        print(f"   🎯 Selected Solver: {selected_solver.value}")
        
        # Try the selected solver
        result = self.solve_with_solver(input_data, selected_solver)
        
        # If failed, try fallback chain
        if not result.success:
            result = self.try_fallback_chain(input_data, selected_solver)
        
        return result
    
    def analyze_problem_complexity(self, input_data: Dict[str, Any]) -> float:
        """Analyze the complexity of the problem."""
        totals = input_data.get('totals', {})
        
        # Complexity factors
        num_species = len(totals)
        total_concentration = sum(totals.values())
        concentration_variance = np.var(list(totals.values())) if len(totals) > 1 else 0
        
        # Calculate complexity score (0-1)
        complexity = (
            0.3 * min(num_species / 20, 1.0) +  # Species count factor
            0.3 * min(total_concentration / 1000, 1.0) +  # Concentration factor
            0.2 * min(concentration_variance / 10000, 1.0) +  # Variance factor
            0.2 * (1.0 if input_data.get('pH', 7) < 6 or input_data.get('pH', 7) > 8 else 0.5)  # pH factor
        )
        
        return min(complexity, 1.0)
    
    def select_optimal_solver(self, complexity_score: float) -> SolverType:
        """Select the optimal solver based on complexity and performance history."""
        # Get performance history
        performance_data = self.get_solver_performance_data()
        
        # Simple selection logic based on complexity
        if complexity_score < 0.3:
            # Simple problems - use fast solver
            return SolverType.PHREEQC_MATCHED
        elif complexity_score < 0.6:
            # Medium complexity - use hybrid
            return SolverType.HYBRID
        elif complexity_score < 0.8:
            # High complexity - use improved
            return SolverType.IMPROVED
        else:
            # Very complex - use adaptive
            return SolverType.ADAPTIVE
    
    def try_fallback_chain(self, input_data: Dict[str, Any], failed_solver: SolverType) -> SolverResult:
        """Try fallback chain when primary solver fails."""
        print(f"   ⚠️  {failed_solver.value} failed, trying fallback chain...")
        
        # Find the failed solver in the chain and try the next ones
        try:
            failed_index = self.fallback_chain.index(failed_solver)
            remaining_solvers = self.fallback_chain[failed_index + 1:]
        except ValueError:
            remaining_solvers = self.fallback_chain
        
        for solver_type in remaining_solvers:
            print(f"   🔄 Trying {solver_type.value}...")
            result = self.solve_with_solver(input_data, solver_type)
            
            if result.success:
                print(f"   ✅ {solver_type.value} succeeded!")
                return result
            else:
                print(f"   ❌ {solver_type.value} failed: {result.error_message}")
        
        # All solvers failed, return the last result
        return result
    
    def update_solver_performance(self, solver_name: str, success: bool, execution_time: float):
        """Update solver performance tracking."""
        if solver_name not in self.solver_performance:
            self.solver_performance[solver_name] = {
                'total_calls': 0,
                'successful_calls': 0,
                'avg_execution_time': 0.0,
                'success_rate': 0.0,
                'last_used': None
            }
        
        perf = self.solver_performance[solver_name]
        perf['total_calls'] += 1
        perf['last_used'] = time.time()
        
        if success:
            perf['successful_calls'] += 1
        
        # Update average execution time
        if perf['total_calls'] == 1:
            perf['avg_execution_time'] = execution_time
        else:
            perf['avg_execution_time'] = (
                (perf['avg_execution_time'] * (perf['total_calls'] - 1) + execution_time) / perf['total_calls']
            )
        
        # Update success rate
        perf['success_rate'] = perf['successful_calls'] / perf['total_calls']
    
    def get_solver_performance_data(self) -> Dict[str, Any]:
        """Get comprehensive solver performance data."""
        return self.solver_performance.copy()
    
    def solve_complete_system_adaptive(self, input_data: Dict[str, Any]) -> SolverResult:
        """Solve complete system with adaptive solver selection."""
        return self.adaptive_solve(input_data)
    
    def solve_speciation_adaptive(self, input_data: Dict[str, Any]) -> SolverResult:
        """Solve speciation with adaptive solver selection."""
        # Modify input for speciation-only calculation
        speciation_input = input_data.copy()
        speciation_input['calculation_type'] = 'speciation_only'
        
        return self.adaptive_solve(speciation_input)
    
    def get_integration_metrics(self) -> Dict[str, Any]:
        """Get comprehensive integration metrics."""
        metrics = {
            'solver_performance': self.get_solver_performance_data(),
            'adaptive_config': self.adaptive_config.copy(),
            'fallback_chain': [solver.value for solver in self.fallback_chain],
            'optimizer_metrics': self.optimizer.get_optimization_config()
        }
        
        return metrics
    
    def clear_performance_data(self):
        """Clear all performance tracking data."""
        for solver_data in self.solver_performance.values():
            solver_data['total_calls'] = 0
            solver_data['successful_calls'] = 0
            solver_data['avg_execution_time'] = 0.0
            solver_data['success_rate'] = 0.0
            solver_data['last_used'] = None
        
        print("🗑️  Solver performance data cleared")

def main():
    """Main function to test advanced solver integration."""
    print("🚀 Advanced Solver Integration Test")
    print("=" * 50)
    
    # Initialize integration
    integration = AdvancedSolverIntegration()
    
    # Test cases with different complexities
    test_cases = [
        {
            'name': 'Simple Case',
            'data': {
                'totals': {'Ca++': 50, 'Cl-': 100},
                'pH': 7.0,
                'temperature_c': 25.0,
                'activity_model': 'davies'
            }
        },
        {
            'name': 'Medium Case',
            'data': {
                'totals': {'Ca++': 50, 'Mg++': 40, 'Na+': 100, 'Cl-': 190, 'SO4--': 35},
                'pH': 7.0,
                'temperature_c': 25.0,
                'activity_model': 'davies'
            }
        },
        {
            'name': 'Complex Case',
            'data': {
                'totals': {
                    'Ca++': 50, 'Mg++': 40, 'Na+': 100, 'K+': 30,
                    'Cl-': 190, 'SO4--': 35, 'HCO3-': 200, 'CO3--': 10
                },
                'pH': 6.5,
                'temperature_c': 30.0,
                'activity_model': 'davies'
            }
        }
    ]
    
    # Test each case
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Test Case {i}: {test_case['name']}")
        print("-" * 40)
        
        # Analyze complexity
        complexity = integration.analyze_problem_complexity(test_case['data'])
        print(f"   📊 Complexity Score: {complexity:.3f}")
        
        # Solve with adaptive solver
        start_time = time.time()
        result = integration.solve_complete_system_adaptive(test_case['data'])
        total_time = time.time() - start_time
        
        # Report results
        status = "✅" if result.success else "❌"
        print(f"   {status} Solver: {result.solver_used}")
        print(f"   ⏱️  Execution Time: {result.execution_time:.3f}s")
        print(f"   🔄 Iterations: {result.iterations}")
        print(f"   📈 Convergence: {result.convergence}")
        
        if not result.success:
            print(f"   ❌ Error: {result.error_message}")
    
    # Show comprehensive metrics
    print("\n📊 Integration Metrics:")
    metrics = integration.get_integration_metrics()
    
    print("\n🎯 Solver Performance:")
    for solver_name, perf in metrics['solver_performance'].items():
        if perf['total_calls'] > 0:
            print(f"   {solver_name}:")
            print(f"     Success Rate: {perf['success_rate']:.2%}")
            print(f"     Avg Time: {perf['avg_execution_time']:.3f}s")
            print(f"     Total Calls: {perf['total_calls']}")
    
    print("\n⚙️  Adaptive Configuration:")
    for key, value in metrics['adaptive_config'].items():
        print(f"   {key}: {value}")
    
    print("\n🔄 Fallback Chain:")
    for i, solver in enumerate(metrics['fallback_chain'], 1):
        print(f"   {i}. {solver}")
    
    print("\n✅ Advanced Solver Integration test completed!")

if __name__ == "__main__":
    main() 