#!/usr/bin/env python3
"""
Weak Acid Speciation Tab - QTreeWidget Implementation
====================================================

Professional tree visualization using QTreeWidget for native tree display.
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QFont, QColor, QIcon
import json
import os


class SpeciationModel(QObject):
    """Model for weak acid speciation data."""
    
    data_updated = Signal(dict)
    
    def __init__(self):
        super().__init__()
        self.weak_acid_data = {}
        self.input_conditions = {}
        self.systems_config = self._load_dynamic_systems_config()
    
    def _load_dynamic_systems_config(self):
        """Dynamically load systems configuration from pKas.json database."""
        systems_config = {}
        
        # Load pKas.json database
        pkas_path = os.path.join(os.path.dirname(__file__), '..', '..', 'databases', 'pKas.json')
        try:
            with open(pkas_path, 'r') as f:
                pkas_data = json.load(f)
            
            # System icons and colors
            system_icons = {
                'H2CO3': '🌊', 'H3PO4': '🧪', 'NH4+': '🌱', 'H3BO3': '🔬',
                'H4SiO4': '💎', 'H3AsO3': '☠️', 'HCN': '💀', 'HF': '⚡',
                'H2SO3': '🌪️', 'H2S': '💨', 'HNO2': '💣', 'CH3COOH': '🧪',
                'HCOOH': '🍯', 'HCl': '🧂', 'HNO3': '💥', 'H2SO4': '🔥',
                'HOCl': '🧴', 'H4EDTA': '🔗'
            }
            
            system_colors = {
                'H2CO3': '#3498db', 'H3PO4': '#e74c3c', 'NH4+': '#27ae60',
                'H3BO3': '#9b59b6', 'H4SiO4': '#34495e', 'H3AsO3': '#e67e22',
                'HCN': '#c0392b', 'HF': '#f39c12', 'H2SO3': '#1abc9c',
                'H2S': '#16a085', 'HNO2': '#d35400', 'CH3COOH': '#8e44ad',
                'HCOOH': '#f1c40f', 'HCl': '#95a5a6', 'HNO3': '#e74c3c',
                'H2SO4': '#c0392b', 'HOCl': '#3498db', 'H4EDTA': '#2c3e50'
            }
            
            # Generate species names mapping (matching engine's _get_acid_species_names)
            species_names_mapping = {
                'H2CO3': ['H2CO3', 'HCO3-', 'CO3--'],
                'H3PO4': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                'H2SO4': ['H2SO4', 'HSO4-', 'SO4--'],
                'H2S': ['H2S', 'HS-', 'S--'],
                'H3AsO4': ['H3AsO4', 'H2AsO4-', 'HAsO4--', 'AsO4---'],
                'H3AsO3': ['H3AsO3', 'H2AsO3-', 'HAsO3--', 'AsO3---'],
                'H4SiO4': ['H4SiO4', 'H3SiO4-', 'H2SiO4--', 'HSiO4---', 'SiO4----'],
                'H3BO3': ['H3BO3', 'H2BO3-', 'HBO3--', 'BO3---'],
                'NH4+': ['NH4+', 'NH3'],
                'HOCl': ['HOCl', 'OCl-'],
                'HCN': ['HCN', 'CN-'],
                'HF': ['HF', 'F-'],
                'H2SO3': ['H2SO3', 'HSO3-', 'SO3--'],
                'HNO2': ['HNO2', 'NO2-'],
                'CH3COOH': ['CH3COOH', 'CH3COO-'],
                'HCOOH': ['HCOOH', 'HCOO-'],
                'HCl': ['HCl', 'Cl-'],
                'HNO3': ['HNO3', 'NO3-'],
                'H4EDTA': ['H4EDTA', 'H3EDTA-', 'H2EDTA--', 'HEDTA---', 'EDTA----']
            }
            
            # Create systems configuration dynamically
            for acid_name, acid_data in pkas_data.items():
                # Get pKa values
                pka_values = []
                i = 1
                while f'pKa{i}' in acid_data:
                    pka_values.append(acid_data[f'pKa{i}'])
                    i += 1
                
                # If no numbered pKa values, try single 'pKa'
                if not pka_values and 'pKa' in acid_data:
                    pka_values.append(acid_data['pKa'])
                
                if pka_values:
                    # Get species names for this acid
                    species_names = species_names_mapping.get(acid_name, [acid_name])
                    
                    systems_config[acid_name] = {
                        'name': f'{acid_name} Species',
                        'icon': system_icons.get(acid_name, '🧪'),
                        'color': system_colors.get(acid_name, '#7f8c8d'),
                        'species': species_names,
                        'pKa': pka_values,
                        'description': f'{acid_name} dissociation system'
                    }
            
        except Exception as e:
            print(f"Warning: Could not load pKas.json: {e}")
            # Fallback to basic systems
            systems_config = {
                'H2CO3': {
                    'name': 'H2CO3 Species',
                    'icon': '🌊',
                    'color': '#3498db',
                    'species': ['H2CO3', 'HCO3-', 'CO3--'],
                    'pKa': [6.35, 10.33],
                    'description': 'CO2-H2O equilibrium system'
                },
                'H3PO4': {
                    'name': 'H3PO4 Species',
                    'icon': '🧪',
                    'color': '#e74c3c',
                    'species': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                    'pKa': [2.15, 7.20, 12.35],
                    'description': 'Phosphoric acid dissociation'
                },
                'NH4+': {
                    'name': 'NH4+ Species',
                    'icon': '🌱',
                    'color': '#27ae60',
                    'species': ['NH4+', 'NH3'],
                    'pKa': [9.25],
                    'description': 'Ammonium-ammonia equilibrium'
                }
            }
        
        return systems_config
    
    def update_data(self, results):
        """Update the model with new speciation data."""
        self.weak_acid_data = results.get('weak_acid_speciation', {})
        self.input_conditions = {
            'pH': results.get('input_data', {}).get('pH', 'N/A'),
            'temperature': results.get('input_data', {}).get('temperature', 'N/A')
        }
        self.data_updated.emit(self.get_processed_data())
    
    def get_processed_data(self):
        """Get processed data for the view."""
        processed_systems = {}
        total_concentration = sum(self.weak_acid_data.values())
        
        # Group species by their parent acid system
        species_by_system = {}
        
        # First, try to match species to known systems
        for system_key, system_info in self.systems_config.items():
            present_species = {}
            system_total = 0
            
            for species in system_info['species']:
                if species in self.weak_acid_data:
                    conc = self.weak_acid_data[species]
                    system_total += conc
                    
                    # Safely get pKa value with bounds checking
                    pka_value = None
                    try:
                        species_index = system_info['species'].index(species)
                        if species_index < len(system_info['pKa']):
                            pka_value = system_info['pKa'][species_index]
                    except (ValueError, IndexError):
                        pka_value = None
                    
                    present_species[species] = {
                        'concentration': conc,
                        'percentage': (conc / total_concentration * 100) if total_concentration > 0 else 0,
                        'pka': pka_value
                    }
            
            if present_species:
                for species_data in present_species.values():
                    species_data['system_percentage'] = (species_data['concentration'] / system_total * 100) if system_total > 0 else 0
                
                processed_systems[system_key] = {
                    'info': system_info,
                    'species': present_species,
                    'total_concentration': system_total,
                    'species_count': len(present_species)
                }
        
        # Handle any remaining species that don't match known systems
        matched_species = set()
        for system_data in processed_systems.values():
            matched_species.update(system_data['species'].keys())
        
        # Find unmatched species
        unmatched_species = set(self.weak_acid_data.keys()) - matched_species
        
        if unmatched_species:
            # Create a "Other Species" system for unmatched species
            other_species = {}
            other_total = 0
            
            for species in unmatched_species:
                conc = self.weak_acid_data[species]
                other_total += conc
                other_species[species] = {
                    'concentration': conc,
                    'percentage': (conc / total_concentration * 100) if total_concentration > 0 else 0,
                    'pka': None
                }
            
            if other_species:
                for species_data in other_species.values():
                    species_data['system_percentage'] = (species_data['concentration'] / other_total * 100) if other_total > 0 else 0
                
                processed_systems['other'] = {
                    'info': {
                        'name': 'Other Species',
                        'icon': '🔬',
                        'color': '#95a5a6',
                        'species': list(unmatched_species),
                        'pKa': [],
                        'description': 'Additional species not in main systems'
                    },
                    'species': other_species,
                    'total_concentration': other_total,
                    'species_count': len(other_species)
                }
        
        return {
            'systems': processed_systems,
            'total_species': len(self.weak_acid_data),
            'total_concentration': total_concentration,
            'input_conditions': self.input_conditions,
            'active_systems': len(processed_systems)
        }


class SpeciationTreeWidget(QTreeWidget):
    """Professional tree widget for speciation display."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the tree widget UI."""
        # Set tree properties
        self.setHeaderLabels(['Species', 'Concentration (mol/L)', 'Percentage', 'pKa'])
        self.setAlternatingRowColors(True)
        self.setRootIsDecorated(True)
        self.setExpandsOnDoubleClick(True)
        self.setSortingEnabled(True)
        
        # Style the tree
        self.setStyleSheet("""
            QTreeWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 6px;
                font-size: 11px;
                font-family: 'Arial';
            }
            QTreeWidget::item {
                padding: 4px;
                border-bottom: 1px solid #ecf0f1;
            }
            QTreeWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QTreeWidget::item:hover {
                background-color: #f8f9fa;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
                font-size: 10px;
            }
        """)
        
        # Set column widths
        self.setColumnWidth(0, 150)  # Species
        self.setColumnWidth(1, 120)  # Concentration
        self.setColumnWidth(2, 80)   # Percentage
        self.setColumnWidth(3, 60)   # pKa
    
    def populate_tree(self, data):
        """Populate the tree with speciation data."""
        self.clear()
        
        # Create root item for all systems
        root_item = QTreeWidgetItem(self)
        root_item.setText(0, "🌳 Chemical Speciation Systems")
        root_item.setExpanded(True)
        root_item.setBackground(0, QColor("#2c3e50"))
        root_item.setForeground(0, QColor("white"))
        root_item.setFont(0, QFont("Arial", 12, QFont.Bold))
        
        # Add each system
        for system_key, system_data in data['systems'].items():
            # Create system item
            system_item = QTreeWidgetItem(root_item)
            system_item.setText(0, f"{system_data['info']['icon']} {system_data['info']['name']}")
            system_item.setExpanded(True)
            
            # Style system item
            system_color = QColor(system_data['info']['color'])
            system_item.setBackground(0, system_color.lighter(90))
            system_item.setFont(0, QFont("Arial", 11, QFont.Bold))
            
            # Add species as children
            for species, species_data in system_data['species'].items():
                species_item = QTreeWidgetItem(system_item)
                
                # Set species name
                species_item.setText(0, species)
                species_item.setFont(0, QFont("Arial", 10, QFont.Bold))
                
                # Set concentration
                conc_str = f"{species_data['concentration']:.2e}"
                species_item.setText(1, conc_str)
                species_item.setFont(1, QFont("Courier New", 9))
                
                # Set percentage
                percentage_str = f"{species_data['system_percentage']:.1f}%"
                species_item.setText(2, percentage_str)
                
                # Set pKa if available
                if species_data['pka'] is not None:
                    pka_str = f"{species_data['pka']}"
                    species_item.setText(3, pka_str)
                    species_item.setToolTip(3, f"pKa value for {species}")
                
                # Color code based on system
                species_item.setBackground(0, system_color.lighter(95))
                species_item.setBackground(1, system_color.lighter(95))
                species_item.setBackground(2, system_color.lighter(95))
                species_item.setBackground(3, system_color.lighter(95))
        
        # Add summary item
        summary_item = QTreeWidgetItem(root_item)
        summary_item.setText(0, "📊 Summary Statistics")
        summary_item.setExpanded(True)
        summary_item.setBackground(0, QColor("#e74c3c").lighter(90))
        summary_item.setFont(0, QFont("Arial", 11, QFont.Bold))
        
        # Add summary details
        total_species_item = QTreeWidgetItem(summary_item)
        total_species_item.setText(0, f"Total Species: {data['total_species']}")
        total_species_item.setText(1, f"{data['total_concentration']:.2e}")
        total_species_item.setFont(0, QFont("Arial", 10))
        total_species_item.setFont(1, QFont("Courier New", 9))
        
        active_systems_item = QTreeWidgetItem(summary_item)
        active_systems_item.setText(0, f"Active Systems: {data['active_systems']}")
        active_systems_item.setFont(0, QFont("Arial", 10))
        
        # Expand all items
        self.expandAll()


