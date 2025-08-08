# =============================================================================
# UNIFIED CONSTANTS
# =============================================================================
# Single source of constants for the entire geochemical engine

"""
This module contains all constants used throughout the geochemical engine.
This is the single source of truth for all configuration values.
"""

# =============================================================================
# INPUT FIELD DEFINITIONS
# =============================================================================

# Major cations that need input fields
CATION_FIELDS = [
    "H+", "Na", "Ca", "Mg", "K", "Sr", "total [NH4]"
]

# Trace metals that need input fields
TRACE_METALS = [
    "Fe++", "Fe+++", "Al+++", "Co", "Cd", "Mn", "Ni"
]

# Redox-related species that need input fields
REDOX_SPECIES = [
    "O2(aq)", "MnO4-", "NO2-", "HS-", "ClO-", "HCN", "OCN-", "SCN-"
]

# Anions that need input fields
ANION_FIELDS = [
    "OH-", "Cl", "Br", "NO3", "total [HCO3]", "Total [SO4]", "total[PO4]", 
    "total [S--]", "total[CN]", "Total[SO3]", "Total[F]", "total[Si]", 
    "Total[B]", "Total[ClO]", "Total[AsO4]", "Total[NO2]", "MnO4"
]

# =============================================================================
# MOLECULAR WEIGHTS AND VALENCE
# =============================================================================

# Molecular weights dictionary (g/mol)
MOLECULAR_WEIGHTS = {
    # Cations
    "Na": 22.99, "Ca": 40.08, "Mg": 24.31, "K": 39.10, "Sr": 87.62, 
    "total [NH4]": 18.04, "Fe++": 55.85, "Fe+++": 55.85, "Al+++": 26.98, 
    "Co": 58.93, "Cd": 112.41, "Mn": 54.94, "Ni": 58.69, "CaCO3": 100,
    
    # Add missing species with charges
    "Ca++": 40.08, "Mg++": 24.31, "K+": 39.10, "Na+": 22.99,
    "Al+++": 26.98, "Fe++": 55.85, "Fe+++": 55.85,
    
    # Anions
    "Cl": 35.45, "Br": 79.90, "NO3": 62.00, "total [HCO3]": 61.02, 
    "Total [SO4]": 96.06, "total[PO4]": 94.97, "total [S--]": 32.07,
    "total[CN]": 26.02, "Total[SO3]": 80.07, "Total[F]": 18.998, 
    "total[Si]": 28.09, "Total[B]": 10.81, "Total[ClO]": 51.45, 
    "Total[AsO4]": 138.92, "Total[NO2]": 46.01, "MnO4": 118.94,
    
    # Add missing anions with charges
    "Cl-": 35.45, "SO4--": 96.06, "CO3--": 60.01, "HCO3-": 61.02,
    "NO3-": 62.00, "Br-": 79.90, "F-": 18.998, "PO4---": 94.97,
    
    # Redox species
    "O2(aq)": 32.00, "MnO4-": 118.94, "NO2-": 46.01, "HS-": 33.07, 
    "ClO-": 51.45, "HCN": 27.03, "OCN-": 42.02, "SCN-": 58.08,
    
    # pH-dependent species
    "H+": 1.008, "OH-": 17.008
}

# Valence dictionary (charge)
VALENCE = {
    # Cations
    "Na": 1, "Ca": 2, "Mg": 2, "K": 1, "Sr": 2, "total [NH4]": 1, 
    "CaCO3": 2, "Fe++": 2, "Fe+++": 3, "Al+++": 3, "Co": 2, "Cd": 2, 
    "Mn": 2, "Ni": 2,
    
    # Add missing species with charges
    "Ca++": 2, "Mg++": 2, "K+": 1, "Na+": 1,
    "Al+++": 3, "Fe++": 2, "Fe+++": 3,
    
    # Anions (fixed to have negative charges)
    "Cl": -1, "Br": -1, "NO3": -1, "total [HCO3]": -1, "Total [SO4]": -2, 
    "total[PO4]": -3, "total [S--]": -2, "total[CN]": -1, "Total[SO3]": -2, 
    "Total[F]": -1, "total[Si]": -4, "Total[B]": -3, "Total[ClO]": -1, 
    "Total[AsO4]": -5, "Total[NO2]": -1, "MnO4": -1,
    
    # Add missing anions with charges
    "Cl-": -1, "SO4--": -2, "CO3--": -2, "HCO3-": -1,
    "NO3-": -1, "Br-": -1, "F-": -1, "PO4---": -3,
    
    # Redox species
    "O2(aq)": 0, "MnO4-": -1, "NO2-": -1, "HS-": -1, "ClO-": -1, 
    "HCN": 0, "OCN-": -1, "SCN-": -1,
    
    # pH-dependent species
    "H+": 1, "OH-": -1
}

