#!/usr/bin/env python3
"""Engine V3 Demo"""

import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from engine_v3 import EnhancedGeochemicalEngineV3

def main():
    print("🚀 Engine V3 Demo")
    print("=" * 30)
    
    # Initialize engine
    engine = EnhancedGeochemicalEngineV3()
    print("✅ Engine initialized")
    
    # Show status
    status = engine.get_engine_status()
    print(f"Version: {status['version']}")
    print(f"Optimization: {status['optimization_enabled']}")
    
    # Test calculation
    input_data = {
        'totals': {'Ca++': 100.0, 'Na+': 200.0, 'Cl-': 300.0},
        'pH': 7.5,
        'temperature_c': 25.0,
        'activity_model': 'davies'
    }
    
    print("\nRunning optimized calculation...")
    start_time = time.time()
    result = engine.calculate_speciation_only_optimized(
        input_data['totals'], input_data['pH'], input_data['temperature_c']
    )
    execution_time = time.time() - start_time
    
    print(f"✅ Completed in {execution_time:.3f}s")
    print(f"Result keys: {list(result.keys())}")
    
    # Show metrics
    metrics = engine.get_optimization_metrics()
    cache_stats = metrics['cache_stats']
    print(f"\nCache hits: {cache_stats['cache_hits']}")
    print(f"Cache misses: {cache_stats['cache_misses']}")
    
    print("\n🎉 Demo completed!")

if __name__ == "__main__":
    main() 