class SpeciationController(QObject):
    """Controller for managing speciation interactions."""
    
    def __init__(self, model, view):
        super().__init__()
        self.model = model
        self.view = view
        self.setup_connections()
    
    def setup_connections(self):
        """Setup model-view connections."""
        self.model.data_updated.connect(self.update_view)
    
    def update_view(self, data):
        """Update the view with new data."""
        self.view.populate_tree(data)


class WeakAcidSpeciationTab(QWidget):
    """Main tab implementing QTreeWidget visualization."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Initialize MVC components
        self.model = SpeciationModel()
        self.controller = SpeciationController(self.model, self)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main tab UI."""
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Header
        header_widget = QWidget()
        header_layout = QVBoxLayout()
        header_widget.setLayout(header_layout)
        
        # Title
        title = QLabel("🌳 Weak Acid Speciation Tree")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 5px;")
        header_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Professional tree visualization using QTreeWidget")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; font-style: italic; font-size: 12px; margin: 2px;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header_widget)
        
        # Create tree widget
        self.tree_widget = SpeciationTreeWidget()
        layout.addWidget(self.tree_widget)
        
        # Status bar
        self.status_bar = QLabel("Ready")
        self.status_bar.setStyleSheet("color: #7f8c8d; font-size: 11px; padding: 8px; border-top: 1px solid #ecf0f1; background-color: #f8f9fa;")
        layout.addWidget(self.status_bar)
        
        self.setLayout(layout)
    
    def populate_tree(self, data):
        """Populate the tree with speciation data."""
        self.tree_widget.populate_tree(data)
        
        # Update status
        conditions = data['input_conditions']
        self.status_bar.setText(f"📊 pH: {conditions['pH']} | 🌡️ Temperature: {conditions['temperature']}°C | 📁 Systems: {data['active_systems']}")
    
    def update_results(self, results):
        """Update the tab with new results."""
        self.model.update_data(results)
    
    def clear_results(self):
        """Clear all results."""
        self.tree_widget.clear()
        self.status_bar.setText("Ready")