# =============================================================================
# DEFAULT VALUES
# =============================================================================

# Default values for input fields (mg/L)
DEFAULT_VALUES = {
    "cations": {
        "H+": "0.0001", "Na": "100", "K": "10", "Ca": "50", "Mg": "40", 
        "Sr": "0.5", "total [NH4]": "4", "Fe++": "0.2", 
        "Fe+++": "0.5", "Al+++": "0.4", "Co": "0.01", "Cd": "0.001", 
        "Mn": "0.1", "Ni": "0.01"
    },
    "anions": {
        "OH-": "0.0017", "Cl": "190", "Br": "10", "NO3": "3", "total [HCO3]": "150", 
        "Total [SO4]": "40", "total[PO4]": "5", "total [S--]": "2",
        "total[CN]": "1", "Total[SO3]": "4", "Total[F]": "1", 
        "total[Si]": "1", "Total[B]": "1", "Total[ClO]": "1", 
        "Total[AsO4]": "0.01", "Total[NO2]": "1", "MnO4": "0.5"
    },
    "redox": {
        "O2(aq)": "8.0", "MnO4-": "0.5", "NO2-": "1.0", "HS-": "0.1", 
        "ClO-": "1.0", "HCN": "0.1", "OCN-": "0.0", "SCN-": "0.0"
    }
}

# =============================================================================
# REDOX COUPLES CONFIGURATION
# =============================================================================

# Redox couples with their standard potentials and weights
REDOX_COUPLES = {
    "Fe++/Fe+++": {
        "oxidized": "Fe+++", "reduced": "Fe++", "E0": 0.77, "n": 1, "weight": 0.25
    },
    "NO3-/NO2-": {
        "oxidized": "NO3-", "reduced": "NO2-", "E0": 0.94, "n": 2, "weight": 0.20
    },
    "Mn++/MnO2": {
        "oxidized": "MnO2(s)", "reduced": "Mn++", "E0": 1.23, "n": 2, "weight": 0.15
    },
    "Mn++/MnO4-": {
        "oxidized": "MnO4-", "reduced": "Mn++", "E0": 1.51, "n": 5, "weight": 0.10
    },
    "Mn++/Mn(OH)2": {
        "oxidized": "Mn(OH)2(s)", "reduced": "Mn++", "E0": 0.95, "n": 2, "weight": 0.05
    },
    "SO4--/HS-": {
        "oxidized": "SO4--", "reduced": "HS-", "E0": -0.22, "n": 8, "weight": 0.15
    },
    "O2/H2O": {
        "oxidized": "O2(aq)", "reduced": "H2O", "E0": 1.23, "n": 4, "weight": 0.10
    },
    "ClO-/Cl-": {
        "oxidized": "ClO-", "reduced": "Cl-", "E0": 0.89, "n": 2, "weight": 0.05
    },
    "CN-/HCN": {
        "oxidized": "CN-", "reduced": "HCN", "E0": -0.97, "n": 2, "weight": 0.05
    },
    "CN-/OCN-": {
        "oxidized": "OCN-", "reduced": "CN-", "E0": 0.33, "n": 2, "weight": 0.03
    },
    "CN-/SCN-": {
        "oxidized": "SCN-", "reduced": "CN-", "E0": 0.77, "n": 2, "weight": 0.02
    }
}

# =============================================================================
# PHYSICAL CONSTANTS
# =============================================================================

# Universal gas constant (J/mol/K)
R = 8.314

