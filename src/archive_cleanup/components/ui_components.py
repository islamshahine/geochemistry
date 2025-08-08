# =============================================================================
# UI COMPONENTS
# =============================================================================

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QGroupBox, QGridLayout, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from ..core.constants import MOLECULAR_WEIGHTS, VALENCE, UI_STYLES


class UIComponents:
    """UI component creation methods for the main window."""
    
    def __init__(self, main_window):
        self.main_window = main_window
    
    def create_ion_row(self, ion, defaults, mw, valence, parent_layout):
        """Create a row of input fields for a single ion."""
        row_widget = QWidget()
        row_layout = QHBoxLayout()
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(8)
        
        # Ion label with larger width for better readability
        label = QLabel(ion)
        label.setMinimumWidth(70)  # Increased for better readability
        label.setMaximumWidth(70)  # Fixed width for consistency
        label.setStyleSheet(UI_STYLES["label"])
        row_layout.addWidget(label)
        
        # Input fields for different units
        edits = {}
        units = ["mg/L", "ppm", "mol/L", "meq/L"]
        
        for unit in units:
            edit = QLineEdit()
            edit.setMinimumWidth(80)
            edit.setMaximumWidth(80)
            edit.setStyleSheet(UI_STYLES["input_field"])
            
            # Set default value if available
            if unit == "mg/L" and ion in defaults:
                edit.setText(defaults[ion])
            elif unit == "ppm" and ion in defaults:
                # Convert mg/L to ppm (1:1 for dilute solutions)
                try:
                    mg_l = float(defaults[ion])
                    edit.setText(f"{mg_l:.2f}")
                except ValueError:
                    edit.setText("0.00")
            elif unit == "mol/L" and ion in defaults:
                # Convert mg/L to mol/L
                try:
                    mg_l = float(defaults[ion])
                    mol_l = mg_l / (mw * 1000) if mw else 0
                    edit.setText(f"{mol_l:.2e}")
                except ValueError:
                    edit.setText("0.00e+00")
            elif unit == "meq/L" and ion in defaults:
                # Convert mg/L to meq/L
                try:
                    mg_l = float(defaults[ion])
                    meq_l = (mg_l / mw) * valence if mw and valence else 0
                    edit.setText(f"{meq_l:.2f}")
                except ValueError:
                    edit.setText("0.00")
            else:
                edit.setText("0.00")
            
            edits[unit] = edit
            row_layout.addWidget(edit)
            
            # Add unit label
            unit_label = QLabel(unit)
            unit_label.setStyleSheet("color: #2c3e50; font-size: 10px;")
            unit_label.setMinimumWidth(45)
            unit_label.setMaximumWidth(45)
            row_layout.addWidget(unit_label)
        
        row_widget.setLayout(row_layout)
        parent_layout.addWidget(row_widget)
        
        return edits
    
    def create_ion_group(self, title, fields, defaults, mw_dict, valence_dict, trace_metals=None):
        """Create a group of input fields for ions."""
        group = QGroupBox(title)
        group.setStyleSheet(UI_STYLES["group_box"])
        group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        layout = QVBoxLayout()
        layout.setSpacing(4)
        layout.setContentsMargins(8, 8, 8, 8)
        
        # Header row with unit labels
        header_widget = QWidget()
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        
        # Empty space for ion label
        empty_label = QLabel("")
        empty_label.setMinimumWidth(70)
        empty_label.setMaximumWidth(70)
        header_layout.addWidget(empty_label)
        
        # Unit headers
        units = ["mg/L", "ppm", "mol/L", "meq/L"]
        for unit in units:
            unit_header = QLabel(unit)
            unit_header.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 10px;")
            unit_header.setMinimumWidth(80)
            unit_header.setMaximumWidth(80)
            unit_header.setAlignment(Qt.AlignCenter)
            header_layout.addWidget(unit_header)
            
            # Unit label space
            unit_label_space = QLabel("")
            unit_label_space.setMinimumWidth(45)
            unit_label_space.setMaximumWidth(45)
            header_layout.addWidget(unit_label_space)
        
        header_widget.setLayout(header_layout)
        layout.addWidget(header_widget)
        
        # Create input rows for each ion
        ion_edits = {}
        for ion in fields:
            mw = mw_dict.get(ion, 1.0)
            valence = valence_dict.get(ion, 1)
            ion_defaults = defaults.get(ion, "0.0")
            
            # Create row for this ion
            edits = self.create_ion_row(ion, {ion: ion_defaults}, mw, valence, layout)
            ion_edits[ion] = edits
            
            # Set up unit synchronization
            self.main_window._setup_unit_sync(ion, edits, mw, valence)
        
        group.setLayout(layout)
        return group, ion_edits
    
    def add_h_plus_row(self, parent_layout):
        """Add H+ row to the layout."""
        h_plus_widget = QWidget()
        h_plus_layout = QHBoxLayout()
        h_plus_layout.setContentsMargins(0, 0, 0, 0)
        h_plus_layout.setSpacing(8)
        
        # H+ label
        h_plus_label = QLabel("H+")
        h_plus_label.setMinimumWidth(70)
        h_plus_label.setMaximumWidth(70)
        h_plus_label.setStyleSheet(UI_STYLES["label"])
        h_plus_layout.addWidget(h_plus_label)
        
        # H+ input fields (read-only)
        h_plus_edits = {}
        units = ["mg/L", "ppm", "mol/L", "meq/L"]
        
        for unit in units:
            edit = QLineEdit()
            edit.setMinimumWidth(80)
            edit.setMaximumWidth(80)
            edit.setStyleSheet(UI_STYLES["input_field"])
            edit.setReadOnly(True)
            edit.setText("0.00")
            
            h_plus_edits[unit] = edit
            h_plus_layout.addWidget(edit)
            
            # Add unit label
            unit_label = QLabel(unit)
            unit_label.setStyleSheet("color: #2c3e50; font-size: 10px;")
            unit_label.setMinimumWidth(45)
            unit_label.setMaximumWidth(45)
            h_plus_layout.addWidget(unit_label)
        
        h_plus_widget.setLayout(h_plus_layout)
        parent_layout.addWidget(h_plus_widget)
        
        return h_plus_edits
    
    def add_oh_minus_row(self, parent_layout):
        """Add OH- row to the layout."""
        oh_minus_widget = QWidget()
        oh_minus_layout = QHBoxLayout()
        oh_minus_layout.setContentsMargins(0, 0, 0, 0)
        oh_minus_layout.setSpacing(8)
        
        # OH- label
        oh_minus_label = QLabel("OH-")
        oh_minus_label.setMinimumWidth(70)
        oh_minus_label.setMaximumWidth(70)
        oh_minus_label.setStyleSheet(UI_STYLES["label"])
        oh_minus_layout.addWidget(oh_minus_label)
        
        # OH- input fields (read-only)
        oh_minus_edits = {}
        units = ["mg/L", "ppm", "mol/L", "meq/L"]
        
        for unit in units:
            edit = QLineEdit()
            edit.setMinimumWidth(80)
            edit.setMaximumWidth(80)
            edit.setStyleSheet(UI_STYLES["input_field"])
            edit.setReadOnly(True)
            edit.setText("0.00")
            
            oh_minus_edits[unit] = edit
            oh_minus_layout.addWidget(edit)
            
            # Add unit label
            unit_label = QLabel(unit)
            unit_label.setStyleSheet("color: #2c3e50; font-size: 10px;")
            unit_label.setMinimumWidth(45)
            unit_label.setMaximumWidth(45)
            oh_minus_layout.addWidget(unit_label)
        
        oh_minus_widget.setLayout(oh_minus_layout)
        parent_layout.addWidget(oh_minus_widget)
        
        return oh_minus_edits
    
    def create_water_quality_section(self):
        """Create the water quality parameters section."""
        water_quality_group = QGroupBox("Water Quality Parameters")
        water_quality_group.setStyleSheet(UI_STYLES["group_box"])
        water_quality_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        # Compact grid layout (3 rows x 3 columns)
        water_quality_layout = QGridLayout()
        water_quality_layout.setSpacing(12)
        water_quality_layout.setColumnStretch(1, 1)  # Make value columns expand
        water_quality_layout.setColumnStretch(3, 1)
        water_quality_layout.setColumnStretch(5, 1)
        
        # Row 1: Temperature, TDS, Density
        # Temperature
        temp_label = QLabel("Temperature:")
        temp_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.temp_input = QLineEdit()
        self.main_window.temp_input.setPlaceholderText("25.0")
        self.main_window.temp_input.setText("25.0")
        self.main_window.temp_input.setMinimumWidth(60)
        self.main_window.temp_input.setMaximumWidth(60)
        self.main_window.temp_input.setStyleSheet(UI_STYLES["input_field"])
        temp_unit = QLabel("°C")
        temp_unit.setStyleSheet(UI_STYLES["label"])
        water_quality_layout.addWidget(temp_label, 0, 0)
        water_quality_layout.addWidget(self.main_window.temp_input, 0, 1)
        water_quality_layout.addWidget(temp_unit, 0, 2)
        
        # TDS
        tds_label = QLabel("TDS:")
        tds_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.tds_value = QLabel("0.0 mg/L")
        self.main_window.tds_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.tds_value.setMinimumWidth(80)
        water_quality_layout.addWidget(tds_label, 0, 3)
        water_quality_layout.addWidget(self.main_window.tds_value, 0, 4)
        
        # Density
        density_label = QLabel("Density:")
        density_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.density_value = QLabel("1.000 g/cm³")
        self.main_window.density_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.density_value.setMinimumWidth(80)
        water_quality_layout.addWidget(density_label, 0, 5)
        water_quality_layout.addWidget(self.main_window.density_value, 0, 6)
        
        # Row 2: pH, M-Alkalinity, Viscosity
        # pH
        ph_label = QLabel("pH:")
        ph_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.ph_input = QLineEdit()
        self.main_window.ph_input.setPlaceholderText("7.0")
        self.main_window.ph_input.setText("7.0")
        self.main_window.ph_input.setMinimumWidth(60)
        self.main_window.ph_input.setMaximumWidth(60)
        self.main_window.ph_input.setStyleSheet(UI_STYLES["input_field"])
        water_quality_layout.addWidget(ph_label, 1, 0)
        water_quality_layout.addWidget(self.main_window.ph_input, 1, 1)
        
        # M-Alkalinity
        m_alk_label = QLabel("M-Alkalinity:")
        m_alk_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.m_alk_value = QLabel("0.0 mg/L CaCO₃")
        self.main_window.m_alk_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.m_alk_value.setMinimumWidth(80)
        water_quality_layout.addWidget(m_alk_label, 1, 3)
        water_quality_layout.addWidget(self.main_window.m_alk_value, 1, 4)
        
        # Viscosity
        viscosity_label = QLabel("Viscosity:")
        viscosity_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.viscosity_value = QLabel("1.000 cP")
        self.main_window.viscosity_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.viscosity_value.setMinimumWidth(80)
        water_quality_layout.addWidget(viscosity_label, 1, 5)
        water_quality_layout.addWidget(self.main_window.viscosity_value, 1, 6)
        
        # Row 3: Eh, ORP, Redox Status
        # Eh
        eh_label = QLabel("Eh:")
        eh_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.eh_value = QLabel("0.000 V")
        self.main_window.eh_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.eh_value.setMinimumWidth(80)
        water_quality_layout.addWidget(eh_label, 2, 0)
        water_quality_layout.addWidget(self.main_window.eh_value, 2, 1)
        
        # ORP
        orp_label = QLabel("ORP:")
        orp_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.orp_value = QLabel("0 mV")
        self.main_window.orp_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.orp_value.setMinimumWidth(80)
        water_quality_layout.addWidget(orp_label, 2, 3)
        water_quality_layout.addWidget(self.main_window.orp_value, 2, 4)
        
        # Redox Status
        redox_status_label = QLabel("Redox Status:")
        redox_status_label.setStyleSheet(UI_STYLES["label"])
        self.main_window.redox_status_value = QLabel("Neutral")
        self.main_window.redox_status_value.setStyleSheet(UI_STYLES["value_display"])
        self.main_window.redox_status_value.setMinimumWidth(80)
        water_quality_layout.addWidget(redox_status_label, 2, 5)
        water_quality_layout.addWidget(self.main_window.redox_status_value, 2, 6)
        
        water_quality_group.setLayout(water_quality_layout)
        return water_quality_group 