Weak Acid Speciation Tab - QTreeWidget Implementation
====================================================

Professional tree visualization using QTreeWidget for native tree display.
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QFont, QColor, QIcon
import json
import os


class SpeciationModel(QObject):
    """Model for weak acid speciation data."""
    
    data_updated = Signal(dict)
    
    def __init__(self):
        super().__init__()
        self.weak_acid_data = {}
        self.input_conditions = {}
        self.systems_config = self._load_dynamic_systems_config()
    
    def _load_dynamic_systems_config(self):
        """Dynamically load systems configuration from pKas.json database."""
        systems_config = {}
        
        # Load pKas.json database
        pkas_path = os.path.join(os.path.dirname(__file__), '..', '..', 'databases', 'pKas.json')
        try:
            with open(pkas_path, 'r') as f:
                pkas_data = json.load(f)
            
            # System icons and colors
            system_icons = {
                'H2CO3': '🌊', 'H3PO4': '🧪', 'NH4+': '🌱', 'H3BO3': '🔬',
                'H4SiO4': '💎', 'H3AsO3': '☠️', 'HCN': '💀', 'HF': '⚡',
                'H2SO3': '🌪️', 'H2S': '💨', 'HNO2': '💣', 'CH3COOH': '🧪',
                'HCOOH': '🍯', 'HCl': '🧂', 'HNO3': '💥', 'H2SO4': '🔥',
                'HOCl': '🧴', 'H4EDTA': '🔗'
            }
            
            system_colors = {
                'H2CO3': '#3498db', 'H3PO4': '#e74c3c', 'NH4+': '#27ae60',
                'H3BO3': '#9b59b6', 'H4SiO4': '#34495e', 'H3AsO3': '#e67e22',
                'HCN': '#c0392b', 'HF': '#f39c12', 'H2SO3': '#1abc9c',
                'H2S': '#16a085', 'HNO2': '#d35400', 'CH3COOH': '#8e44ad',
                'HCOOH': '#f1c40f', 'HCl': '#95a5a6', 'HNO3': '#e74c3c',
                'H2SO4': '#c0392b', 'HOCl': '#3498db', 'H4EDTA': '#2c3e50'
            }
            
            # Generate species names mapping (matching engine's _get_acid_species_names)
            species_names_mapping = {
                'H2CO3': ['H2CO3', 'HCO3-', 'CO3--'],
                'H3PO4': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                'H2SO4': ['H2SO4', 'HSO4-', 'SO4--'],
                'H2S': ['H2S', 'HS-', 'S--'],
                'H3AsO4': ['H3AsO4', 'H2AsO4-', 'HAsO4--', 'AsO4---'],
                'H3AsO3': ['H3AsO3', 'H2AsO3-', 'HAsO3--', 'AsO3---'],
                'H4SiO4': ['H4SiO4', 'H3SiO4-', 'H2SiO4--', 'HSiO4---', 'SiO4----'],
                'H3BO3': ['H3BO3', 'H2BO3-', 'HBO3--', 'BO3---'],
                'NH4+': ['NH4+', 'NH3'],
                'HOCl': ['HOCl', 'OCl-'],
                'HCN': ['HCN', 'CN-'],
                'HF': ['HF', 'F-'],
                'H2SO3': ['H2SO3', 'HSO3-', 'SO3--'],
                'HNO2': ['HNO2', 'NO2-'],
                'CH3COOH': ['CH3COOH', 'CH3COO-'],
                'HCOOH': ['HCOOH', 'HCOO-'],
                'HCl': ['HCl', 'Cl-'],
                'HNO3': ['HNO3', 'NO3-'],
                'H4EDTA': ['H4EDTA', 'H3EDTA-', 'H2EDTA--', 'HEDTA---', 'EDTA----']
            }
            
            # Create systems configuration dynamically
            for acid_name, acid_data in pkas_data.items():
                # Get pKa values
                pka_values = []
                i = 1
                while f'pKa{i}' in acid_data:
                    pka_values.append(acid_data[f'pKa{i}'])
                    i += 1
                
                # If no numbered pKa values, try single 'pKa'
                if not pka_values and 'pKa' in acid_data:
                    pka_values.append(acid_data['pKa'])
                
                if pka_values:
                    # Get species names for this acid
                    species_names = species_names_mapping.get(acid_name, [acid_name])
                    
                    systems_config[acid_name] = {
                        'name': f'{acid_name} Species',
                        'icon': system_icons.get(acid_name, '🧪'),
                        'color': system_colors.get(acid_name, '#7f8c8d'),
                        'species': species_names,
                        'pKa': pka_values,
                        'description': f'{acid_name} dissociation system'
                    }
            
        except Exception as e:
            print(f"Warning: Could not load pKas.json: {e}")
            # Fallback to basic systems
            systems_config = {
                'H2CO3': {
                    'name': 'H2CO3 Species',
                    'icon': '🌊',
                    'color': '#3498db',
                    'species': ['H2CO3', 'HCO3-', 'CO3--'],
                    'pKa': [6.35, 10.33],
                    'description': 'CO2-H2O equilibrium system'
                },
                'H3PO4': {
                    'name': 'H3PO4 Species',
                    'icon': '🧪',
                    'color': '#e74c3c',
                    'species': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                    'pKa': [2.15, 7.20, 12.35],
                    'description': 'Phosphoric acid dissociation'
                },
                'NH4+': {
                    'name': 'NH4+ Species',
                    'icon': '🌱',
                    'color': '#27ae60',
                    'species': ['NH4+', 'NH3'],
                    'pKa': [9.25],
                    'description': 'Ammonium-ammonia equilibrium'
                }
            }
        
        return systems_config
    
    def update_data(self, results):
        """Update the model with new speciation data."""
        self.weak_acid_data = results.get('weak_acid_speciation', {})
        self.input_conditions = {
            'pH': results.get('input_data', {}).get('pH', 'N/A'),
            'temperature': results.get('input_data', {}).get('temperature', 'N/A')
        }
        self.data_updated.emit(self.get_processed_data())
    
    def get_processed_data(self):
        """Get processed data for the view."""
        processed_systems = {}
        total_concentration = sum(self.weak_acid_data.values())
        
        # Group species by their parent acid system
        species_by_system = {}
        
        # First, try to match species to known systems
        for system_key, system_info in self.systems_config.items():
            present_species = {}
            system_total = 0
            
            for species in system_info['species']:
                if species in self.weak_acid_data:
                    conc = self.weak_acid_data[species]
                    system_total += conc
                    
                    # Safely get pKa value with bounds checking
                    pka_value = None
                    try:
                        species_index = system_info['species'].index(species)
                        if species_index < len(system_info['pKa']):
                            pka_value = system_info['pKa'][species_index]
                    except (ValueError, IndexError):
                        pka_value = None
                    
                    present_species[species] = {
                        'concentration': conc,
                        'percentage': (conc / total_concentration * 100) if total_concentration > 0 else 0,
                        'pka': pka_value
                    }
            
            if present_species:
                for species_data in present_species.values():
                    species_data['system_percentage'] = (species_data['concentration'] / system_total * 100) if system_total > 0 else 0
                
                processed_systems[system_key] = {
                    'info': system_info,
                    'species': present_species,
                    'total_concentration': system_total,
                    'species_count': len(present_species)
                }
        
        # Handle any remaining species that don't match known systems
        matched_species = set()
        for system_data in processed_systems.values():
            matched_species.update(system_data['species'].keys())
        
        # Find unmatched species
        unmatched_species = set(self.weak_acid_data.keys()) - matched_species
        
        if unmatched_species:
            # Create a "Other Species" system for unmatched species
            other_species = {}
            other_total = 0
            
            for species in unmatched_species:
                conc = self.weak_acid_data[species]
                other_total += conc
                other_species[species] = {
                    'concentration': conc,
                    'percentage': (conc / total_concentration * 100) if total_concentration > 0 else 0,
                    'pka': None
                }
            
            if other_species:
                for species_data in other_species.values():
                    species_data['system_percentage'] = (species_data['concentration'] / other_total * 100) if other_total > 0 else 0
                
                processed_systems['other'] = {
                    'info': {
                        'name': 'Other Species',
                        'icon': '🔬',
                        'color': '#95a5a6',
                        'species': list(unmatched_species),
                        'pKa': [],
                        'description': 'Additional species not in main systems'
                    },
                    'species': other_species,
                    'total_concentration': other_total,
                    'species_count': len(other_species)
                }
        
        return {
            'systems': processed_systems,
            'total_species': len(self.weak_acid_data),
            'total_concentration': total_concentration,
            'input_conditions': self.input_conditions,
            'active_systems': len(processed_systems)
        }