# Faraday constant (C/mol)
F = 96485

# Standard temperature (K)
T_STANDARD = 298.15

# Standard pressure (Pa)
P_STANDARD = 101325

# Water dissociation constant at 25°C
KW_25C = 1e-14

# =============================================================================
# ACTIVITY MODEL CONSTANTS
# =============================================================================

# Debye-Hückel limiting law constants
A_DH = 0.509  # (kg/mol)^0.5
B_DH = 0.328  # (kg/mol)^0.5 / Å

# Davies equation constants
A_DAVIES = 0.509  # (kg/mol)^0.5

# =============================================================================
# UI STYLING CONSTANTS
# =============================================================================

# UI Styling constants for consistent appearance
UI_STYLES = {
    "group_box": """
        QGroupBox { 
            font-weight: bold; 
            font-size: 12px; 
            border: 2px solid #28A745; 
            border-radius: 6px; 
            margin-top: 8px; 
            background: #f0fff0; 
        } 
        QGroupBox::title { 
            subcontrol-origin: margin; 
            left: 10px; 
            padding: 0 3px 0 3px; 
        }
    """,
    
    "options_group": """
        QGroupBox { 
            font-weight: bold; 
            font-size: 11px; 
            border: 2px solid #7B8D8E; 
            border-radius: 5px; 
            margin-top: 8px; 
            background: #f9f9f9; 
        } 
        QGroupBox::title { 
            subcontrol-origin: margin; 
            left: 8px; 
            padding: 0 2px 0 2px; 
        }
    """,
    
    "label": "font-weight: bold; color: #2c3e50; font-size: 11px;",
    
    "input_field": """
        QLineEdit { 
            background: #ffffff; 
            color: #000000; 
            border: 1px solid #28A745; 
            border-radius: 3px; 
            padding: 3px 6px; 
            font-size: 11px; 
        }
    """,
    
    "value_display": """
        background: #e8f5e8; 
        padding: 3px 6px; 
        border-radius: 3px; 
        border: 1px solid #28A745; 
        font-size: 11px;
    """,
    
    "button": """
        QPushButton {
            background: #28A745;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
        }
        QPushButton:hover {
            background: #218838;
        }
        QPushButton:pressed {
            background: #1e7e34;
        }
    """,
    
    "progress_bar": """
        QProgressBar {
            border: 1px solid #4A4A4A;
            border-radius: 3px;
            text-align: center;
            font-size: 9px;
        }
        QProgressBar::chunk {
            background: #28A745;
            border-radius: 2px;
        }
    """,
    
    "dark_mode": """
        QGroupBox { 
            font-weight: bold; 
            font-size: 12px; 
            border: 2px solid #4A4A4A; 
            border-radius: 6px; 
            margin-top: 8px; 
            background: #333333; 
        } 
        QGroupBox::title { 
            subcontrol-origin: margin; 
            left: 10px; 
            padding: 0 3px 0 3px; 
        }
        QGroupBox { 
            font-weight: bold; 
            font-size: 11px; 
            border: 2px solid #7B8D8E; 
            border-radius: 5px; 
            margin-top: 8px; 
            background: #4A4A4A; 
        } 
        QGroupBox::title { 
            subcontrol-origin: margin; 
            left: 8px; 
            padding: 0 2px 0 2px; 
        }
        QLineEdit { 
            background: #4A4A4A; 
            color: #FFFFFF; 
            border: 1px solid #7B8D8E; 
            border-radius: 3px; 
            padding: 3px 6px; 
            font-size: 11px; 
        }
        QPushButton {
            background: #7B8D8E;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
        }
        QPushButton:hover {
            background: #6A7D7E;
        }
        QPushButton:pressed {
            background: #5A6D6E;
        }
        QProgressBar {
            border: 1px solid #7B8D8E;
            border-radius: 3px;
            text-align: center;
            font-size: 9px;
        }
        QProgressBar::chunk {
            background: #7B8D8E;
            border-radius: 2px;
        }
    """,
    
    "light_mode": """
        QGroupBox { 
            font-weight: bold; 
            font-size: 12px; 
            border: 2px solid #28A745; 
            border-radius: 6px; 
            margin-top: 8px; 
            background: #f0fff0; 
        } 
        QGroupBox::title { 
            subcontrol-origin: margin; 
            left: 10px; 
            padding: 0 3px 0 3px; 
        }
        QLineEdit { 
            background: #ffffff; 
            color: #000000; 
            border: 1px solid #28A745; 
            border-radius: 3px; 
            padding: 3px 6px; 
            font-size: 11px; 
        }
        QPushButton {
            background: #28A745;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
        }
        QPushButton:hover {
            background: #218838;
        }
        QPushButton:pressed {
            background: #1e7e34;
        }
        QProgressBar {
            border: 1px solid #4A4A4A;
            border-radius: 3px;
            text-align: center;
            font-size: 9px;
        }
        QProgressBar::chunk {
            background: #28A745;
            border-radius: 2px;
        }
    """
}

