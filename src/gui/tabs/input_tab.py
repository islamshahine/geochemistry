#!/usr/bin/env python3
"""
Input Tab for Geochemical Calculations
=====================================

This module provides the input interface for geochemical calculations,
including species concentrations, pH, temperature, and activity model selection.
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, 
                             QLabel, QLineEdit, QDoubleSpinBox, QComboBox, 
                             QPushButton, QScrollArea, QFrame, QGridLayout,
                             QSizePolicy)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QDoubleValidator
from core.unit_converter import get_unit_converter
from .charge_balance_widget import ChargeBalanceWidget

# Import constants
from core.constants import CATION_FIELDS, ANION_FIELDS, TRACE_METALS


class IonInputWidget(QWidget):
    """Widget for a single ion with 4 unit input fields."""
    
    # Signal emitted when ion value changes
    value_changed = Signal(str, float)  # ion_name, new_mol_l_value
    
    def __init__(self, ion_name, parent=None):
        super().__init__(parent)
        self.ion_name = ion_name
        self.unit_converter = get_unit_converter()
        self.setup_ui()
        
    def setup_ui(self):
        """Setup ultra-compact ion input widget."""
        layout = QHBoxLayout()
        layout.setSpacing(2)  # Minimal spacing
        layout.setContentsMargins(1, 0, 1, 0)  # Minimal margins
        
        # Ion name label with ultra-compact styling
        self.name_label = QLabel(self.ion_name)
        self.name_label.setStyleSheet("""
            QLabel {
                font-size: 9px;
                font-weight: bold;
                color: #2c3e50;
                min-width: 60px;
                max-width: 60px;
                padding: 2px;
                background-color: #ecf0f1;
                border-radius: 2px;
                border: 1px solid #bdc3c7;
            }
        """)
        self.name_label.setAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        
        # mg/L input with ultra-compact styling
        self.mg_l_input = QLineEdit()
        self.mg_l_input.setPlaceholderText("mg/L")
        self.mg_l_input.setStyleSheet("""
            QLineEdit {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 2px;
                font-size: 8px;
                min-width: 40px;
                max-width: 40px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
                background-color: #f8f9fa;
            }
            QLineEdit:hover {
                border: 1px solid #95a5a6;
            }
        """)
        self.mg_l_input.textChanged.connect(lambda: self.on_value_changed('mg/L'))
        
        # ppm CaCO3 input with ultra-compact styling
        self.ppm_caco3_input = QLineEdit()
        self.ppm_caco3_input.setPlaceholderText("ppm CaCO3")
        self.ppm_caco3_input.setStyleSheet("""
            QLineEdit {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 2px;
                font-size: 8px;
                min-width: 35px;
                max-width: 35px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
                background-color: #f8f9fa;
            }
            QLineEdit:hover {
                border: 1px solid #95a5a6;
            }
        """)
        self.ppm_caco3_input.textChanged.connect(lambda: self.on_value_changed('ppm CaCO3'))
        
        # mol/L input with ultra-compact styling
        self.mol_l_input = QLineEdit()
        self.mol_l_input.setPlaceholderText("mol/L")
        self.mol_l_input.setStyleSheet("""
            QLineEdit {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 2px;
                font-size: 8px;
                min-width: 40px;
                max-width: 40px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
                background-color: #f8f9fa;
            }
            QLineEdit:hover {
                border: 1px solid #95a5a6;
            }
        """)
        self.mol_l_input.textChanged.connect(lambda: self.on_value_changed('mol/L'))
        
        # meq/L input with ultra-compact styling
        self.meq_l_input = QLineEdit()
        self.meq_l_input.setPlaceholderText("meq/L")
        self.meq_l_input.setStyleSheet("""
            QLineEdit {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 2px;
                font-size: 8px;
                min-width: 40px;
                max-width: 40px;
                background-color: white;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
                background-color: #f8f9fa;
            }
            QLineEdit:hover {
                border: 1px solid #95a5a6;
            }
        """)
        self.meq_l_input.textChanged.connect(lambda: self.on_value_changed('meq/L'))
        
        # Add widgets to layout
        layout.addWidget(self.name_label)
        layout.addWidget(self.mg_l_input)
        layout.addWidget(self.ppm_caco3_input)
        layout.addWidget(self.mol_l_input)
        layout.addWidget(self.meq_l_input)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def on_value_changed(self, changed_unit):
        """When one unit value changes, update all others."""
        try:
            # Prevent re-entrancy from programmatic updates
            if self.signalsBlocked():
                return

            value = self.get_value_for_unit(changed_unit)
            if value in (None, ''):
                return

            try:
                numeric_value = float(value)
            except ValueError:
                return

            # Convert to mol/L first
            mol_l_value = self.unit_converter.convert_concentration(
                numeric_value, changed_unit, 'mol/L', self.ion_name
            )

            # Update all other fields WITHOUT emitting their textChanged signals
            for unit, input_field in self.get_all_inputs():
                if unit == changed_unit:
                    continue
                try:
                    converted_value = self.unit_converter.convert_concentration(
                        mol_l_value, 'mol/L', unit, self.ion_name
                    )
                    input_field.blockSignals(True)
                    input_field.setText(f"{converted_value:.6g}")
                finally:
                    input_field.blockSignals(False)

            # Emit signal with new mol/L value (for parent widgets)
            self.value_changed.emit(self.ion_name, mol_l_value)

        except (ValueError, KeyError):
            # Silently handle conversion errors
            pass
    
    def get_value_for_unit(self, unit):
        """Get the value from the input field for a specific unit."""
        if unit == 'mg/L':
            return self.mg_l_input.text().strip()
        elif unit == 'ppm CaCO3':
            return self.ppm_caco3_input.text().strip()
        elif unit == 'mol/L':
            return self.mol_l_input.text().strip()
        elif unit == 'meq/L':
            return self.meq_l_input.text().strip()
        return ''
    
    def get_all_inputs(self):
        """Return a list of all input fields."""
        return [
            ('mg/L', self.mg_l_input),
            ('ppm CaCO3', self.ppm_caco3_input),
            ('mol/L', self.mol_l_input),
            ('meq/L', self.meq_l_input)
        ]
    
    def get_mol_l_value(self):
        """Get the concentration in mol/L."""
        for unit, input_field in self.get_all_inputs():
            value = input_field.text().strip()
            if value:
                try:
                    return self.unit_converter.convert_concentration(
                        float(value), unit, 'mol/L', self.ion_name
                    )
                except (ValueError, KeyError):
                    pass
        return 0.0
    
    def _get_mol_l_value_silent(self):
        """Get the mol/L value without triggering signals."""
        for unit, input_field in self.get_all_inputs():
            value = input_field.text().strip()
            if value:
                try:
                    return self.unit_converter.convert_concentration(
                        float(value), unit, 'mol/L', self.ion_name
                    )
                except (ValueError, KeyError):
                    pass
        return 0.0
    
    def set_mol_l_value(self, value):
        """Set all fields based on mol/L value."""
        # Temporarily block signals to prevent recursion
        self.blockSignals(True)
        try:
            for unit, input_field in self.get_all_inputs():
                try:
                    converted_value = self.unit_converter.convert_concentration(
                        value, 'mol/L', unit, self.ion_name
                    )
                    input_field.setText(f"{converted_value:.6g}")
                except (ValueError, KeyError):
                    pass
        finally:
            self.blockSignals(False)
    
    def clear(self):
        """Clear all input fields."""
        for unit, input_field in self.get_all_inputs():
            input_field.clear()

    def set_read_only(self, read_only=True):
        """Set all input fields to read-only or editable."""
        self.mg_l_input.setReadOnly(read_only)
        self.ppm_caco3_input.setReadOnly(read_only)
        self.mol_l_input.setReadOnly(read_only)
        self.meq_l_input.setReadOnly(read_only)
        
        # Change styling for read-only fields
        if read_only:
            # Green background for calculated fields
            read_only_style = """
                QLineEdit {
                    padding: 2px;
                    border: 1px solid #27ae60;
                    border-radius: 2px;
                    font-size: 8px;
                    min-width: 40px;
                    max-width: 40px;
                    background-color: #e8f5e8;
                    color: #27ae60;
                }
            """
            self.mg_l_input.setStyleSheet(read_only_style)
            self.ppm_caco3_input.setStyleSheet(read_only_style)
            self.mol_l_input.setStyleSheet(read_only_style)
            self.meq_l_input.setStyleSheet(read_only_style)
        else:
            # Regular styling for editable fields
            regular_style = """
                QLineEdit {
                    padding: 2px;
                    border: 1px solid #bdc3c7;
                    border-radius: 2px;
                    font-size: 8px;
                    min-width: 40px;
                    max-width: 40px;
                    background-color: white;
                }
                QLineEdit:focus {
                    border: 1px solid #3498db;
                    background-color: #f8f9fa;
                }
                QLineEdit:hover {
                    border: 1px solid #95a5a6;
                }
            """
            self.mg_l_input.setStyleSheet(regular_style)
            self.ppm_caco3_input.setStyleSheet(regular_style)
            self.mol_l_input.setStyleSheet(regular_style)
            self.meq_l_input.setStyleSheet(regular_style)


class InputTab(QWidget):
    """Main input tab with optimized layout."""
    
    # Add the missing signal
    calculation_requested = Signal(dict)
    engine_changed = Signal(str)  # Add the missing signal
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ion_widgets = {}
        self.charge_balance_widget = None  # Will be set in setup_ui
        self._updating_charge_balance = False  # Flag to prevent recursion
        self.setup_ui()
        # Load initial values automatically
        self.load_fresh_water_preset()
    
    def setup_ui(self):
        """Setup ultra-compact input tab with charge balance under tables."""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(2, 2, 2, 2)  # Minimal margins
        main_layout.setSpacing(2)  # Minimal spacing
        main_layout.setAlignment(Qt.AlignTop)
        
        # Ultra-compact top section
        top_section = QHBoxLayout()
        top_section.setSpacing(4)  # Minimal spacing
        top_section.setContentsMargins(0, 0, 0, 0)
        
        # Compact title
        title_label = QLabel("Geochemical Input Parameters")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                font-weight: bold;
                color: white;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #3498db, stop:1 #2980b9);
                border-radius: 4px;
                padding: 4px 8px;
            }
        """)
        
        # Compact buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(3)  # Minimal spacing
        
        load_fresh_btn = QPushButton("Load Fresh Water")
        load_fresh_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3498db, stop:1 #2980b9);
                color: white;
                border: none;
                padding: 3px 8px;
                font-size: 9px;
                font-weight: bold;
                border-radius: 4px;
                min-width: 80px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5dade2, stop:1 #3498db);
            }
        """)
        load_fresh_btn.clicked.connect(self.load_fresh_water_preset)
        
        load_sample_btn = QPushButton("Load Sample Data")
        load_sample_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e74c3c, stop:1 #c0392b);
                color: white;
                border: none;
                padding: 3px 8px;
                font-size: 9px;
                font-weight: bold;
                border-radius: 4px;
                min-width: 80px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ec7063, stop:1 #e74c3c);
            }
        """)
        load_sample_btn.clicked.connect(self.load_sample_data)
        
        calculate_btn = QPushButton("Calculate")
        calculate_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #27ae60, stop:1 #229954);
                color: white;
                border: none;
                padding: 3px 8px;
                font-size: 9px;
                font-weight: bold;
                border-radius: 4px;
                min-width: 60px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #58d68d, stop:1 #27ae60);
            }
        """)
        calculate_btn.clicked.connect(self.on_calculate_clicked)
        
        clear_btn = QPushButton("Clear All")
        clear_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #95a5a6, stop:1 #7f8c8d);
                color: white;
                border: none;
                padding: 3px 8px;
                font-size: 9px;
                font-weight: bold;
                border-radius: 4px;
                min-width: 60px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #bdc3c7, stop:1 #95a5a6);
            }
        """)
        clear_btn.clicked.connect(self.clear_all_inputs)
        
        button_layout.addWidget(load_fresh_btn)
        button_layout.addWidget(load_sample_btn)
        button_layout.addWidget(calculate_btn)
        button_layout.addWidget(clear_btn)
        button_layout.addStretch()
        
        top_section.addWidget(title_label)
        top_section.addLayout(button_layout)
        main_layout.addLayout(top_section)
        
        # Ultra-compact general parameters
        general_layout = QHBoxLayout()
        general_layout.setSpacing(6)  # Minimal spacing
        general_layout.setContentsMargins(4, 4, 4, 4)  # Minimal margins
        
        # pH input
        ph_label = QLabel("pH:")
        ph_label.setStyleSheet("font-size: 10px; font-weight: bold; color: #2c3e50;")
        self.ph_input = QDoubleSpinBox()
        self.ph_input.setRange(0, 14)
        self.ph_input.setValue(7.0)
        self.ph_input.setDecimals(2)
        self.ph_input.setSingleStep(0.1)
        self.ph_input.setFixedWidth(60)  # Compact width
        self.ph_input.setStyleSheet("""
            QDoubleSpinBox {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 10px;
                background-color: white;
            }
            QDoubleSpinBox:focus {
                border: 1px solid #3498db;
            }
        """)
        self.ph_input.valueChanged.connect(self.on_ph_changed)
        
        # Temperature input
        temp_label = QLabel("Temp:")
        temp_label.setStyleSheet("font-size: 10px; font-weight: bold; color: #2c3e50;")
        self.temp_input = QDoubleSpinBox()
        self.temp_input.setRange(-10, 100)
        self.temp_input.setValue(25.0)
        self.temp_input.setDecimals(1)
        self.temp_input.setSingleStep(0.5)
        self.temp_input.setFixedWidth(60)  # Compact width
        self.temp_input.setStyleSheet("""
            QDoubleSpinBox {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 10px;
                background-color: white;
            }
            QDoubleSpinBox:focus {
                border: 1px solid #3498db;
            }
        """)
        self.temp_input.valueChanged.connect(self.on_temperature_changed)
        
        # Activity model combo
        activity_label = QLabel("Activity:")
        activity_label.setStyleSheet("font-size: 10px; font-weight: bold; color: #2c3e50;")
        self.activity_model_combo = QComboBox()
        self.activity_model_combo.addItems(['auto', 'Davies', 'Debye-Huckel', 'Bromley', 'SIT', 'Pitzer'])
        self.activity_model_combo.setFixedWidth(80)  # Compact width
        self.activity_model_combo.setStyleSheet("""
            QComboBox {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 10px;
                background-color: white;
            }
            QComboBox:focus {
                border: 1px solid #3498db;
            }
            QComboBox::drop-down {
                border: none;
                width: 12px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 3px solid transparent;
                border-right: 3px solid transparent;
                border-top: 3px solid #2c3e50;
                margin-right: 3px;
            }
        """)
        
        # Engine combo
        engine_label = QLabel("Engine:")
        engine_label.setStyleSheet("font-size: 10px; font-weight: bold; color: #2c3e50;")
        self.engine_combo = QComboBox()
        self.engine_combo.addItems(['Working', 'Enhanced', 'Optimized'])
        self.engine_combo.setCurrentText('Enhanced')
        self.engine_combo.setFixedWidth(80)  # Compact width
        self.engine_combo.setStyleSheet("""
            QComboBox {
                padding: 2px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 10px;
                background-color: white;
            }
            QComboBox:focus {
                border: 1px solid #3498db;
            }
            QComboBox::drop-down {
                border: none;
                width: 12px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 3px solid transparent;
                border-right: 3px solid transparent;
                border-top: 3px solid #2c3e50;
                margin-right: 3px;
            }
        """)
        self.engine_combo.currentTextChanged.connect(lambda text: self.engine_changed.emit(text))
        
        general_layout.addWidget(ph_label)
        general_layout.addWidget(self.ph_input)
        general_layout.addWidget(temp_label)
        general_layout.addWidget(self.temp_input)
        general_layout.addWidget(activity_label)
        general_layout.addWidget(self.activity_model_combo)
        general_layout.addWidget(engine_label)
        general_layout.addWidget(self.engine_combo)
        general_layout.addStretch()
        
        main_layout.addLayout(general_layout)
        
        # Main content area - FULL WIDTH TABLES
        # Species input with PROPER SCROLLING
        species_scroll = QScrollArea()
        species_scroll.setWidgetResizable(True)
        species_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        species_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        species_scroll.setMinimumHeight(350)  # Compact height
        species_scroll.setMaximumHeight(500)  # Compact maximum
        species_scroll.setStyleSheet("""
            QScrollArea {
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
            }
            QScrollBar:vertical {
                background: #ecf0f1;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #bdc3c7;
                border-radius: 4px;
                min-height: 12px;
            }
            QScrollBar::handle:vertical:hover {
                background: #95a5a6;
            }
        """)
        
        species_content = QWidget()
        species_layout = QVBoxLayout()
        species_layout.setSpacing(2)  # Minimal spacing
        species_layout.setContentsMargins(3, 3, 3, 3)  # Minimal margins
        
        # Cations section - ULTRA COMPACT
        cations_group = QGroupBox("Cations")
        cations_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 11px;
                border: 1px solid #e74c3c;
                border-radius: 4px;
                margin-top: 2px;
                padding-top: 4px;
                background-color: #fdf2f2;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px 0 4px;
                color: #c0392b;
                font-weight: bold;
            }
        """)
        
        cations_layout = QVBoxLayout()
        cations_layout.setSpacing(1)  # Minimal spacing
        cations_layout.setContentsMargins(3, 3, 3, 3)  # Minimal margins
        
        # Add unit headers
        header_layout = QHBoxLayout()
        header_layout.setSpacing(2)
        header_layout.setContentsMargins(1, 0, 1, 0)
        
        # Empty space for ion name
        empty_label = QLabel("")
        empty_label.setFixedWidth(60)
        header_layout.addWidget(empty_label)
        
        # Unit headers - left aligned
        mg_l_header = QLabel("mg/L")
        mg_l_header.setFixedWidth(40)
        mg_l_header.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        mg_l_header.setStyleSheet("""
            QLabel {
                font-size: 8px;
                font-weight: bold;
                color: #2c3e50;
                padding: 2px;
                background-color: #ecf0f1;
                border-radius: 2px;
                border: 1px solid #bdc3c7;
            }
        """)
        
        ppm_header = QLabel("ppm")
        ppm_header.setFixedWidth(35)
        ppm_header.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        ppm_header.setStyleSheet("""
            QLabel {
                font-size: 8px;
                font-weight: bold;
                color: #2c3e50;
                padding: 2px;
                background-color: #ecf0f1;
                border-radius: 2px;
                border: 1px solid #bdc3c7;
            }
        """)
        
        meq_l_header = QLabel("meq/L")
        meq_l_header.setFixedWidth(35)
        meq_l_header.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        meq_l_header.setStyleSheet("""
            QLabel {
                font-size: 8px;
                font-weight: bold;
                color: #2c3e50;
                padding: 2px;
                background-color: #ecf0f1;
                border-radius: 2px;
                border: 1px solid #bdc3c7;
            }
        """)
        
        mol_l_header = QLabel("mol/L")
        mol_l_header.setFixedWidth(35)
        mol_l_header.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        mol_l_header.setStyleSheet("""
            QLabel {
                font-size: 8px;
                font-weight: bold;
                color: #2c3e50;
                padding: 2px;
                background-color: #ecf0f1;
                border-radius: 2px;
                border: 1px solid #bdc3c7;
            }
        """)
        
        header_layout.addWidget(mg_l_header)
        header_layout.addWidget(ppm_header)
        header_layout.addWidget(meq_l_header)
        header_layout.addWidget(mol_l_header)
        
        # Style the header labels
        for i in range(1, 5):  # Skip the first empty label
            label = header_layout.itemAt(i).widget()
            if label:
                label.setStyleSheet("""
                    QLabel {
                        font-size: 8px;
                        font-weight: bold;
                        color: #7f8c8d;
                        min-width: 35px;
                        max-width: 40px;
                        padding: 2px;
                        text-align: center;
                    }
                """)
                label.setAlignment(Qt.AlignCenter)
        
        cations_layout.addLayout(header_layout)
        
        # Add regular cations (including H+)
        for cation in CATION_FIELDS:
            ion_widget = IonInputWidget(cation)
            # Make H+ read-only since it's calculated from pH
            if cation == "H+":
                ion_widget.set_read_only(True)
            self.ion_widgets[cation] = ion_widget
            cations_layout.addWidget(ion_widget)
        
        cations_group.setLayout(cations_layout)
        species_layout.addWidget(cations_group)
        
        # Anions section - ULTRA COMPACT
        anions_group = QGroupBox("Anions")
        anions_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 11px;
                border: 1px solid #f39c12;
                border-radius: 4px;
                margin-top: 2px;
                padding-top: 4px;
                background-color: #fef9e7;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px 0 4px;
                color: #d68910;
                font-weight: bold;
            }
        """)
        
        anions_layout = QVBoxLayout()
        anions_layout.setSpacing(1)  # Minimal spacing
        anions_layout.setContentsMargins(3, 3, 3, 3)  # Minimal margins
        
        # Add unit headers
        header_layout = QHBoxLayout()
        header_layout.setSpacing(2)
        header_layout.setContentsMargins(1, 0, 1, 0)
        
        # Empty space for ion name
        header_layout.addWidget(QLabel(""))
        header_layout.addWidget(QLabel("mg/L"))
        header_layout.addWidget(QLabel("ppm"))
        header_layout.addWidget(QLabel("meq/L"))
        header_layout.addWidget(QLabel("mol/L"))
        
        # Style the header labels
        for i in range(1, 5):  # Skip the first empty label
            label = header_layout.itemAt(i).widget()
            if label:
                label.setStyleSheet("""
                    QLabel {
                        font-size: 8px;
                        font-weight: bold;
                        color: #7f8c8d;
                        min-width: 35px;
                        max-width: 40px;
                        padding: 2px;
                        text-align: center;
                    }
                """)
                label.setAlignment(Qt.AlignCenter)
        
        anions_layout.addLayout(header_layout)
        
        # Add regular anions (including OH-)
        for anion in ANION_FIELDS:
            ion_widget = IonInputWidget(anion)
            # Make OH- read-only since it's calculated from pH
            if anion == "OH-":
                ion_widget.set_read_only(True)
            self.ion_widgets[anion] = ion_widget
            anions_layout.addWidget(ion_widget)
        
        anions_group.setLayout(anions_layout)
        species_layout.addWidget(anions_group)
        
        # Trace metals section - ULTRA COMPACT
        trace_group = QGroupBox("Trace Metals")
        trace_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 11px;
                border: 1px solid #9b59b6;
                border-radius: 4px;
                margin-top: 2px;
                padding-top: 4px;
                background-color: #f4f1f7;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 4px 0 4px;
                color: #8e44ad;
                font-weight: bold;
            }
        """)
        
        trace_layout = QVBoxLayout()
        trace_layout.setSpacing(1)  # Minimal spacing
        trace_layout.setContentsMargins(3, 3, 3, 3)  # Minimal margins
        
        for metal in TRACE_METALS:
            ion_widget = IonInputWidget(metal)
            self.ion_widgets[metal] = ion_widget
            trace_layout.addWidget(ion_widget)
        
        trace_group.setLayout(trace_layout)
        species_layout.addWidget(trace_group)
        
        species_content.setLayout(species_layout)
        species_scroll.setWidget(species_content)
        
        # Add species scroll to main layout (full width)
        main_layout.addWidget(species_scroll)
        
        # Charge balance widget UNDER the tables - HORIZONTAL
        self.charge_balance_widget = ChargeBalanceWidget()
        self.charge_balance_widget.setFixedHeight(120)  # Compact height
        self.charge_balance_widget.setMaximumWidth(400)  # Reasonable width
        
        main_layout.addWidget(self.charge_balance_widget)
        
        # Connect charge balance widget
        self.charge_balance_widget.set_ion_widgets(self.ion_widgets)
        self.charge_balance_widget.charge_adjusted.connect(self.on_charge_adjusted)
        
        # Connect ion widgets to charge balance updates
        for ion_widget in self.ion_widgets.values():
            ion_widget.value_changed.connect(self.on_ion_value_changed)
            
        # Initialize H+ and OH- values based on current pH
        current_ph = self.ph_input.value()
        if "H+" in self.ion_widgets:
            h_plus_mol_l = 10**(-current_ph)
            self.ion_widgets["H+"].set_mol_l_value(h_plus_mol_l)
        if "OH-" in self.ion_widgets:
            oh_minus_mol_l = 10**(current_ph - 14)
            self.ion_widgets["OH-"].set_mol_l_value(oh_minus_mol_l)
        
        self.setLayout(main_layout)
    
    def load_fresh_water_preset(self):
        """Load fresh water initial parameters."""
        # Set general parameters
        self.ph_input.setValue(7.0)
        self.temp_input.setValue(25.0)
        self.activity_model_combo.setCurrentText('auto')
        self.engine_combo.setCurrentText('Enhanced')
        
        # Set comprehensive test values (in mol/L)
        fresh_water_values = {
            # Major cations
            'Ca++': 1.0e-3,      # 40 mg/L as Ca
            'Mg++': 0.5e-3,      # 12 mg/L as Mg
            'Na+': 0.5e-3,       # 11.5 mg/L as Na
            'K+': 0.1e-3,        # 3.9 mg/L as K
            'Fe++': 0.01e-3,     # 0.56 mg/L as Fe
            'Al+++': 0.001e-3,   # 0.027 mg/L as Al
            'Mn++': 0.001e-3,    # 0.055 mg/L as Mn
            'Cu++': 0.0001e-3,   # 0.0064 mg/L as Cu
            'Zn++': 0.0001e-3,   # 0.0065 mg/L as Zn
            'Pb++': 0.00001e-3,  # 0.0021 mg/L as Pb
            'Cd++': 0.00001e-3,  # 0.0011 mg/L as Cd
            'Ni++': 0.00001e-3,  # 0.0006 mg/L as Ni
            'Co++': 0.00001e-3,  # 0.0006 mg/L as Co
            'Cr+++': 0.00001e-3, # 0.0005 mg/L as Cr
            'As+++': 0.00001e-3, # 0.0007 mg/L as As
            'Se++': 0.00001e-3,  # 0.0008 mg/L as Se
            'Mo++': 0.00001e-3,  # 0.0010 mg/L as Mo
            'V+++': 0.00001e-3,  # 0.0005 mg/L as V
            'U+++': 0.00001e-3,  # 0.0024 mg/L as U
            'Th+++': 0.00001e-3, # 0.0023 mg/L as Th
            'Ag+': 0.00001e-3,   # 0.0011 mg/L as Ag
            'Hg++': 0.00001e-3,  # 0.0020 mg/L as Hg
            'Tl+': 0.00001e-3,   # 0.0020 mg/L as Tl
            'Be++': 0.00001e-3,  # 0.0001 mg/L as Be
            'Li+': 0.001e-3,     # 0.007 mg/L as Li
            'Rb+': 0.001e-3,     # 0.085 mg/L as Rb
            'Cs+': 0.0001e-3,    # 0.013 mg/L as Cs
            'Sr++': 0.01e-3,     # 0.876 mg/L as Sr
            'Ba++': 0.001e-3,    # 0.137 mg/L as Ba
            'Ra++': 0.00001e-3,  # 0.0023 mg/L as Ra
            
            # Major anions
            'Cl-': 0.5e-3,       # 17.8 mg/L as Cl
            'SO4--': 0.1e-3,     # 9.6 mg/L as SO4
            'HCO3-': 1.0e-3,     # 61 mg/L as HCO3
            'CO3--': 0.01e-3,    # 0.6 mg/L as CO3
            'NO3-': 0.01e-3,     # 0.62 mg/L as NO3
            'NO2-': 0.001e-3,    # 0.046 mg/L as NO2
            'Br-': 0.001e-3,     # 0.080 mg/L as Br
            'I-': 0.0001e-3,     # 0.0127 mg/L as I
            'F-': 0.001e-3,      # 0.019 mg/L as F
            'PO4---': 0.001e-3,  # 0.095 mg/L as PO4
            'AsO4---': 0.0001e-3, # 0.015 mg/L as AsO4
            'SeO4--': 0.0001e-3, # 0.015 mg/L as SeO4
            'CrO4--': 0.0001e-3, # 0.016 mg/L as CrO4
            'MoO4--': 0.0001e-3, # 0.016 mg/L as MoO4
            'VO4---': 0.0001e-3, # 0.019 mg/L as VO4
            'UO2++': 0.0001e-3,  # 0.0238 mg/L as UO2
            'ThO2++': 0.0001e-3, # 0.0264 mg/L as ThO2
            
            # Weak acid parent species (all systems)
            'H2CO3': 0.001e-3,   # 0.061 mg/L as H2CO3 (Carbonate system)
            'H3PO4': 0.01e-3,    # 0.97 mg/L as PO4 (Phosphate system)
            'H2SO4': 0.001e-3,   # 0.098 mg/L as H2SO4 (Sulfate system)
            'H4SiO4': 0.001e-3,  # 0.096 mg/L as H4SiO4 (Silicate system)
            'H3BO3': 0.001e-3,   # 0.061 mg/L as H3BO3 (Borate system)
            'H2S': 0.001e-3,     # 0.034 mg/L as H2S (Sulfide system)
            'NH4+': 0.01e-3,     # 0.18 mg/L as NH4 (Ammonium system)
            'HF': 0.0001e-3,     # 0.002 mg/L as HF (Other weak acids)
            'HCN': 0.00001e-3,   # 0.00027 mg/L as HCN
            'HBr': 0.0001e-3,    # 0.008 mg/L as HBr
            'HCl': 0.0001e-3,    # 0.0036 mg/L as HCl
            'HI': 0.00001e-3,    # 0.0013 mg/L as HI
            
            # Additional species that might be in the GUI
            'Ca': 1.0e-3,        # 40 mg/L as Ca
            'Mg': 0.5e-3,        # 12 mg/L as Mg
            'K': 0.1e-3,         # 3.9 mg/L as K
            'Sr': 0.01e-3,       # 0.876 mg/L as Sr
            'total [NH4]': 0.01e-3, # 0.18 mg/L as NH4
            'Cl': 0.5e-3,        # 17.8 mg/L as Cl
            'Br': 0.001e-3,      # 0.080 mg/L as Br
            'NO3': 0.01e-3,      # 0.62 mg/L as NO3
            'total [HCO3]': 1.0e-3, # 61 mg/L as HCO3
            'Total [SO4]': 0.1e-3,  # 9.6 mg/L as SO4
            'total [PO4]': 0.001e-3, # 0.095 mg/L as PO4
            'total [S--]': 0.001e-3, # 0.034 mg/L as S--
            'total [CN]': 0.00001e-3, # 0.00027 mg/L as CN
            'Total [SO3]': 0.0001e-3, # 0.008 mg/L as SO3
            'Total [F]': 0.001e-3,    # 0.019 mg/L as F
            'total [Si]': 0.001e-3,   # 0.096 mg/L as Si
            'Total [B]': 0.001e-3,    # 0.061 mg/L as B
            'Total [ClO]': 0.0001e-3, # 0.007 mg/L as ClO
            'Total [AsO4]': 0.0001e-3, # 0.015 mg/L as AsO4
            'Total [NO2]': 0.001e-3,  # 0.046 mg/L as NO2
            'MnO4': 0.0001e-3,   # 0.016 mg/L as MnO4
        }
        
        # Set values for all ions
        for ion_name, value in fresh_water_values.items():
            if ion_name in self.ion_widgets:
                self.ion_widgets[ion_name].set_mol_l_value(value)
        
        # Calculate initial charge balance
        self.update_charge_balance()
    
    def load_sample_data(self):
        """Load sample geochemical data."""
        # Set general parameters
        self.ph_input.setValue(7.5)
        self.temp_input.setValue(25.0)
        self.activity_model_combo.setCurrentText('auto')
        self.engine_combo.setCurrentText('Enhanced')
        
        # Set comprehensive sample values (in mol/L)
        sample_values = {
            # Major cations (higher concentrations)
            'Ca++': 5.0e-3,      # 200 mg/L as Ca
            'Mg++': 2.0e-3,      # 48 mg/L as Mg
            'Na+': 2.0e-3,       # 46 mg/L as Na
            'K+': 0.5e-3,        # 19.5 mg/L as K
            'Fe++': 0.1e-3,      # 5.6 mg/L as Fe
            'Al+++': 0.01e-3,    # 0.27 mg/L as Al
            'Mn++': 0.01e-3,     # 0.55 mg/L as Mn
            'Cu++': 0.001e-3,    # 0.064 mg/L as Cu
            'Zn++': 0.001e-3,    # 0.065 mg/L as Zn
            'Pb++': 0.0001e-3,   # 0.021 mg/L as Pb
            'Cd++': 0.0001e-3,   # 0.011 mg/L as Cd
            'Ni++': 0.0001e-3,   # 0.006 mg/L as Ni
            'Co++': 0.0001e-3,   # 0.006 mg/L as Co
            'Cr+++': 0.0001e-3,  # 0.005 mg/L as Cr
            'As+++': 0.0001e-3,  # 0.007 mg/L as As
            'Se++': 0.0001e-3,   # 0.008 mg/L as Se
            'Mo++': 0.0001e-3,   # 0.010 mg/L as Mo
            'V+++': 0.0001e-3,   # 0.005 mg/L as V
            'U+++': 0.0001e-3,   # 0.024 mg/L as U
            'Th+++': 0.0001e-3,  # 0.023 mg/L as Th
            'Ag+': 0.0001e-3,    # 0.011 mg/L as Ag
            'Hg++': 0.0001e-3,   # 0.020 mg/L as Hg
            'Tl+': 0.0001e-3,    # 0.020 mg/L as Tl
            'Be++': 0.0001e-3,   # 0.001 mg/L as Be
            'Li+': 0.01e-3,      # 0.07 mg/L as Li
            'Rb+': 0.01e-3,      # 0.85 mg/L as Rb
            'Cs+': 0.001e-3,     # 0.13 mg/L as Cs
            'Sr++': 0.1e-3,      # 8.76 mg/L as Sr
            'Ba++': 0.01e-3,     # 1.37 mg/L as Ba
            'Ra++': 0.0001e-3,   # 0.023 mg/L as Ra
            
            # Major anions (higher concentrations)
            'Cl-': 3.0e-3,       # 106.5 mg/L as Cl
            'SO4--': 1.0e-3,     # 96 mg/L as SO4
            'HCO3-': 3.0e-3,     # 183 mg/L as HCO3
            'CO3--': 0.1e-3,     # 6 mg/L as CO3
            'NO3-': 0.1e-3,      # 6.2 mg/L as NO3
            'NO2-': 0.01e-3,     # 0.46 mg/L as NO2
            'Br-': 0.01e-3,      # 0.80 mg/L as Br
            'I-': 0.001e-3,      # 0.127 mg/L as I
            'F-': 0.01e-3,       # 0.19 mg/L as F
            'PO4---': 0.01e-3,   # 0.95 mg/L as PO4
            'AsO4---': 0.001e-3, # 0.15 mg/L as AsO4
            'SeO4--': 0.001e-3,  # 0.15 mg/L as SeO4
            'CrO4--': 0.001e-3,  # 0.16 mg/L as CrO4
            'MoO4--': 0.001e-3,  # 0.16 mg/L as MoO4
            'VO4---': 0.001e-3,  # 0.19 mg/L as VO4
            'UO2++': 0.001e-3,   # 0.238 mg/L as UO2
            'ThO2++': 0.001e-3,  # 0.264 mg/L as ThO2
            
            # Weak acid parent species (all systems with higher concentrations)
            'H2CO3': 0.01e-3,    # 0.61 mg/L as H2CO3 (Carbonate system)
            'H3PO4': 0.1e-3,     # 9.7 mg/L as PO4 (Phosphate system)
            'H2SO4': 0.01e-3,    # 0.98 mg/L as H2SO4 (Sulfate system)
            'H4SiO4': 0.01e-3,   # 0.96 mg/L as H4SiO4 (Silicate system)
            'H3BO3': 0.01e-3,    # 0.61 mg/L as H3BO3 (Borate system)
            'H2S': 0.01e-3,      # 0.34 mg/L as H2S (Sulfide system)
            'NH4+': 0.05e-3,     # 0.9 mg/L as NH4 (Ammonium system)
            'HF': 0.001e-3,      # 0.02 mg/L as HF (Other weak acids)
            'HCN': 0.0001e-3,    # 0.0027 mg/L as HCN
            'HBr': 0.001e-3,     # 0.08 mg/L as HBr
            'HCl': 0.001e-3,     # 0.036 mg/L as HCl
            'HI': 0.0001e-3,     # 0.013 mg/L as HI
            
            # Additional species that might be in the GUI
            'Ca': 5.0e-3,        # 200 mg/L as Ca
            'Mg': 2.0e-3,        # 48 mg/L as Mg
            'K': 0.5e-3,         # 19.5 mg/L as K
            'Sr': 0.1e-3,        # 8.76 mg/L as Sr
            'total [NH4]': 0.05e-3, # 0.9 mg/L as NH4
            'Cl': 3.0e-3,        # 106.5 mg/L as Cl
            'Br': 0.01e-3,       # 0.80 mg/L as Br
            'NO3': 0.1e-3,       # 6.2 mg/L as NO3
            'total [HCO3]': 3.0e-3, # 183 mg/L as HCO3
            'Total [SO4]': 1.0e-3,  # 96 mg/L as SO4
            'total [PO4]': 0.01e-3, # 0.95 mg/L as PO4
            'total [S--]': 0.01e-3, # 0.34 mg/L as S--
            'total [CN]': 0.0001e-3, # 0.0027 mg/L as CN
            'Total [SO3]': 0.001e-3, # 0.08 mg/L as SO3
            'Total [F]': 0.01e-3,    # 0.19 mg/L as F
            'total [Si]': 0.01e-3,   # 0.96 mg/L as Si
            'Total [B]': 0.01e-3,    # 0.61 mg/L as B
            'Total [ClO]': 0.001e-3, # 0.07 mg/L as ClO
            'Total [AsO4]': 0.001e-3, # 0.15 mg/L as AsO4
            'Total [NO2]': 0.01e-3,  # 0.46 mg/L as NO2
            'MnO4': 0.001e-3,    # 0.16 mg/L as MnO4
        }
        
        for species, value in sample_values.items():
            if species in self.ion_widgets:
                self.ion_widgets[species].set_mol_l_value(value)
    
    def clear_all_inputs(self):
        """Clear all input fields."""
        self.ph_input.setValue(7.0)
        self.temp_input.setValue(25.0)
        self.activity_model_combo.setCurrentText('auto')
        self.engine_combo.setCurrentText('Enhanced')
        
        for widget in self.ion_widgets.values():
            widget.clear()
    
    def collect_input_data(self):
        """Collect all input data."""
        input_data = {
            'pH': self.ph_input.value(),
            'temperature': self.temp_input.value(),
            'activity_model': self.activity_model_combo.currentText(),
            'engine': self.engine_combo.currentText(),
            'units': 'mol/L',  # Always use mol/L for engine
            'species': {}
        }
        
        # Collect species concentrations
        for species_name, widget in self.ion_widgets.items():
            concentration = widget.get_mol_l_value()
            if concentration > 0:
                input_data['species'][species_name] = concentration
        
        return input_data 

    def on_calculate_clicked(self):
        """Handle calculate button click."""
        try:
            # Collect input data
            input_data = self.collect_input_data()
            
            # Emit calculation request
            self.calculation_requested.emit(input_data)
            
        except Exception as e:
            print(f"Error in calculation: {e}")
    
    def on_charge_adjusted(self, species, new_value):
        """Handle charge balance adjustment."""
        # Update the ion widget with the new value
        if species in self.ion_widgets:
            self.ion_widgets[species].set_mol_l_value(new_value)
    
    def update_charge_balance(self):
        """Update the charge balance calculation."""
        if self.charge_balance_widget and not self._updating_charge_balance:
            self._updating_charge_balance = True
            try:
                self.charge_balance_widget.calculate_charge_balance()
            finally:
                self._updating_charge_balance = False
    
    def on_ph_changed(self, ph_value):
        """Handle pH changes and update H+ and OH- values."""
        # Temporarily block charge balance updates to prevent recursion
        self._updating_charge_balance = True
        try:
            # Get current temperature
            temperature_c = self.temp_input.value()
            
            # Calculate H+ concentration from pH
            h_plus_mol_l = 10**(-ph_value)
            
            # Calculate OH- concentration using temperature-dependent pKw
            from engine_working_unified import WorkingEngine
            temp_engine = WorkingEngine()  # Create temporary engine for pKw calculation
            pkw = temp_engine.calculate_pKw(temperature_c)
            
            # Correct formula: [OH-] = 10^(pH - pKw)
            # At 25°C, pKw = 14.0, so for pH = 7, OH- = 10^(7-14) = 10^(-7) = 1e-7
            oh_minus_mol_l = 10**(ph_value - pkw)
            
            # Update H+ widget if it exists using silent method
            if "H+" in self.ion_widgets:
                h_plus_widget = self.ion_widgets["H+"]
                h_plus_widget.blockSignals(True)
                try:
                    h_plus_widget.set_mol_l_value(h_plus_mol_l)
                finally:
                    h_plus_widget.blockSignals(False)
            
            # Update OH- widget if it exists using silent method
            if "OH-" in self.ion_widgets:
                oh_minus_widget = self.ion_widgets["OH-"]
                oh_minus_widget.blockSignals(True)
                try:
                    oh_minus_widget.set_mol_l_value(oh_minus_mol_l)
                finally:
                    oh_minus_widget.blockSignals(False)
                    
        finally:
            self._updating_charge_balance = False
            
    def on_temperature_changed(self, temperature_value):
        """Handle temperature changes and update pH-dependent values."""
        # Temporarily block charge balance updates to prevent recursion
        self._updating_charge_balance = True
        try:
            # Get current pH
            ph_value = self.ph_input.value()
            
            # Calculate H+ concentration from pH
            h_plus_mol_l = 10**(-ph_value)
            
            # Calculate OH- concentration using temperature-dependent pKw
            from engine_working_unified import WorkingEngine
            temp_engine = WorkingEngine()  # Create temporary engine for pKw calculation
            pkw = temp_engine.calculate_pKw(temperature_value)
            # Correct formula: [OH-] = 10^(pH - pKw)
            oh_minus_mol_l = 10**(ph_value - pkw)
            
            # Update H+ widget if it exists using silent method
            if "H+" in self.ion_widgets:
                h_plus_widget = self.ion_widgets["H+"]
                h_plus_widget.blockSignals(True)
                try:
                    h_plus_widget.set_mol_l_value(h_plus_mol_l)
                finally:
                    h_plus_widget.blockSignals(False)
            
            # Update OH- widget if it exists using silent method
            if "OH-" in self.ion_widgets:
                oh_minus_widget = self.ion_widgets["OH-"]
                oh_minus_widget.blockSignals(True)
                try:
                    oh_minus_widget.set_mol_l_value(oh_minus_mol_l)
                finally:
                    oh_minus_widget.blockSignals(False)
        finally:
            self._updating_charge_balance = False
            
    def on_ion_value_changed(self, ion_name, new_value):
        """Handle ion value changes and update charge balance."""
        # Update charge balance when any ion value changes (only if not already updating)
        if not self._updating_charge_balance:
            self.update_charge_balance()