class SpeciationTreeWidget(QTreeWidget):
    """Professional tree widget for speciation display."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the tree widget UI."""
        # Set tree properties
        self.setHeaderLabels(['Species', 'Concentration (mol/L)', 'Percentage', 'pKa'])
        self.setAlternatingRowColors(True)
        self.setRootIsDecorated(True)
        self.setExpandsOnDoubleClick(True)
        self.setSortingEnabled(True)
        
        # Style the tree
        self.setStyleSheet("""
            QTreeWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 6px;
                font-size: 11px;
                font-family: 'Arial';
            }
            QTreeWidget::item {
                padding: 4px;
                border-bottom: 1px solid #ecf0f1;
            }
            QTreeWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QTreeWidget::item:hover {
                background-color: #f8f9fa;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
                font-size: 10px;
            }
        """)
        
        # Set column widths
        self.setColumnWidth(0, 150)  # Species
        self.setColumnWidth(1, 120)  # Concentration
        self.setColumnWidth(2, 80)   # Percentage
        self.setColumnWidth(3, 60)   # pKa
    
    def populate_tree(self, data):
        """Populate the tree with speciation data."""
        self.clear()
        
        # Create root item for all systems
        root_item = QTreeWidgetItem(self)
        root_item.setText(0, "🌳 Chemical Speciation Systems")
        root_item.setExpanded(True)
        root_item.setBackground(0, QColor("#2c3e50"))
        root_item.setForeground(0, QColor("white"))
        root_item.setFont(0, QFont("Arial", 12, QFont.Bold))
        
        # Add each system
        for system_key, system_data in data['systems'].items():
            # Create system item
            system_item = QTreeWidgetItem(root_item)
            system_item.setText(0, f"{system_data['info']['icon']} {system_data['info']['name']}")
            system_item.setExpanded(True)
            
            # Style system item
            system_color = QColor(system_data['info']['color'])
            system_item.setBackground(0, system_color.lighter(90))
            system_item.setFont(0, QFont("Arial", 11, QFont.Bold))
            
            # Add species as children
            for species, species_data in system_data['species'].items():
                species_item = QTreeWidgetItem(system_item)
                
                # Set species name
                species_item.setText(0, species)
                species_item.setFont(0, QFont("Arial", 10, QFont.Bold))
                
                # Set concentration
                conc_str = f"{species_data['concentration']:.2e}"
                species_item.setText(1, conc_str)
                species_item.setFont(1, QFont("Courier New", 9))
                
                # Set percentage
                percentage_str = f"{species_data['system_percentage']:.1f}%"
                species_item.setText(2, percentage_str)
                
                # Set pKa if available
                if species_data['pka'] is not None:
                    pka_str = f"{species_data['pka']}"
                    species_item.setText(3, pka_str)
                    species_item.setToolTip(3, f"pKa value for {species}")
                
                # Color code based on system
                species_item.setBackground(0, system_color.lighter(95))
                species_item.setBackground(1, system_color.lighter(95))
                species_item.setBackground(2, system_color.lighter(95))
                species_item.setBackground(3, system_color.lighter(95))
        
        # Add summary item
        summary_item = QTreeWidgetItem(root_item)
        summary_item.setText(0, "📊 Summary Statistics")
        summary_item.setExpanded(True)
        summary_item.setBackground(0, QColor("#e74c3c").lighter(90))
        summary_item.setFont(0, QFont("Arial", 11, QFont.Bold))
        
        # Add summary details
        total_species_item = QTreeWidgetItem(summary_item)
        total_species_item.setText(0, f"Total Species: {data['total_species']}")
        total_species_item.setText(1, f"{data['total_concentration']:.2e}")
        total_species_item.setFont(0, QFont("Arial", 10))
        total_species_item.setFont(1, QFont("Courier New", 9))
        
        active_systems_item = QTreeWidgetItem(summary_item)
        active_systems_item.setText(0, f"Active Systems: {data['active_systems']}")
        active_systems_item.setFont(0, QFont("Arial", 10))
        
        # Expand all items
        self.expandAll()