# =============================================================================
# DATABASE CONSTANTS
# =============================================================================

# Database file names
DATABASE_FILES = {
    'complexes': 'complexes.json',
    'solids': 'solids.json', 
    'species': 'species_db.json',
    'sit_parameters': 'sit_parameters.json',
    'pitzer_parameters': 'pitzer_parameters.json',
    'bromley_parameters': 'bromley_parameters.json',
    'b_dot_parameters': 'b_dot_parameters.json'
}

# Activity model names
ACTIVITY_MODELS = ['sit', 'pitzer', 'bromley', 'b_dot']

# =============================================================================
# CALCULATION CONSTANTS
# =============================================================================

# Maximum iterations for convergence
MAX_ITERATIONS = 1000

# Convergence tolerance
TOLERANCE = 1e-10

# Minimum concentration for calculations
MIN_CONCENTRATION = 1e-20

# Maximum concentration for calculations
MAX_CONCENTRATION = 10.0

# =============================================================================
# UNIT CONVERSION FACTORS
# =============================================================================

# Conversion factors for different units
UNIT_CONVERSIONS = {
    # Concentration units
    'mg/L_to_mol/L': {},  # Will be calculated dynamically based on molecular weight
    'ppm_to_mg/L': 1.0,
    'mmol/L_to_mol/L': 0.001,
    'meq/L_to_mol/L': {},  # Will be calculated dynamically based on valence
    'ppm_CaCO3_to_mg/L': 1.0,  # For hardness as CaCO3
    
    # Temperature units
    'C_to_K': lambda x: x + 273.15,
    'K_to_C': lambda x: x - 273.15,
    
    # Pressure units
    'atm_to_Pa': 101325.0,
    'bar_to_Pa': 100000.0,
    'psi_to_Pa': 6894.76
}

# =============================================================================
# VALIDATION CONSTANTS
# =============================================================================

# Input validation ranges
VALIDATION_RANGES = {
    'temperature': (0, 100),  # °C
    'pressure': (0.1, 100),   # atm
    'pH': (0, 14),
    'concentration': (0, 1000),  # mg/L
    'ionic_strength': (0, 10),   # mol/L
    'charge_balance': (-10, 10)   # %
}

# Error messages for validation
VALIDATION_MESSAGES = {
    'temperature_out_of_range': 'Temperature must be between 0 and 100°C',
    'pressure_out_of_range': 'Pressure must be between 0.1 and 100 atm',
    'ph_out_of_range': 'pH must be between 0 and 14',
    'concentration_negative': 'Concentration cannot be negative',
    'concentration_too_high': 'Concentration is too high (>1000 mg/L)',
    'charge_balance_error': 'Charge balance error is too high (>10%)'
} 
 
    'ph_out_of_range': 'pH must be between 0 and 14',
    'concentration_negative': 'Concentration cannot be negative',
    'concentration_too_high': 'Concentration is too high (>1000 mg/L)',
    'charge_balance_error': 'Charge balance error is too high (>10%)'
} 
 
    'ph_out_of_range': 'pH must be between 0 and 14',
    'concentration_negative': 'Concentration cannot be negative',
    'concentration_too_high': 'Concentration is too high (>1000 mg/L)',
    'charge_balance_error': 'Charge balance error is too high (>10%)'
} 
 