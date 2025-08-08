#!/usr/bin/env python3
"""
Simple test runner for the geochemical engine test suite.
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def run_core_tests():
    """Run core tests."""
    print("Running core tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_core.py", "-v", "--tb=short"])
        print(f"Core tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running core tests: {e}")
        return False

def run_engine_tests():
    """Run engine tests."""
    print("Running engine tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_engine.py", "-v", "--tb=short"])
        print(f"Engine tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running engine tests: {e}")
        return False

def run_input_processor_tests():
    """Run input processor tests."""
    print("Running input processor tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_input_processor.py", "-v", "--tb=short"])
        print(f"Input processor tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running input processor tests: {e}")
        return False

def run_integration_tests():
    """Run integration tests."""
    print("Running integration tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_integration.py", "-v", "--tb=short"])
        print(f"Integration tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running integration tests: {e}")
        return False

def run_gui_tests():
    """Run GUI tests."""
    print("Running GUI tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_gui.py", "-v", "--tb=short"])
        print(f"GUI tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running GUI tests: {e}")
        return False

def run_calculations_tests():
    """Run calculations tests."""
    print("Running calculations tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_calculations.py", "-v", "--tb=short"])
        print(f"Calculations tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running calculations tests: {e}")
        return False

def run_optimized_solver_tests():
    """Run optimized solver tests."""
    print("Running optimized solver tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_optimized_solver.py", "-v", "--tb=short"])
        print(f"Optimized solver tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running optimized solver tests: {e}")
        return False

def run_engine_advanced_tests():
    """Run advanced engine tests."""
    print("Running advanced engine tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_engine_advanced.py", "-v", "--tb=short"])
        print(f"Advanced engine tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running advanced engine tests: {e}")
        return False

def run_engine_speciation_solvers_tests():
    """Run engine speciation solvers tests."""
    print("Running engine speciation solvers tests...")
    try:
        import pytest
        result = pytest.main(["tests/test_engine_speciation_solvers.py", "-v", "--tb=short"])
        print(f"Engine speciation solvers tests result: {result}")
        return result == 0
    except Exception as e:
        print(f"Error running engine speciation solvers tests: {e}")
        return False

def main():
    """Run all tests."""
    print("Starting test suite...")
    
    results = []
    
    # Run core tests
    results.append(("Core", run_core_tests()))
    
    # Run engine tests
    results.append(("Engine", run_engine_tests()))
    
    # Run input processor tests
    results.append(("Input Processor", run_input_processor_tests()))
    
    # Run integration tests
    results.append(("Integration", run_integration_tests()))
    
    # Run GUI tests
    results.append(("GUI", run_gui_tests()))
    
    # Run calculations tests
    results.append(("Calculations", run_calculations_tests()))
    
    # Run optimized solver tests
    results.append(("Optimized Solver", run_optimized_solver_tests()))
    
    # Run advanced engine tests
    results.append(("Engine Advanced", run_engine_advanced_tests()))
    
    # Run engine speciation solvers tests
    results.append(("Engine Speciation Solvers", run_engine_speciation_solvers_tests()))
    
    # Print summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name:20} : {status}")
        if result:
            passed += 1
    
    print("="*50)
    print(f"Total: {total}, Passed: {passed}, Failed: {total - passed}")
    print("="*50)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 
 