class SpeciationController(QObject):
    """Controller for managing speciation interactions."""
    
    def __init__(self, model, view):
        super().__init__()
        self.model = model
        self.view = view
        self.setup_connections()
    
    def setup_connections(self):
        """Setup model-view connections."""
        self.model.data_updated.connect(self.update_view)
    
    def update_view(self, data):
        """Update the view with new data."""
        self.view.populate_tree(data)


class WeakAcidSpeciationTab(QWidget):
    """Main tab implementing QTreeWidget visualization."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Initialize MVC components
        self.model = SpeciationModel()
        self.controller = SpeciationController(self.model, self)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main tab UI."""
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Header
        header_widget = QWidget()
        header_layout = QVBoxLayout()
        header_widget.setLayout(header_layout)
        
        # Title
        title = QLabel("🌳 Weak Acid Speciation Tree")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 5px;")
        header_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Professional tree visualization using QTreeWidget")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; font-style: italic; font-size: 12px; margin: 2px;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header_widget)
        
        # Create tree widget
        self.tree_widget = SpeciationTreeWidget()
        layout.addWidget(self.tree_widget)
        
        # Status bar
        self.status_bar = QLabel("Ready")
        self.status_bar.setStyleSheet("color: #7f8c8d; font-size: 11px; padding: 8px; border-top: 1px solid #ecf0f1; background-color: #f8f9fa;")
        layout.addWidget(self.status_bar)
        
        self.setLayout(layout)
    
    def populate_tree(self, data):
        """Populate the tree with speciation data."""
        self.tree_widget.populate_tree(data)
        
        # Update status
        conditions = data['input_conditions']
        self.status_bar.setText(f"📊 pH: {conditions['pH']} | 🌡️ Temperature: {conditions['temperature']}°C | 📁 Systems: {data['active_systems']}")
    
    def update_results(self, results):
        """Update the tab with new results."""
        self.model.update_data(results)
    
    def clear_results(self):
        """Clear all results."""
        self.tree_widget.clear()
        self.status_bar.setText("Ready")

