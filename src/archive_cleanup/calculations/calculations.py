# =============================================================================
# CALCULATIONS
# =============================================================================

from PySide6.QtWidgets import QLabel, QPushButton, QGroupBox, QVBoxLayout, QHBoxLayout, QSizePolicy
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from ..core.constants import MOLECULAR_WEIGHTS, VALENCE


class Calculations:
    """Calculation and computation methods for the main window."""
    
    def __init__(self, main_window):
        self.main_window = main_window
    
    def setup_unit_sync(self, ion, edits, mw, valence):
        """Helper to prevent recursive updates."""
        def on_edit(changed_unit):
            try:
                # Get the value from the changed unit
                changed_text = edits[changed_unit].text().strip()
                if not changed_text:
                    return
                
                changed_value = float(changed_text)
                
                # Update other units based on the changed unit
                if changed_unit == "mg/L":
                    # Convert mg/L to other units
                    ppm = changed_value  # 1:1 for dilute solutions
                    mol_l = changed_value / (mw * 1000) if mw else 0
                    meq_l = (changed_value / mw) * valence if mw and valence else 0
                    
                    edits["ppm"].setText(f"{ppm:.2f}")
                    edits["mol/L"].setText(f"{mol_l:.2e}")
                    edits["meq/L"].setText(f"{meq_l:.2f}")
                    
                elif changed_unit == "ppm":
                    # Convert ppm to other units (same as mg/L for dilute solutions)
                    mg_l = changed_value
                    mol_l = changed_value / (mw * 1000) if mw else 0
                    meq_l = (changed_value / mw) * valence if mw and valence else 0
                    
                    edits["mg/L"].setText(f"{mg_l:.2f}")
                    edits["mol/L"].setText(f"{mol_l:.2e}")
                    edits["meq/L"].setText(f"{meq_l:.2f}")
                    
                elif changed_unit == "mol/L":
                    # Convert mol/L to other units
                    mg_l = changed_value * mw * 1000 if mw else 0
                    ppm = mg_l  # 1:1 for dilute solutions
                    meq_l = changed_value * valence if valence else 0
                    
                    edits["mg/L"].setText(f"{mg_l:.2f}")
                    edits["ppm"].setText(f"{ppm:.2f}")
                    edits["meq/L"].setText(f"{meq_l:.2f}")
                    
                elif changed_unit == "meq/L":
                    # Convert meq/L to other units
                    mol_l = changed_value / valence if valence else 0
                    mg_l = mol_l * mw * 1000 if mw else 0
                    ppm = mg_l  # 1:1 for dilute solutions
                    
                    edits["mg/L"].setText(f"{mg_l:.2f}")
                    edits["ppm"].setText(f"{ppm:.2f}")
                    edits["mol/L"].setText(f"{mol_l:.2e}")
                
                # Trigger charge balance update
                self.main_window._update_charge_balance_and_water_quality()
                
            except ValueError:
                # If conversion fails, just ignore
                pass
        
        # Connect all edit fields to the sync function
        for unit, edit in edits.items():
            edit.textChanged.connect(lambda text, u=unit: on_edit(u))
    
    def calculate_charge_balance(self):
        """Calculate charge balance from current input values."""
        try:
            total_cations_meq_l = 0.0
            total_anions_meq_l = 0.0
            
            # Calculate cations
            for ion, edits in self.main_window.ion_edits.items():
                try:
                    meq_l_text = edits['meq/L'].text().strip()
                    if meq_l_text:
                        meq_l = float(meq_l_text)
                        total_cations_meq_l += meq_l
                except ValueError:
                    continue
            
            # Calculate anions
            for ion, edits in self.main_window.anion_edits.items():
                try:
                    meq_l_text = edits['meq/L'].text().strip()
                    if meq_l_text:
                        meq_l = float(meq_l_text)
                        total_anions_meq_l += meq_l
                except ValueError:
                    continue
            
            # Add H+ and OH- if available
            if hasattr(self.main_window, 'h_plus_meq_l'):
                total_cations_meq_l += self.main_window.h_plus_meq_l
            if hasattr(self.main_window, 'oh_minus_meq_l'):
                total_anions_meq_l += self.main_window.oh_minus_meq_l
            
            # Calculate difference and percentage
            difference = total_cations_meq_l - total_anions_meq_l
            total_charge = total_cations_meq_l + total_anions_meq_l
            
            if total_charge > 0:
                percentage_diff = abs(difference) / total_charge * 100
            else:
                percentage_diff = 0.0
            
            # Store results
            self.main_window.charge_balance_data = {
                "total_cations": total_cations_meq_l,
                "total_anions": total_anions_meq_l,
                "difference": difference,
                "percentage_diff": percentage_diff
            }
            
            return self.main_window.charge_balance_data
            
        except Exception as e:
            # Return default values if calculation fails
            return {
                "total_cations": 0.0,
                "total_anions": 0.0,
                "difference": 0.0,
                "percentage_diff": 0.0
            }
    
    def create_charge_balance_display(self):
        """Create and update the charge balance display."""
        try:
            # Calculate charge balance
            balance_data = self.calculate_charge_balance()
            self.main_window.charge_balance_data = balance_data
            
            # Create charge balance group
            charge_balance_group = QGroupBox("Charge Balance")
            charge_balance_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 11px; border: 2px solid #E74C3C; border-radius: 5px; margin-top: 8px; background: #fdf2f2; } QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 2px 0 2px; }")
            charge_balance_group.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
            
            layout = QVBoxLayout()
            layout.setSpacing(4)
            layout.setContentsMargins(8, 8, 8, 8)
            
            # Display values
            cations_label = QLabel(f"Total Cations: {balance_data['total_cations']:.2f} meq/L")
            cations_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 10px;")
            layout.addWidget(cations_label)
            
            anions_label = QLabel(f"Total Anions: {balance_data['total_anions']:.2f} meq/L")
            anions_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 10px;")
            layout.addWidget(anions_label)
            
            difference_label = QLabel(f"Difference: {balance_data['difference']:.2f} meq/L")
            difference_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 10px;")
            layout.addWidget(difference_label)
            
            percentage_label = QLabel(f"Percentage: {balance_data['percentage_diff']:.1f}%")
            percentage_label.setStyleSheet("font-weight: bold; color: #2c3e50; font-size: 10px;")
            layout.addWidget(percentage_label)
            
            # Store percentage for equilibrate button
            self.main_window.charge_balance_percentage = balance_data['percentage_diff']
            
            # Add equilibrate button
            equilibrate_layout = QHBoxLayout()
            
            if balance_data['percentage_diff'] < 5.0:
                equilibrate_text = "Charge Balance OK (<5%)"
                button_enabled = False
                button_color = "#28A745"  # Green
            else:
                if balance_data['difference'] > 0:
                    equilibrate_text = "Equilibrate by Cl⁻"
                    button_enabled = True
                    button_color = "#E74C3C"  # Red
                else:
                    equilibrate_text = "Equilibrate by Na⁺"
                    button_enabled = True
                    button_color = "#E74C3C"  # Red
            
            self.main_window.equilibrate_button = QPushButton(equilibrate_text)
            self.main_window.equilibrate_button.setEnabled(button_enabled)
            self.main_window.equilibrate_button.setStyleSheet(f"QPushButton {{ background-color: {button_color}; color: white; border: none; padding: 4px 8px; border-radius: 3px; font-size: 9px; font-weight: bold; }} QPushButton:disabled {{ background-color: #95a5a6; }}")
            self.main_window.equilibrate_button.clicked.connect(self.main_window._equilibrate_charge_balance)
            
            equilibrate_layout.addWidget(self.main_window.equilibrate_button)
            layout.addLayout(equilibrate_layout)
            
            charge_balance_group.setLayout(layout)
            
            # Replace existing charge balance group if it exists
            if hasattr(self.main_window, 'charge_balance_group'):
                # Remove old group from layout
                if self.main_window.charge_balance_group.parent():
                    self.main_window.charge_balance_group.parent().layout().removeWidget(self.main_window.charge_balance_group)
                    self.main_window.charge_balance_group.deleteLater()
            
            self.main_window.charge_balance_group = charge_balance_group
            return charge_balance_group
            
        except Exception as e:
            # Return a simple error display if calculation fails
            error_group = QGroupBox("Charge Balance")
            error_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 11px; border: 2px solid #E74C3C; border-radius: 5px; margin-top: 8px; background: #fdf2f2; }")
            error_layout = QVBoxLayout()
            error_label = QLabel("Error calculating charge balance")
            error_label.setStyleSheet("color: #E74C3C; font-size: 10px;")
            error_layout.addWidget(error_label)
            error_group.setLayout(error_layout)
            return error_group
    
    def update_h_plus_oh_minus(self):
        """Calculate and update H+ and OH- values based on pH and temperature."""
        try:
            # Get current pH and temperature
            ph = float(self.main_window.ph_input.text() or 7.0)
            temp = float(self.main_window.temp_input.text() or 25.0)
            
            # Calculate H+ concentration
            h_plus_mol_l = 10**(-ph)
            h_plus_mg_l = h_plus_mol_l * 1.008 * 1000  # H+ molecular weight = 1.008
            h_plus_meq_l = h_plus_mol_l * 1000  # H+ has charge +1
            h_plus_ppm = h_plus_meq_l * 50  # Convert meq/L to ppm CaCO3 (50 mg CaCO3 per meq)
            
            # Calculate temperature-dependent pKw
            try:
                from enhanced_geochemical_engine.engine import Engine
                engine = Engine()
                pKw = engine.calculate_pKw(temp)
            except:
                # Fallback to simple temperature dependence
                pKw = 14.0 - 0.0001 * (temp - 25) - 0.0000001 * (temp - 25)**2
            
            # Calculate OH- concentration
            oh_minus_mol_l = 10**(-pKw + ph)
            oh_minus_mg_l = oh_minus_mol_l * 17.008 * 1000  # OH- molecular weight = 17.008
            oh_minus_meq_l = oh_minus_mol_l * 1000  # OH- has charge -1
            oh_minus_ppm = oh_minus_meq_l * 50  # Convert meq/L to ppm CaCO3
            
            # Update H+ fields if they exist
            if hasattr(self.main_window, 'h_plus_edits'):
                self.main_window.h_plus_edits['mg/L'].setText(f"{h_plus_mg_l:.2e}")
                self.main_window.h_plus_edits['ppm'].setText(f"{h_plus_ppm:.2e}")
                self.main_window.h_plus_edits['mol/L'].setText(f"{h_plus_mol_l:.2e}")
                self.main_window.h_plus_edits['meq/L'].setText(f"{h_plus_meq_l:.2e}")
            
            # Update OH- fields if they exist
            if hasattr(self.main_window, 'oh_minus_edits'):
                self.main_window.oh_minus_edits['mg/L'].setText(f"{oh_minus_mg_l:.2e}")
                self.main_window.oh_minus_edits['ppm'].setText(f"{oh_minus_ppm:.2e}")
                self.main_window.oh_minus_edits['mol/L'].setText(f"{oh_minus_mol_l:.2e}")
                self.main_window.oh_minus_edits['meq/L'].setText(f"{oh_minus_meq_l:.2e}")
            
            # Store values for charge balance calculation
            self.main_window.h_plus_meq_l = h_plus_meq_l
            self.main_window.oh_minus_meq_l = oh_minus_meq_l
            
        except Exception as e:
            # Silently handle any calculation errors
            pass
    
    def calculate_water_quality_parameters(self):
        """Calculate and update water quality parameters based on current input."""
        try:
            # Calculate TDS (Total Dissolved Solids) - sum of all mg/L values
            tds_mg_l = 0.0
            for ion, edits in self.main_window.ion_edits.items():
                try:
                    val = float(edits['mg/L'].text() or 0)
                    tds_mg_l += val
                except ValueError:
                    continue
            for ion, edits in self.main_window.anion_edits.items():
                try:
                    val = float(edits['mg/L'].text() or 0)
                    tds_mg_l += val
                except ValueError:
                    continue
            
            self.main_window.tds_value.setText(f"{tds_mg_l:.1f} mg/L")
            
            # Calculate M-Alkalinity (simplified - based on HCO3-)
            m_alk_mg_l = 0.0
            if 'total [HCO3]' in self.main_window.anion_edits:
                try:
                    hco3_mg_l = float(self.main_window.anion_edits['total [HCO3]']['mg/L'].text() or 0)
                    # Convert HCO3- to CaCO3 equivalent (50 mg/L HCO3- ≈ 41 mg/L CaCO3)
                    m_alk_mg_l = hco3_mg_l * 0.82  # Simplified conversion factor
                except ValueError:
                    pass
            
            self.main_window.m_alk_value.setText(f"{m_alk_mg_l:.1f} mg/L CaCO₃")
            
            # Calculate density (empirical formula based on TDS and temperature)
            temp_c = float(self.main_window.temp_input.text() or 25.0)
            # Simplified density calculation: ρ = ρ₀ + 0.0007 × TDS + temperature correction
            base_density = 0.997  # Density of pure water at 25°C
            tds_correction = 0.0007 * tds_mg_l / 1000  # Convert mg/L to g/L
            temp_correction = -0.0002 * (temp_c - 25.0)  # Temperature effect
            density = base_density + tds_correction + temp_correction
            
            self.main_window.density_value.setText(f"{density:.3f} g/cm³")
            
            # Calculate viscosity (simplified - temperature dependent)
            # Simplified viscosity calculation for water with dissolved solids
            base_viscosity = 0.890  # cP at 25°C
            temp_viscosity_correction = -0.02 * (temp_c - 25.0)  # Temperature effect
            tds_viscosity_correction = 0.0001 * tds_mg_l / 1000  # TDS effect
            viscosity = base_viscosity + temp_viscosity_correction + tds_viscosity_correction
            
            # Ensure viscosity doesn't go below reasonable values
            viscosity = max(viscosity, 0.5)
            
            self.main_window.viscosity_value.setText(f"{viscosity:.3f} cP")
            
        except Exception as e:
            # Set default values if calculation fails
            self.main_window.tds_value.setText("0.0 mg/L")
            self.main_window.m_alk_value.setText("0.0 mg/L CaCO₃")
            self.main_window.density_value.setText("1.000 g/cm³")
            self.main_window.viscosity_value.setText("1.000 cP")
    
    def convert_anion_name_to_engine_format(self, gui_ion_name):
        """Convert GUI anion names to engine format for charge balance calculation."""
        # Mapping from GUI names to engine names
        anion_mapping = {
            "Cl": "Cl-",
            "Br": "Br-", 
            "NO3": "NO3-",
            "total [HCO3]": "HCO3-",
            "Total [SO4]": "SO4--",
            "total[PO4]": "PO4---",
            "total [S--]": "S--",
            "total[CN]": "CN-",
            "Total[SO3]": "SO3--",
            "Total[F]": "F-",
            "total[Si]": "SiO4----",
            "Total[B]": "BO3---",
            "Total[ClO]": "ClO-",
            "Total[AsO4]": "AsO4---",
            "Total[NO2]": "NO2-"
        }
        return anion_mapping.get(gui_ion_name, gui_ion_name)
    
    def convert_cation_name_to_engine_format(self, gui_ion_name):
        """Convert GUI cation names to engine format for charge balance calculation."""
        # Mapping from GUI names to engine names
        cation_mapping = {
            "Na": "Na+",
            "K": "K+",
            "Ca": "Ca++",
            "Mg": "Mg++",
            "Sr": "Sr++",
            "total [NH4]": "NH4+",
            "Fe++": "Fe++",
            "Fe+++": "Fe+++",
            "Al+++": "Al+++",
            "Co": "Co++",
            "Cd": "Cd++",
            "Mn": "Mn++",
            "Ni": "Ni++"
        }
        return cation_mapping.get(gui_ion_name, gui_ion_name) 