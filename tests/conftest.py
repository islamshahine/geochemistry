#!/usr/bin/env python3
"""
Pytest configuration and fixtures for the geochemical engine test suite.
"""

import pytest
import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.engine import Engine
from src.input_processor import ComprehensiveInputProcessor


@pytest.fixture(scope="session")
def engine():
    """Create a shared engine instance for all tests."""
    return Engine()


@pytest.fixture(scope="session")
def processor(engine):
    """Create a shared processor instance for all tests."""
    return ComprehensiveInputProcessor(engine)


@pytest.fixture
def sample_input_simple():
    """Sample input data for simple tests."""
    return {
        'Ca': 1.0,    # mmol/L
        'Na': 0.5,    # mmol/L
        'Cl': 2.0,    # mmol/L
        'SO4': 0.3    # mmol/L
    }


@pytest.fixture
def sample_input_with_trace_metals():
    """Sample input data with trace metals."""
    return {
        'Ca': 1.0,
        'Na': 0.5,
        'Cl': 2.0,
        'Fe++': 0.01,
        'Al+++': 0.001,
        'Cu++': 0.0001
    }


@pytest.fixture
def sample_input_with_weak_acids():
    """Sample input data with weak acids."""
    return {
        'Ca': 1.0,
        'Na': 0.5,
        'Cl': 2.0,
        'total [HCO3]': 2.0,  # pH-dependent species
        'total[PO4]': 0.1     # pH-dependent species
    }


@pytest.fixture
def sample_input_with_redox():
    """Sample input data with redox species."""
    return {
        'Ca': 1.0,
        'Na': 0.5,
        'Cl': 2.0,
        'Fe++': 0.01,
        'Fe+++': 0.001
    }


@pytest.fixture
def sample_results_simple():
    """Sample results data for simple tests."""
    return {
        'input_conditions': {
            'pH': 7.0,
            'temperature_c': 25.0,
            'units': 'mol/L',
            'user_input': {'Ca': 1.0, 'Na': 0.5, 'Cl': 2.0}
        },
        'individual_species': {
            'Ca++': 0.01,
            'Na+': 0.02,
            'Cl-': 0.05,
            'H+': 1e-7,
            'OH-': 1e-7
        },
        'complexes': {
            'CaCl+': 0.001,
            'NaCl': 0.002,
            'CaSO4': 0.0005
        },
        'activity_coefficients': {
            'Ca++': 0.8,
            'Na+': 0.9,
            'Cl-': 0.9,
            'H+': 1.0,
            'OH-': 1.0,
            'CaCl+': 0.7,
            'NaCl': 0.8,
            'CaSO4': 0.6
        },
        'saturation_indices': {
            'CaCO3': -2.5,
            'CaSO4': -1.8,
            'MgCO3': -3.2
        }
    }


@pytest.fixture
def sample_results_with_complexes():
    """Sample results data with complexes for GUI tests."""
    return {
        'complexes': {
            'CaCl+': 0.001,
            'CaSO4': 0.0005,
            'NaCl': 0.002,
            'MgCl+': 0.0003,
            'FeCl+': 0.0001,
            'AlCl++': 0.00005
        },
        'individual_species': {
            'Ca++': 0.01,
            'Na+': 0.02,
            'Cl-': 0.05,
            'Mg++': 0.005,
            'Fe++': 0.001,
            'Al+++': 0.0001,
            'H+': 1e-7,
            'OH-': 1e-7
        },
        'activity_coefficients': {
            'Ca++': 0.8,
            'Na+': 0.9,
            'Cl-': 0.9,
            'Mg++': 0.8,
            'Fe++': 0.7,
            'Al+++': 0.6,
            'H+': 1.0,
            'OH-': 1.0,
            'CaCl+': 0.7,
            'CaSO4': 0.6,
            'NaCl': 0.8,
            'MgCl+': 0.7,
            'FeCl+': 0.6,
            'AlCl++': 0.5
        }
    }


@pytest.fixture
def sample_results_with_precipitation():
    """Sample results data with precipitation for GUI tests."""
    return {
        'iap_dict': {
            'CaCO3': 1e-8,
            'CaSO4': 1e-6,
            'MgCO3': 1e-9,
            'Fe(OH)3': 1e-12,
            'Al(OH)3': 1e-15
        },
        'individual_species': {
            'Ca++': 0.01,
            'CO3--': 0.001,
            'SO4--': 0.005,
            'Mg++': 0.005,
            'Fe++': 0.001,
            'Al+++': 0.0001,
            'H+': 1e-7,
            'OH-': 1e-7
        },
        'activity_coefficients': {
            'Ca++': 0.8,
            'CO3--': 0.7,
            'SO4--': 0.8,
            'Mg++': 0.8,
            'Fe++': 0.7,
            'Al+++': 0.6,
            'H+': 1.0,
            'OH-': 1.0
        }
    }


@pytest.fixture
def sample_results_with_redox():
    """Sample results data with redox for GUI tests."""
    return {
        'individual_species': {
            'Fe++': 0.001,
            'Fe+++': 0.0001,
            'H+': 1e-7,
            'OH-': 1e-7,
            'Ca++': 0.01,
            'Na+': 0.02,
            'Cl-': 0.05
        },
        'activity_coefficients': {
            'Fe++': 0.8,
            'Fe+++': 0.7,
            'H+': 1.0,
            'OH-': 1.0,
            'Ca++': 0.8,
            'Na+': 0.9,
            'Cl-': 0.9
        },
        'redox_couples': {
            'Fe++/Fe+++': {
                'Eh': 0.5,
                'pe': 8.45,
                'status': 'Fe++ dominant'
            }
        }
    }


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "gui: marks tests as GUI tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers automatically."""
    for item in items:
        # Add 'unit' marker to test files that don't have other markers
        if not any(marker.name in ['integration', 'gui', 'slow'] for marker in item.iter_markers()):
            item.add_marker(pytest.mark.unit)
        
        # Add 'integration' marker to integration tests
        if 'test_integration' in item.nodeid:
            item.add_marker(pytest.mark.integration)
        
        # Add 'gui' marker to GUI tests
        if 'test_gui' in item.nodeid:
            item.add_marker(pytest.mark.gui)
        
        # Add 'slow' marker to tests that might be slow
        if any(slow_test in item.nodeid for slow_test in ['test_integration', 'test_gui']):
            item.add_marker(pytest.mark.slow) 
 