Weak Acid Speciation Tab - QTreeWidget Implementation
====================================================

Professional tree visualization using QTreeWidget for native tree display.
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QFont, QColor, QIcon
import json
import os


class SpeciationModel(QObject):
    """Model for weak acid speciation data."""
    
    data_updated = Signal(dict)
    
    def __init__(self):
        super().__init__()
        self.weak_acid_data = {}
        self.input_conditions = {}
        self.systems_config = self._load_dynamic_systems_config()
    
    def _load_dynamic_systems_config(self):
        """Dynamically load systems configuration from pKas.json database."""
        systems_config = {}
        
        # Load pKas.json database
        pkas_path = os.path.join(os.path.dirname(__file__), '..', '..', 'databases', 'pKas.json')
        try:
            with open(pkas_path, 'r') as f:
                pkas_data = json.load(f)
            
            # System icons and colors
            system_icons = {
                'H2CO3': '🌊', 'H3PO4': '🧪', 'NH4+': '🌱', 'H3BO3': '🔬',
                'H4SiO4': '💎', 'H3AsO3': '☠️', 'HCN': '💀', 'HF': '⚡',
                'H2SO3': '🌪️', 'H2S': '💨', 'HNO2': '💣', 'CH3COOH': '🧪',
                'HCOOH': '🍯', 'HCl': '🧂', 'HNO3': '💥', 'H2SO4': '🔥',
                'HOCl': '🧴', 'H4EDTA': '🔗'
            }
            
            system_colors = {
                'H2CO3': '#3498db', 'H3PO4': '#e74c3c', 'NH4+': '#27ae60',
                'H3BO3': '#9b59b6', 'H4SiO4': '#34495e', 'H3AsO3': '#e67e22',
                'HCN': '#c0392b', 'HF': '#f39c12', 'H2SO3': '#1abc9c',
                'H2S': '#16a085', 'HNO2': '#d35400', 'CH3COOH': '#8e44ad',
                'HCOOH': '#f1c40f', 'HCl': '#95a5a6', 'HNO3': '#e74c3c',
                'H2SO4': '#c0392b', 'HOCl': '#3498db', 'H4EDTA': '#2c3e50'
            }
            
            # Generate species names mapping (matching engine's _get_acid_species_names)
            species_names_mapping = {
                'H2CO3': ['H2CO3', 'HCO3-', 'CO3--'],
                'H3PO4': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                'H2SO4': ['H2SO4', 'HSO4-', 'SO4--'],
                'H2S': ['H2S', 'HS-', 'S--'],
                'H3AsO4': ['H3AsO4', 'H2AsO4-', 'HAsO4--', 'AsO4---'],
                'H3AsO3': ['H3AsO3', 'H2AsO3-', 'HAsO3--', 'AsO3---'],
                'H4SiO4': ['H4SiO4', 'H3SiO4-', 'H2SiO4--', 'HSiO4---', 'SiO4----'],
                'H3BO3': ['H3BO3', 'H2BO3-', 'HBO3--', 'BO3---'],
                'NH4+': ['NH4+', 'NH3'],
                'HOCl': ['HOCl', 'OCl-'],
                'HCN': ['HCN', 'CN-'],
                'HF': ['HF', 'F-'],
                'H2SO3': ['H2SO3', 'HSO3-', 'SO3--'],
                'HNO2': ['HNO2', 'NO2-'],
                'CH3COOH': ['CH3COOH', 'CH3COO-'],
                'HCOOH': ['HCOOH', 'HCOO-'],
                'HCl': ['HCl', 'Cl-'],
                'HNO3': ['HNO3', 'NO3-'],
                'H4EDTA': ['H4EDTA', 'H3EDTA-', 'H2EDTA--', 'HEDTA---', 'EDTA----']
            }
            
            # Create systems configuration dynamically
            for acid_name, acid_data in pkas_data.items():
                # Get pKa values
                pka_values = []
                i = 1
                while f'pKa{i}' in acid_data:
                    pka_values.append(acid_data[f'pKa{i}'])
                    i += 1
                
                # If no numbered pKa values, try single 'pKa'
                if not pka_values and 'pKa' in acid_data:
                    pka_values.append(acid_data['pKa'])
                
                if pka_values:
                    # Get species names for this acid
                    species_names = species_names_mapping.get(acid_name, [acid_name])
                    
                    systems_config[acid_name] = {
                        'name': f'{acid_name} Species',
                        'icon': system_icons.get(acid_name, '🧪'),
                        'color': system_colors.get(acid_name, '#7f8c8d'),
                        'species': species_names,
                        'pKa': pka_values,
                        'description': f'{acid_name} dissociation system'
                    }
            
        except Exception as e:
            print(f"Warning: Could not load pKas.json: {e}")
            # Fallback to basic systems
            systems_config = {
                'H2CO3': {
                    'name': 'H2CO3 Species',
                    'icon': '🌊',
                    'color': '#3498db',
                    'species': ['H2CO3', 'HCO3-', 'CO3--'],
                    'pKa': [6.35, 10.33],
                    'description': 'CO2-H2O equilibrium system'
                },
                'H3PO4': {
                    'name': 'H3PO4 Species',
                    'icon': '🧪',
                    'color': '#e74c3c',
                    'species': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                    'pKa': [2.15, 7.20, 12.35],
                    'description': 'Phosphoric acid dissociation'
                },
                'NH4+': {
                    'name': 'NH4+ Species',
                    'icon': '🌱',
                    'color': '#27ae60',
                    'species': ['NH4+', 'NH3'],
                    'pKa': [9.25],
                    'description': 'Ammonium-ammonia equilibrium'
                }
            }
        
        return systems_config
    
    def update_data(self, results):
        """Update the model with new speciation data."""
        self.weak_acid_data = results.get('weak_acid_speciation', {})
        self.input_conditions = {
            'pH': results.get('input_data', {}).get('pH', 'N/A'),
            'temperature': results.get('input_data', {}).get('temperature', 'N/A')
        }
        self.data_updated.emit(self.get_processed_data())
    
    def get_processed_data(self):
        """Get processed data for the view."""
        processed_systems = {}
        total_concentration = sum(self.weak_acid_data.values())
        
        # Group species by their parent acid system
        species_by_system = {}
        
        # First, try to match species to known systems
        for system_key, system_info in self.systems_config.items():
            present_species = {}
            system_total = 0
            
            for species in system_info['species']:
                if species in self.weak_acid_data:
                    conc = self.weak_acid_data[species]
                    system_total += conc
                    
                    # Safely get pKa value with bounds checking
                    pka_value = None
                    try:
                        species_index = system_info['species'].index(species)
                        if species_index < len(system_info['pKa']):
                            pka_value = system_info['pKa'][species_index]
                    except (ValueError, IndexError):
                        pka_value = None
                    
                    present_species[species] = {
                        'concentration': conc,
                        'percentage': (conc / total_concentration * 100) if total_concentration > 0 else 0,
                        'pka': pka_value
                    }
            
            if present_species:
                for species_data in present_species.values():
                    species_data['system_percentage'] = (species_data['concentration'] / system_total * 100) if system_total > 0 else 0
                
                processed_systems[system_key] = {
                    'info': system_info,
                    'species': present_species,
                    'total_concentration': system_total,
                    'species_count': len(present_species)
                }
        
        # Handle any remaining species that don't match known systems
        matched_species = set()
        for system_data in processed_systems.values():
            matched_species.update(system_data['species'].keys())
        
        # Find unmatched species
        unmatched_species = set(self.weak_acid_data.keys()) - matched_species
        
        if unmatched_species:
            # Create a "Other Species" system for unmatched species
            other_species = {}
            other_total = 0
            
            for species in unmatched_species:
                conc = self.weak_acid_data[species]
                other_total += conc
                other_species[species] = {
                    'concentration': conc,
                    'percentage': (conc / total_concentration * 100) if total_concentration > 0 else 0,
                    'pka': None
                }
            
            if other_species:
                for species_data in other_species.values():
                    species_data['system_percentage'] = (species_data['concentration'] / other_total * 100) if other_total > 0 else 0
                
                processed_systems['other'] = {
                    'info': {
                        'name': 'Other Species',
                        'icon': '🔬',
                        'color': '#95a5a6',
                        'species': list(unmatched_species),
                        'pKa': [],
                        'description': 'Additional species not in main systems'
                    },
                    'species': other_species,
                    'total_concentration': other_total,
                    'species_count': len(other_species)
                }
        
        return {
            'systems': processed_systems,
            'total_species': len(self.weak_acid_data),
            'total_concentration': total_concentration,
            'input_conditions': self.input_conditions,
            'active_systems': len(processed_systems)
        }


