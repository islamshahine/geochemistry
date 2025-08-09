#!/usr/bin/env python3
"""
Charge Balance Widget for Geochemical Calculations
================================================

This widget provides charge balance calculation and automatic adjustment options
for cations (Na+, Ca++) and anions (Cl-, HCO3-, SO4--) to achieve proper
charge balance in geochemical calculations.
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, 
                              QLabel, QPushButton, QFrame, QGridLayout)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont, QPalette, QColor
import math

class ChargeBalanceWidget(QWidget):
    """Widget for calculating and adjusting charge balance."""
    
    # Signal emitted when charge balance is adjusted
    charge_adjusted = Signal(str, float)  # species, new_value
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ion_widgets = {}  # Reference to ion input widgets
        self.setup_ui()
        
    def setup_ui(self):
        """Create the charge balance interface with side-by-side layout."""
        layout = QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)  # Reduced margins
        layout.setSpacing(3)  # Reduced spacing
        
        # Title
        title = QLabel("Charge Balance")
        title.setStyleSheet("""
            font-size: 10px;
            font-weight: bold;
            color: #2c3e50;
            padding: 2px;
        """)
        layout.addWidget(title)
        
        # Horizontal layout for balance and adjustment sections
        horizontal_layout = QHBoxLayout()
        horizontal_layout.setSpacing(6)  # Space between sections
        
        # Charge balance display (left side)
        self.create_balance_display(horizontal_layout)
        
        # Adjustment buttons (right side)
        self.create_adjustment_buttons(horizontal_layout)
        
        layout.addLayout(horizontal_layout)
        
        self.setLayout(layout)
        
    def create_balance_display(self, parent_layout):
        """Create the charge balance display section."""
        balance_group = QGroupBox("Balance")
        balance_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #34495e;
                border-radius: 3px;
                margin-top: 4px;
                padding-top: 4px;
                min-width: 120px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 6px;
                padding: 0 3px 0 3px;
                color: #34495e;
                font-size: 9px;
            }
        """)
        
        balance_layout = QGridLayout()
        balance_layout.setSpacing(2)  # Reduced spacing
        balance_layout.setContentsMargins(4, 4, 4, 4)  # Minimal margins
        
        # Cations section
        cations_label = QLabel("Cations:")
        cations_label.setStyleSheet("font-weight: bold; color: #3498db; font-size: 8px;")
        self.cations_total_label = QLabel("0.000")
        self.cations_total_label.setStyleSheet("font-weight: bold; color: #3498db; font-size: 8px;")
        
        # Anions section
        anions_label = QLabel("Anions:")
        anions_label.setStyleSheet("font-weight: bold; color: #e74c3c; font-size: 8px;")
        self.anions_total_label = QLabel("0.000")
        self.anions_total_label.setStyleSheet("font-weight: bold; color: #e74c3c; font-size: 8px;")
        
        # Balance section
        balance_label = QLabel("Balance:")
        balance_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 8px;")
        self.balance_label = QLabel("0.000")
        self.balance_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 8px;")
        
        # Error section
        error_label = QLabel("Error:")
        error_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 8px;")
        self.error_label = QLabel("0.00%")
        self.error_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 8px;")
        
        # Status section
        self.status_label = QLabel("Balanced")
        self.status_label.setStyleSheet("""
            font-weight: bold;
            color: #27ae60;
            font-size: 8px;
            padding: 1px 4px;
            background-color: #d5f4e6;
            border-radius: 2px;
        """)
        
        # Add widgets to grid layout
        balance_layout.addWidget(cations_label, 0, 0)
        balance_layout.addWidget(self.cations_total_label, 0, 1)
        balance_layout.addWidget(anions_label, 1, 0)
        balance_layout.addWidget(self.anions_total_label, 1, 1)
        balance_layout.addWidget(balance_label, 2, 0)
        balance_layout.addWidget(self.balance_label, 2, 1)
        balance_layout.addWidget(error_label, 3, 0)
        balance_layout.addWidget(self.error_label, 3, 1)
        balance_layout.addWidget(self.status_label, 4, 0, 1, 2)  # Span 2 columns
        
        balance_group.setLayout(balance_layout)
        parent_layout.addWidget(balance_group)
        
    def create_adjustment_buttons(self, parent_layout):
        """Create the adjustment buttons section."""
        adjust_group = QGroupBox("Adjust")
        adjust_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #34495e;
                border-radius: 3px;
                margin-top: 4px;
                padding-top: 4px;
                min-width: 120px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 6px;
                padding: 0 3px 0 3px;
                color: #34495e;
                font-size: 9px;
            }
        """)
        
        adjust_layout = QVBoxLayout()
        adjust_layout.setSpacing(2)  # Reduced spacing
        adjust_layout.setContentsMargins(4, 4, 4, 4)  # Minimal margins
        
        # Add cations section
        add_cations_label = QLabel("Add Cations:")
        add_cations_label.setStyleSheet("font-weight: bold; color: #3498db; font-size: 8px;")
        adjust_layout.addWidget(add_cations_label)
        
        cations_buttons_layout = QHBoxLayout()
        cations_buttons_layout.setSpacing(2)  # Minimal spacing
        
        self.na_button = QPushButton("Na+")
        self.na_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 2px 6px;
                font-size: 7px;
                font-weight: bold;
                border-radius: 2px;
                min-width: 30px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.na_button.clicked.connect(lambda: self.adjust_charge("Na"))
        
        self.ca_button = QPushButton("Ca++")
        self.ca_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 2px 6px;
                font-size: 7px;
                font-weight: bold;
                border-radius: 2px;
                min-width: 30px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.ca_button.clicked.connect(lambda: self.adjust_charge("Ca"))
        
        cations_buttons_layout.addWidget(self.na_button)
        cations_buttons_layout.addWidget(self.ca_button)
        cations_buttons_layout.addStretch()
        
        adjust_layout.addLayout(cations_buttons_layout)
        
        # Add anions section
        add_anions_label = QLabel("Add Anions:")
        add_anions_label.setStyleSheet("font-weight: bold; color: #e74c3c; font-size: 8px;")
        adjust_layout.addWidget(add_anions_label)
        
        anions_buttons_layout = QHBoxLayout()
        anions_buttons_layout.setSpacing(2)  # Minimal spacing
        
        self.cl_button = QPushButton("Cl-")
        self.cl_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 2px 6px;
                font-size: 7px;
                font-weight: bold;
                border-radius: 2px;
                min-width: 30px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.cl_button.clicked.connect(lambda: self.adjust_charge("Cl"))
        
        self.hco3_button = QPushButton("HCO3-")
        self.hco3_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 2px 6px;
                font-size: 7px;
                font-weight: bold;
                border-radius: 2px;
                min-width: 30px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.hco3_button.clicked.connect(lambda: self.adjust_charge("total [HCO3]"))
        
        self.so4_button = QPushButton("SO4--")
        self.so4_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 2px 6px;
                font-size: 7px;
                font-weight: bold;
                border-radius: 2px;
                min-width: 30px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.so4_button.clicked.connect(lambda: self.adjust_charge("Total [SO4]"))
        
        anions_buttons_layout.addWidget(self.cl_button)
        anions_buttons_layout.addWidget(self.hco3_button)
        anions_buttons_layout.addWidget(self.so4_button)
        anions_buttons_layout.addStretch()
        
        adjust_layout.addLayout(anions_buttons_layout)
        
        adjust_group.setLayout(adjust_layout)
        parent_layout.addWidget(adjust_group)
        
    def set_ion_widgets(self, ion_widgets):
        """Set reference to ion input widgets."""
        self.ion_widgets = ion_widgets
        
    def calculate_charge_balance(self):
        """Calculate and display charge balance."""
        if not self.ion_widgets:
            return
            
        # Get unit converter
        from core.unit_converter import get_unit_converter
        unit_converter = get_unit_converter()
        
        # Calculate cations and anions
        cations = {}
        anions = {}
        
        for ion_name, widget in self.ion_widgets.items():
            # Get mol/L value using the silent method to avoid triggering signals
            try:
                mol_l_value = widget._get_mol_l_value_silent()
            except (ValueError, AttributeError):
                mol_l_value = 0.0
                
            if mol_l_value > 0:
                # Convert to meq/L
                meq_l_value = unit_converter.convert_concentration(
                    mol_l_value, 'mol/L', 'meq/L', ion_name
                )
                
                # Determine if cation or anion
                charge = unit_converter.valence.get(ion_name, 0)
                if charge > 0:  # Cation
                    cations[ion_name] = meq_l_value
                elif charge < 0:  # Anion
                    anions[ion_name] = abs(meq_l_value)  # Store as positive for calculation
        
        # Calculate totals (both as positive values)
        total_cations = sum(cations.values())
        total_anions = sum(anions.values())
        
        # Calculate charge balance (cations - anions)
        # If cations = +10 meq/L and anions = -4 meq/L, then balance = +10 - 4 = +6 meq/L
        charge_balance = total_cations - total_anions
        
        # Calculate error percentage based on total charge
        total_charge = total_cations + total_anions
        if total_charge > 0:
            error_percent = (abs(charge_balance) / total_charge) * 100
        else:
            error_percent = 0.0
        
        # Update display
        self.cations_total_label.setText(f"{total_cations:.3f}")
        self.anions_total_label.setText(f"{total_anions:.3f}")
        self.balance_label.setText(f"{charge_balance:.3f}")
        self.error_label.setText(f"{error_percent:.2f}%")
        
        # Update status and button states
        self.update_status_and_buttons(charge_balance, error_percent)
        
    def update_status_and_buttons(self, charge_balance, error_percent):
        """Update status display and enable/disable adjustment buttons."""
        # Update status label
        if abs(error_percent) <= 5.0:
            self.status_label.setText("Balanced")
            self.status_label.setStyleSheet("""
                font-weight: bold;
                color: #27ae60;
                font-size: 8px;
                padding: 1px 4px;
                background-color: #d5f4e6;
                border-radius: 2px;
            """)
        else:
            self.status_label.setText("Unbalanced")
            self.status_label.setStyleSheet("""
                font-weight: bold;
                color: #e74c3c;
                font-size: 8px;
                padding: 1px 4px;
                background-color: #fadbd8;
                border-radius: 2px;
            """)
        
        # Enable/disable adjustment buttons based on charge balance
        if charge_balance < -0.001:  # Anions > Cations, need to add cations
            self.na_button.setEnabled(True)
            self.ca_button.setEnabled(True)
            self.cl_button.setEnabled(False)
            self.hco3_button.setEnabled(False)
            self.so4_button.setEnabled(False)
        elif charge_balance > 0.001:  # Cations > Anions, need to add anions
            self.na_button.setEnabled(False)
            self.ca_button.setEnabled(False)
            self.cl_button.setEnabled(True)
            self.hco3_button.setEnabled(True)
            self.so4_button.setEnabled(True)
        else:
            # Balanced - disable all buttons
            self.na_button.setEnabled(False)
            self.ca_button.setEnabled(False)
            self.cl_button.setEnabled(False)
            self.hco3_button.setEnabled(False)
            self.so4_button.setEnabled(False)
        
    def adjust_charge(self, species):
        """Adjust charge balance by adding the difference to the selected species."""
        print(f"Adjusting charge for species: {species}")  # Debug
        
        if not self.ion_widgets:
            print("No ion widgets available")  # Debug
            return
            
        # Get current charge balance
        cations = {}
        anions = {}
        
        for ion_name, widget in self.ion_widgets.items():
            mol_l_value = widget.get_mol_l_value()
            if mol_l_value > 0:
                meq_l_value = self._convert_to_meq_l(mol_l_value, ion_name)
                charge = self._get_ion_charge(ion_name)
                if charge > 0:  # Cation
                    cations[ion_name] = meq_l_value
                elif charge < 0:  # Anion
                    anions[ion_name] = abs(meq_l_value)  # Store as positive for calculation
        
        total_cations = sum(cations.values())
        total_anions = sum(anions.values())
        charge_balance = total_cations - total_anions
        
        print(f"Current charge balance: {charge_balance}")  # Debug
        print(f"Available ions: {list(self.ion_widgets.keys())}")  # Debug
        
        # Calculate the adjustment amount (absolute value of charge balance)
        adjustment_amount = abs(charge_balance)
        
        # Find the target species in ion_widgets
        target_species = None
        
        # First try exact match
        if species in self.ion_widgets:
            target_species = species
            print(f"Found exact match: {target_species}")  # Debug
        else:
            # Try normalized match
            for ion_name in self.ion_widgets.keys():
                if self._normalize_ion_name(ion_name) == self._normalize_ion_name(species):
                    target_species = ion_name
                    print(f"Found normalized match: {target_species}")  # Debug
                    break
        
        if not target_species:
            print(f"Species {species} not found in ion widgets")  # Debug
            return  # Species not found
        
        # Get current value of the target species
        current_mol_l = self.ion_widgets[target_species].get_mol_l_value()
        current_meq_l = self._convert_to_meq_l(current_mol_l, target_species)
        
        print(f"Current {target_species}: {current_mol_l} mol/L = {current_meq_l} meq/L")  # Debug
        
        # Calculate new meq/L value
        if charge_balance < 0:  # Anions > Cations, need to add cations
            if self._get_ion_charge(target_species) > 0:  # Target is cation
                new_meq_l = current_meq_l + adjustment_amount
                print(f"Adding {adjustment_amount} meq/L to cation {target_species}")  # Debug
            else:  # Target is anion, shouldn't happen for cation adjustment
                print(f"Target {target_species} is anion but trying to add cation")  # Debug
                return
        else:  # Cations > Anions, need to add anions
            if self._get_ion_charge(target_species) < 0:  # Target is anion
                new_meq_l = current_meq_l + adjustment_amount
                print(f"Adding {adjustment_amount} meq/L to anion {target_species}")  # Debug
            else:  # Target is cation, shouldn't happen for anion adjustment
                print(f"Target {target_species} is cation but trying to add anion")  # Debug
                return
        
        # Convert new meq/L to mol/L
        new_mol_l = self._convert_meq_l_to_mol_l(new_meq_l, target_species)
        
        print(f"New {target_species}: {new_mol_l} mol/L = {new_meq_l} meq/L")  # Debug
        
        # Update the ion widget with new value
        self.ion_widgets[target_species].set_mol_l_value(new_mol_l)
        
        # Recalculate charge balance
        self.calculate_charge_balance()
        
        # Emit signal for GUI update
        self.charge_adjusted.emit(target_species, new_mol_l)
        
        print(f"Charge adjustment completed for {target_species}")  # Debug
    
    def _convert_to_meq_l(self, mol_l_value, ion_name):
        """Convert mol/L to meq/L for a given ion."""
        charge = self._get_ion_charge(ion_name)
        return mol_l_value * abs(charge) * 1000  # Convert to meq/L
    
    def _convert_meq_l_to_mol_l(self, meq_l_value, ion_name):
        """Convert meq/L to mol/L for a given ion."""
        charge = self._get_ion_charge(ion_name)
        return meq_l_value / (abs(charge) * 1000)  # Convert to mol/L
    
    def _get_ion_charge(self, ion_name):
        """Get the charge of an ion."""
        # Define ion charges
        ion_charges = {
            # Cations
            'Na+': 1, 'Na': 1, 'K+': 1, 'K': 1, 'Ca++': 2, 'Ca': 2, 'Ca+++': 3,
            'Mg++': 2, 'Mg': 2, 'Sr++': 2, 'Sr': 2, 'total [NH4]': 1, 'NH4+': 1,
            'Fe++': 2, 'Fe+++': 3, 'Al+++': 3, 'Co': 2, 'Cd': 2, 'Mn': 2, 'Ni': 2,
            # Anions
            'Cl-': -1, 'Cl': -1, 'Br-': -1, 'Br': -1, 'NO3-': -1, 'NO3': -1,
            'total [HCO3]': -1, 'HCO3-': -1, 'Total [SO4]': -2, 'SO4--': -2,
            'total[PO4]': -3, 'PO4---': -3, 'total [S--]': -2, 'S--': -2,
            'total[CN]': -1, 'CN-': -1, 'Total[SO3]': -2, 'SO3--': -2,
            'Total[F]': -1, 'F-': -1, 'total[Si]': -4, 'Si----': -4,
            'Total[B]': -3, 'B---': -3, 'Total[ClO]': -1, 'ClO-': -1,
            'Total[AsO4]': -5, 'AsO4-----': -5, 'Total[NO2]': -1, 'NO2-': -1,
            'MnO4': -1, 'MnO4-': -1
        }
        
        # Try exact match first
        if ion_name in ion_charges:
            return ion_charges[ion_name]
        
        # Try normalized name
        normalized_name = self._normalize_ion_name(ion_name)
        if normalized_name in ion_charges:
            return ion_charges[normalized_name]
        
        # Default to 0 if not found
        return 0
    
    def _normalize_ion_name(self, ion_name):
        """Normalize ion name for comparison."""
        # Remove common prefixes/suffixes and normalize
        normalized = ion_name.replace('total ', '').replace('Total ', '')
        normalized = normalized.replace('[', '').replace(']', '')
        return normalized 
        # Calculate the adjustment amount (absolute value of charge balance)
        adjustment_amount = abs(charge_balance)
        
        # Find the target species in ion_widgets
        target_species = None
        
        # First try exact match
        if species in self.ion_widgets:
            target_species = species
            print(f"Found exact match: {target_species}")  # Debug
        else:
            # Try normalized match
            for ion_name in self.ion_widgets.keys():
                if self._normalize_ion_name(ion_name) == self._normalize_ion_name(species):
                    target_species = ion_name
                    print(f"Found normalized match: {target_species}")  # Debug
                    break
        
        if not target_species:
            print(f"Species {species} not found in ion widgets")  # Debug
            return  # Species not found
        
        # Get current value of the target species
        current_mol_l = self.ion_widgets[target_species].get_mol_l_value()
        current_meq_l = self._convert_to_meq_l(current_mol_l, target_species)
        
        print(f"Current {target_species}: {current_mol_l} mol/L = {current_meq_l} meq/L")  # Debug
        
        # Calculate new meq/L value
        if charge_balance < 0:  # Anions > Cations, need to add cations
            if self._get_ion_charge(target_species) > 0:  # Target is cation
                new_meq_l = current_meq_l + adjustment_amount
                print(f"Adding {adjustment_amount} meq/L to cation {target_species}")  # Debug
            else:  # Target is anion, shouldn't happen for cation adjustment
                print(f"Target {target_species} is anion but trying to add cation")  # Debug
                return
        else:  # Cations > Anions, need to add anions
            if self._get_ion_charge(target_species) < 0:  # Target is anion
                new_meq_l = current_meq_l + adjustment_amount
                print(f"Adding {adjustment_amount} meq/L to anion {target_species}")  # Debug
            else:  # Target is cation, shouldn't happen for anion adjustment
                print(f"Target {target_species} is cation but trying to add anion")  # Debug
                return
        
        # Convert new meq/L to mol/L
        new_mol_l = self._convert_meq_l_to_mol_l(new_meq_l, target_species)
        
        print(f"New {target_species}: {new_mol_l} mol/L = {new_meq_l} meq/L")  # Debug
        
        # Update the ion widget with new value
        self.ion_widgets[target_species].set_mol_l_value(new_mol_l)
        
        # Recalculate charge balance
        self.calculate_charge_balance()
        
        # Emit signal for GUI update
        self.charge_adjusted.emit(target_species, new_mol_l)
        
        print(f"Charge adjustment completed for {target_species}")  # Debug
    
    def _convert_to_meq_l(self, mol_l_value, ion_name):
        """Convert mol/L to meq/L for a given ion."""
        charge = self._get_ion_charge(ion_name)
        return mol_l_value * abs(charge) * 1000  # Convert to meq/L
    
    def _convert_meq_l_to_mol_l(self, meq_l_value, ion_name):
        """Convert meq/L to mol/L for a given ion."""
        charge = self._get_ion_charge(ion_name)
        return meq_l_value / (abs(charge) * 1000)  # Convert to mol/L
    
    def _get_ion_charge(self, ion_name):
        """Get the charge of an ion."""
        # Define ion charges
        ion_charges = {
            # Cations
            'Na+': 1, 'Na': 1, 'K+': 1, 'K': 1, 'Ca++': 2, 'Ca': 2, 'Ca+++': 3,
            'Mg++': 2, 'Mg': 2, 'Sr++': 2, 'Sr': 2, 'total [NH4]': 1, 'NH4+': 1,
            'Fe++': 2, 'Fe+++': 3, 'Al+++': 3, 'Co': 2, 'Cd': 2, 'Mn': 2, 'Ni': 2,
            # Anions
            'Cl-': -1, 'Cl': -1, 'Br-': -1, 'Br': -1, 'NO3-': -1, 'NO3': -1,
            'total [HCO3]': -1, 'HCO3-': -1, 'Total [SO4]': -2, 'SO4--': -2,
            'total[PO4]': -3, 'PO4---': -3, 'total [S--]': -2, 'S--': -2,
            'total[CN]': -1, 'CN-': -1, 'Total[SO3]': -2, 'SO3--': -2,
            'Total[F]': -1, 'F-': -1, 'total[Si]': -4, 'Si----': -4,
            'Total[B]': -3, 'B---': -3, 'Total[ClO]': -1, 'ClO-': -1,
            'Total[AsO4]': -5, 'AsO4-----': -5, 'Total[NO2]': -1, 'NO2-': -1,
            'MnO4': -1, 'MnO4-': -1
        }
        
        # Try exact match first
        if ion_name in ion_charges:
            return ion_charges[ion_name]
        
        # Try normalized name
        normalized_name = self._normalize_ion_name(ion_name)
        if normalized_name in ion_charges:
            return ion_charges[normalized_name]
        
        # Default to 0 if not found
        return 0
    
    def _normalize_ion_name(self, ion_name):
        """Normalize ion name for comparison."""
        # Remove common prefixes/suffixes and normalize
        normalized = ion_name.replace('total ', '').replace('Total ', '')
        normalized = normalized.replace('[', '').replace(']', '')
        return normalized 
        # Calculate the adjustment amount (absolute value of charge balance)
        adjustment_amount = abs(charge_balance)
        
        # Find the target species in ion_widgets
        target_species = None
        
        # First try exact match
        if species in self.ion_widgets:
            target_species = species
            print(f"Found exact match: {target_species}")  # Debug
        else:
            # Try normalized match
            for ion_name in self.ion_widgets.keys():
                if self._normalize_ion_name(ion_name) == self._normalize_ion_name(species):
                    target_species = ion_name
                    print(f"Found normalized match: {target_species}")  # Debug
                    break
        
        if not target_species:
            print(f"Species {species} not found in ion widgets")  # Debug
            return  # Species not found
        
        # Get current value of the target species
        current_mol_l = self.ion_widgets[target_species].get_mol_l_value()
        current_meq_l = self._convert_to_meq_l(current_mol_l, target_species)
        
        print(f"Current {target_species}: {current_mol_l} mol/L = {current_meq_l} meq/L")  # Debug
        
        # Calculate new meq/L value
        if charge_balance < 0:  # Anions > Cations, need to add cations
            if self._get_ion_charge(target_species) > 0:  # Target is cation
                new_meq_l = current_meq_l + adjustment_amount
                print(f"Adding {adjustment_amount} meq/L to cation {target_species}")  # Debug
            else:  # Target is anion, shouldn't happen for cation adjustment
                print(f"Target {target_species} is anion but trying to add cation")  # Debug
                return
        else:  # Cations > Anions, need to add anions
            if self._get_ion_charge(target_species) < 0:  # Target is anion
                new_meq_l = current_meq_l + adjustment_amount
                print(f"Adding {adjustment_amount} meq/L to anion {target_species}")  # Debug
            else:  # Target is cation, shouldn't happen for anion adjustment
                print(f"Target {target_species} is cation but trying to add anion")  # Debug
                return
        
        # Convert new meq/L to mol/L
        new_mol_l = self._convert_meq_l_to_mol_l(new_meq_l, target_species)
        
        print(f"New {target_species}: {new_mol_l} mol/L = {new_meq_l} meq/L")  # Debug
        
        # Update the ion widget with new value
        self.ion_widgets[target_species].set_mol_l_value(new_mol_l)
        
        # Recalculate charge balance
        self.calculate_charge_balance()
        
        # Emit signal for GUI update
        self.charge_adjusted.emit(target_species, new_mol_l)
        
        print(f"Charge adjustment completed for {target_species}")  # Debug
    
    def _convert_to_meq_l(self, mol_l_value, ion_name):
        """Convert mol/L to meq/L for a given ion."""
        charge = self._get_ion_charge(ion_name)
        return mol_l_value * abs(charge) * 1000  # Convert to meq/L
    
    def _convert_meq_l_to_mol_l(self, meq_l_value, ion_name):
        """Convert meq/L to mol/L for a given ion."""
        charge = self._get_ion_charge(ion_name)
        return meq_l_value / (abs(charge) * 1000)  # Convert to mol/L
    
    def _get_ion_charge(self, ion_name):
        """Get the charge of an ion."""
        # Define ion charges
        ion_charges = {
            # Cations
            'Na+': 1, 'Na': 1, 'K+': 1, 'K': 1, 'Ca++': 2, 'Ca': 2, 'Ca+++': 3,
            'Mg++': 2, 'Mg': 2, 'Sr++': 2, 'Sr': 2, 'total [NH4]': 1, 'NH4+': 1,
            'Fe++': 2, 'Fe+++': 3, 'Al+++': 3, 'Co': 2, 'Cd': 2, 'Mn': 2, 'Ni': 2,
            # Anions
            'Cl-': -1, 'Cl': -1, 'Br-': -1, 'Br': -1, 'NO3-': -1, 'NO3': -1,
            'total [HCO3]': -1, 'HCO3-': -1, 'Total [SO4]': -2, 'SO4--': -2,
            'total[PO4]': -3, 'PO4---': -3, 'total [S--]': -2, 'S--': -2,
            'total[CN]': -1, 'CN-': -1, 'Total[SO3]': -2, 'SO3--': -2,
            'Total[F]': -1, 'F-': -1, 'total[Si]': -4, 'Si----': -4,
            'Total[B]': -3, 'B---': -3, 'Total[ClO]': -1, 'ClO-': -1,
            'Total[AsO4]': -5, 'AsO4-----': -5, 'Total[NO2]': -1, 'NO2-': -1,
            'MnO4': -1, 'MnO4-': -1
        }
        
        # Try exact match first
        if ion_name in ion_charges:
            return ion_charges[ion_name]
        
        # Try normalized name
        normalized_name = self._normalize_ion_name(ion_name)
        if normalized_name in ion_charges:
            return ion_charges[normalized_name]
        
        # Default to 0 if not found
        return 0
    
    def _normalize_ion_name(self, ion_name):
        """Normalize ion name for comparison."""
        # Remove common prefixes/suffixes and normalize
        normalized = ion_name.replace('total ', '').replace('Total ', '')
        normalized = normalized.replace('[', '').replace(']', '')
        return normalized 
        # Calculate how much to add
        if charge_balance < 0:  # Need more cations
            if species in ['Na+', 'Ca++']:
                # Add enough to balance (aim for 5% error)
                target_balance = (total_cations + total_anions) * 0.05
                needed_meq = abs(charge_balance) + target_balance
                valence = unit_converter.valence.get(species, 1)
                needed_mol_l = needed_meq / (valence * 1000)
                new_mol_l = current_mol_l + needed_mol_l
                
        elif charge_balance > 0:  # Need more anions
            if species in ['Cl-', 'HCO3-', 'SO4--']:
                # Add enough to balance (aim for 5% error)
                target_balance = (total_cations + total_anions) * 0.05
                needed_meq = abs(charge_balance) + target_balance
                valence = abs(unit_converter.valence.get(species, -1))
                needed_mol_l = needed_meq / (valence * 1000)
                new_mol_l = current_mol_l + needed_mol_l
        else:
            return
        
        # Update the ion widget
        self.ion_widgets[species].set_mol_l_value(new_mol_l)
        
        # Emit signal for recalculation
        self.charge_adjusted.emit(species, new_mol_l)
        
        # Recalculate charge balance
        self.calculate_charge_balance() 