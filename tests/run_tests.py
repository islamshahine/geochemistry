#!/usr/bin/env python3
"""
Test runner script for the geochemical engine test suite.
Provides various options for running tests.
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def run_tests(test_type=None, verbose=False, coverage=False, parallel=False):
    """Run tests with specified options."""
    
    # Base pytest command
    cmd = ["python", "-m", "pytest"]
    
    # Add test directory
    cmd.append("tests/")
    
    # Add verbosity
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    # Add test type filter
    if test_type:
        if test_type == "unit":
            cmd.extend(["-m", "unit"])
        elif test_type == "integration":
            cmd.extend(["-m", "integration"])
        elif test_type == "gui":
            cmd.extend(["-m", "gui"])
        elif test_type == "core":
            cmd.extend(["tests/test_core.py"])
        elif test_type == "input_processor":
            cmd.extend(["tests/test_input_processor.py"])
        elif test_type == "engine":
            cmd.extend(["tests/test_engine.py"])
        elif test_type == "gui_tests":
            cmd.extend(["tests/test_gui.py"])
        elif test_type == "integration_tests":
            cmd.extend(["tests/test_integration.py"])
    
    # Add coverage
    if coverage:
        cmd.extend(["--cov=src", "--cov-report=html", "--cov-report=term-missing"])
    
    # Add parallel execution
    if parallel:
        cmd.extend(["-n", "auto"])
    
    # Add additional options
    cmd.extend([
        "--tb=short",  # Short traceback format
        "--strict-markers",  # Strict marker checking
        "--disable-warnings"  # Disable warnings
    ])
    
    print(f"Running command: {' '.join(cmd)}")
    
    # Run the tests
    try:
        result = subprocess.run(cmd, check=True)
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"Tests failed with return code: {e.returncode}")
        return e.returncode


def run_specific_test(test_file, verbose=False):
    """Run a specific test file."""
    cmd = ["python", "-m", "pytest", test_file]
    
    if verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    cmd.extend(["--tb=short", "--disable-warnings"])
    
    print(f"Running specific test: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True)
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"Test failed with return code: {e.returncode}")
        return e.returncode


def list_tests():
    """List all available tests."""
    cmd = ["python", "-m", "pytest", "tests/", "--collect-only", "-q"]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("Available tests:")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error listing tests: {e}")
        print(e.stderr)


def check_dependencies():
    """Check if all required dependencies are available."""
    required_packages = [
        "pytest",
        "numpy",
        "pandas"
    ]
    
    optional_packages = [
        "PySide6",  # For GUI tests
        "numba"     # For optimized calculations
    ]
    
    print("Checking dependencies...")
    
    missing_required = []
    missing_optional = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (REQUIRED)")
            missing_required.append(package)
    
    for package in optional_packages:
        try:
            __import__(package)
            print(f"✅ {package} (optional)")
        except ImportError:
            print(f"⚠️  {package} (optional, not installed)")
            missing_optional.append(package)
    
    if missing_required:
        print(f"\n❌ Missing required packages: {', '.join(missing_required)}")
        print("Please install missing packages before running tests.")
        return False
    
    if missing_optional:
        print(f"\n⚠️  Missing optional packages: {', '.join(missing_optional)}")
        print("Some tests may be skipped.")
    
    print("\n✅ All required dependencies are available.")
    return True


def main():
    """Main function to run tests."""
    parser = argparse.ArgumentParser(description="Run geochemical engine tests")
    
    parser.add_argument(
        "--type", "-t",
        choices=["unit", "integration", "gui", "core", "input_processor", "engine", "gui_tests", "integration_tests"],
        help="Type of tests to run"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "--coverage", "-c",
        action="store_true",
        help="Generate coverage report"
    )
    
    parser.add_argument(
        "--parallel", "-p",
        action="store_true",
        help="Run tests in parallel"
    )
    
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all available tests"
    )
    
    parser.add_argument(
        "--check-deps",
        action="store_true",
        help="Check dependencies"
    )
    
    parser.add_argument(
        "--test-file",
        help="Run a specific test file"
    )
    
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Run only fast tests (exclude slow tests)"
    )
    
    args = parser.parse_args()
    
    # Check dependencies if requested
    if args.check_deps:
        if not check_dependencies():
            return 1
    
    # List tests if requested
    if args.list:
        list_tests()
        return 0
    
    # Run specific test file if provided
    if args.test_file:
        return run_specific_test(args.test_file, args.verbose)
    
    # Add fast filter
    if args.fast:
        if args.type:
            args.type = f"{args.type} and not slow"
        else:
            args.type = "not slow"
    
    # Run tests
    return run_tests(
        test_type=args.type,
        verbose=args.verbose,
        coverage=args.coverage,
        parallel=args.parallel
    )


if __name__ == "__main__":
    sys.exit(main()) 
 