class SpeciationTreeWidget(QTreeWidget):
    """Professional tree widget for speciation display."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the tree widget UI."""
        # Set tree properties
        self.setHeaderLabels(['Species', 'Concentration (mol/L)', 'Percentage', 'pKa'])
        self.setAlternatingRowColors(True)
        self.setRootIsDecorated(True)
        self.setExpandsOnDoubleClick(True)
        self.setSortingEnabled(True)
        
        # Style the tree
        self.setStyleSheet("""
            QTreeWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 6px;
                font-size: 11px;
                font-family: 'Arial';
            }
            QTreeWidget::item {
                padding: 4px;
                border-bottom: 1px solid #ecf0f1;
            }
            QTreeWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QTreeWidget::item:hover {
                background-color: #f8f9fa;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
                font-size: 10px;
            }
        """)
        
        # Set column widths
        self.setColumnWidth(0, 150)  # Species
        self.setColumnWidth(1, 120)  # Concentration
        self.setColumnWidth(2, 80)   # Percentage
        self.setColumnWidth(3, 60)   # pKa
    
    def populate_tree(self, data):
        """Populate the tree with speciation data."""
        self.clear()
        
        # Create root item for all systems
        root_item = QTreeWidgetItem(self)
        root_item.setText(0, "🌳 Chemical Speciation Systems")
        root_item.setExpanded(True)
        root_item.setBackground(0, QColor("#2c3e50"))
        root_item.setForeground(0, QColor("white"))
        root_item.setFont(0, QFont("Arial", 12, QFont.Bold))
        
        # Add each system
        for system_key, system_data in data['systems'].items():
            # Create system item
            system_item = QTreeWidgetItem(root_item)
            system_item.setText(0, f"{system_data['info']['icon']} {system_data['info']['name']}")
            system_item.setExpanded(True)
            
            # Style system item
            system_color = QColor(system_data['info']['color'])
            system_item.setBackground(0, system_color.lighter(90))
            system_item.setFont(0, QFont("Arial", 11, QFont.Bold))
            
            # Add species as children
            for species, species_data in system_data['species'].items():
                species_item = QTreeWidgetItem(system_item)
                
                # Set species name
                species_item.setText(0, species)
                species_item.setFont(0, QFont("Arial", 10, QFont.Bold))
                
                # Set concentration
                conc_str = f"{species_data['concentration']:.2e}"
                species_item.setText(1, conc_str)
                species_item.setFont(1, QFont("Courier New", 9))
                
                # Set percentage
                percentage_str = f"{species_data['system_percentage']:.1f}%"
                species_item.setText(2, percentage_str)
                
                # Set pKa if available
                if species_data['pka'] is not None:
                    pka_str = f"{species_data['pka']}"
                    species_item.setText(3, pka_str)
                    species_item.setToolTip(3, f"pKa value for {species}")
                
                # Color code based on system
                species_item.setBackground(0, system_color.lighter(95))
                species_item.setBackground(1, system_color.lighter(95))
                species_item.setBackground(2, system_color.lighter(95))
                species_item.setBackground(3, system_color.lighter(95))
        
        # Add summary item
        summary_item = QTreeWidgetItem(root_item)
        summary_item.setText(0, "📊 Summary Statistics")
        summary_item.setExpanded(True)
        summary_item.setBackground(0, QColor("#e74c3c").lighter(90))
        summary_item.setFont(0, QFont("Arial", 11, QFont.Bold))
        
        # Add summary details
        total_species_item = QTreeWidgetItem(summary_item)
        total_species_item.setText(0, f"Total Species: {data['total_species']}")
        total_species_item.setText(1, f"{data['total_concentration']:.2e}")
        total_species_item.setFont(0, QFont("Arial", 10))
        total_species_item.setFont(1, QFont("Courier New", 9))
        
        active_systems_item = QTreeWidgetItem(summary_item)
        active_systems_item.setText(0, f"Active Systems: {data['active_systems']}")
        active_systems_item.setFont(0, QFont("Arial", 10))
        
        # Expand all items
        self.expandAll()


