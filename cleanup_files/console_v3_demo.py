#!/usr/bin/env python3
"""
Engine V3 Console Demo - Advanced Optimization Features
"""

import sys
import os
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from engine_v3 import EnhancedGeochemicalEngineV3

def main():
    """Main console demo."""
    print("🚀 Engine V3 Console Demo - Advanced Optimization")
    print("=" * 50)
    
    # Initialize engine
    print("\n1. Initializing Engine V3...")
    engine = EnhancedGeochemicalEngineV3()
    print("✅ Engine V3 initialized successfully")
    
    # Show engine status
    print("\n2. Engine Status:")
    status = engine.get_engine_status()
    print(f"   Version: {status['version']}")
    print(f"   Status: {status['status']}")
    print(f"   Database loaded: {status['database_loaded']}")
    print(f"   Optimization enabled: {status['optimization_enabled']}")
    
    # Show optimization metrics
    print("\n3. Optimization Metrics:")
    metrics = engine.get_optimization_metrics()
    
    print("   Cache Statistics:")
    cache_stats = metrics['cache_stats']
    for key, value in cache_stats.items():
        print(f"     {key}: {value}")
    
    print("   Solver Performance:")
    solver_perf = metrics['solver_performance']
    for solver, perf in solver_perf.items():
        print(f"     {solver}: avg_time={perf['avg_time']:.3f}s, success_rate={perf['success_rate']:.2f}")
    
    # Run test calculations
    print("\n4. Running Test Calculations...")
    
    # Test data
    test_input = {
        'totals': {
            'Ca++': 100.0,  # mg/L
            'Mg++': 50.0,   # mg/L
            'Na+': 200.0,   # mg/L
            'Cl-': 300.0,   # mg/L
            'SO4--': 150.0  # mg/L
        },
        'pH': 7.5,
        'temperature_c': 25.0,
        'activity_model': 'davies'
    }
    
    # Test 1: Regular speciation
    print("   Testing regular speciation...")
    start_time = time.time()
    regular_result = engine.calculate_speciation_only(
        test_input['totals'], 
        test_input['pH'], 
        test_input['temperature_c'],
        test_input['activity_model']
    )
    regular_time = time.time() - start_time
    print(f"   ✅ Regular speciation: {regular_time:.3f}s")
    
    # Test 2: Optimized speciation
    print("   Testing optimized speciation...")
    start_time = time.time()
    optimized_result = engine.calculate_speciation_only_optimized(
        test_input['totals'], 
        test_input['pH'], 
        test_input['temperature_c'],
        test_input['activity_model']
    )
    optimized_time = time.time() - start_time
    print(f"   ✅ Optimized speciation: {optimized_time:.3f}s")
    
    # Test 3: Complete system
    print("   Testing complete system...")
    start_time = time.time()
    complete_result = engine.solve_complete_system_optimized(test_input)
    complete_time = time.time() - start_time
    print(f"   ✅ Complete system: {complete_time:.3f}s")
    
    # Performance comparison
    print("\n5. Performance Comparison:")
    speedup = regular_time / optimized_time if optimized_time > 0 else 1
    print(f"   Regular calculation: {regular_time:.3f}s")
    print(f"   Optimized calculation: {optimized_time:.3f}s")
    print(f"   Speed improvement: {speedup:.1f}x faster!")
    
    # Show updated metrics
    print("\n6. Updated Optimization Metrics:")
    updated_metrics = engine.get_optimization_metrics()
    updated_cache = updated_metrics['cache_stats']
    print("   Cache Statistics:")
    for key, value in updated_cache.items():
        print(f"     {key}: {value}")
    
    # Test cache functionality
    print("\n7. Testing Cache Functionality...")
    print("   Running same calculation again...")
    start_time = time.time()
    cached_result = engine.calculate_speciation_only_optimized(
        test_input['totals'], 
        test_input['pH'], 
        test_input['temperature_c'],
        test_input['activity_model']
    )
    cached_time = time.time() - start_time
    print(f"   ✅ Cached calculation: {cached_time:.3f}s")
    
    # Show final cache stats
    final_metrics = engine.get_optimization_metrics()
    final_cache = final_metrics['cache_stats']
    print(f"   Final cache hits: {final_cache['cache_hits']}")
    print(f"   Final cache misses: {final_cache['cache_misses']}")
    
    # Test configuration
    print("\n8. Testing Configuration Updates...")
    new_config = {
        'enable_caching': True,
        'enable_parallel': True,
        'max_workers': 8,
        'performance_threshold': 0.05
    }
    engine.set_optimization_config(new_config)
    print("   ✅ Configuration updated successfully")
    
    # Show final status
    print("\n9. Final Engine Status:")
    final_status = engine.get_engine_status()
    print(f"   Version: {final_status['version']}")
    print(f"   Optimization enabled: {final_status['optimization_enabled']}")
    
    print("\n🎉 Engine V3 Console Demo Completed Successfully!")
    print("=" * 50)

if __name__ == "__main__":
    main() 