class SpeciationController(QObject):
    """Controller for managing speciation interactions."""
    
    def __init__(self, model, view):
        super().__init__()
        self.model = model
        self.view = view
        self.setup_connections()
    
    def setup_connections(self):
        """Setup model-view connections."""
        self.model.data_updated.connect(self.update_view)
    
    def update_view(self, data):
        """Update the view with new data."""
        self.view.populate_tree(data)


class WeakAcidSpeciationTab(QWidget):
    """Main tab implementing QTreeWidget visualization."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Initialize MVC components
        self.model = SpeciationModel()
        self.controller = SpeciationController(self.model, self)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main tab UI."""
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Header
        header_widget = QWidget()
        header_layout = QVBoxLayout()
        header_widget.setLayout(header_layout)
        
        # Title
        title = QLabel("🌳 Weak Acid Speciation Tree")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 5px;")
        header_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Professional tree visualization using QTreeWidget")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; font-style: italic; font-size: 12px; margin: 2px;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header_widget)
        
        # Create tree widget
        self.tree_widget = SpeciationTreeWidget()
        layout.addWidget(self.tree_widget)
        
        # Status bar
        self.status_bar = QLabel("Ready")
        self.status_bar.setStyleSheet("color: #7f8c8d; font-size: 11px; padding: 8px; border-top: 1px solid #ecf0f1; background-color: #f8f9fa;")
        layout.addWidget(self.status_bar)
        
        self.setLayout(layout)
    
    def populate_tree(self, data):
        """Populate the tree with speciation data."""
        self.tree_widget.populate_tree(data)
        
        # Update status
        conditions = data['input_conditions']
        self.status_bar.setText(f"📊 pH: {conditions['pH']} | 🌡️ Temperature: {conditions['temperature']}°C | 📁 Systems: {data['active_systems']}")
    
    def update_results(self, results):
        """Update the tab with new results."""
        self.model.update_data(results)
    
    def clear_results(self):
        """Clear all results."""
        self.tree_widget.clear()
        self.status_bar.setText("Ready")
