# =============================================================================
# REDOX UTILITIES
# =============================================================================

import math
from PySide6.QtWidgets import QTableWidgetItem
from PySide6.QtGui import QColor, QFont
from ..core.constants import REDOX_COUPLES, MOLECULAR_WEIGHTS


class RedoxUtils:
    """Redox calculation utilities for the main window."""
    
    def __init__(self, main_window):
        self.main_window = main_window
    
    def calculate_orp_from_eh(self, eh_volts, temperature_c=25.0):
        """Convert Eh (V) to ORP (mV) using Ag/AgCl electrode reference."""
        # Ag/AgCl electrode reference potential
        E0_AgAgCl_25C = 0.1976  # V
        
        # Temperature correction for Ag/AgCl electrode
        temp_correction = -0.0006 * (temperature_c - 25.0)
        E0_AgAgCl = E0_AgAgCl_25C + temp_correction
        
        # Convert Eh to ORP
        orp_volts = eh_volts - E0_AgAgCl
        orp_mv = orp_volts * 1000
        
        return orp_mv
    
    def calculate_redox_water_quality(self):
        """Calculate Eh and ORP values for water quality display."""
        try:
            # Only calculate if we have some input data
            if not hasattr(self.main_window, 'ion_edits') or not hasattr(self.main_window, 'anion_edits') or not hasattr(self.main_window, 'redox_edits'):
                return
                
            # Collect current input concentrations
            user_input = {}
            
            # Collect cation totals
            for ion, edits in self.main_window.ion_edits.items():
                val = edits['mg/L'].text().strip()
                if val:
                    user_input[ion] = float(val)
            
            # Collect anion totals
            for ion, edits in self.main_window.anion_edits.items():
                val = edits['mg/L'].text().strip()
                if val:
                    user_input[ion] = float(val)
            
            # Collect redox species totals
            for ion, edits in self.main_window.redox_edits.items():
                val = edits['mg/L'].text().strip()
                if val:
                    user_input[ion] = float(val)
            
            temp = float(self.main_window.temp_input.text() or 25.0)
            ph = float(self.main_window.ph_input.text() or 7.0)
            
            # Validate input ranges
            if temp < 0 or temp > 100:
                temp = 25.0  # Default to room temperature
            if ph < 0 or ph > 14:
                ph = 7.0  # Default to neutral pH
            
            # Convert mg/L to mol/L
            user_input_mol = {}
            for ion, val_mg in user_input.items():
                if ion in MOLECULAR_WEIGHTS:
                    user_input_mol[ion] = val_mg / (MOLECULAR_WEIGHTS[ion] * 1000)
                else:
                    user_input_mol[ion] = val_mg / 1000  # Default conversion
            
            # Get speciation results
            from enhanced_geochemical_engine.engine import Engine
            engine = Engine()
            speciation_results = engine.speciate_weak_acids(user_input_mol, ph, temp)
            
            # Create formatted results structure
            formatted_molkg = {
                "individual_species": speciation_results,
                "precipitation": {}  # Empty for now
            }
            formatted_mmoll = {
                "individual_species": {k: v * 1000 for k, v in speciation_results.items()}
            }
            
            # Calculate redox couples and get final Eh
            final_eh = 0.0
            valid_couples = 0
            
            for couple_name, couple_data in REDOX_COUPLES.items():
                oxidized = couple_data["oxidized"]
                reduced = couple_data["reduced"]
                E0 = couple_data["E0"]
                n = couple_data["n"]
                weight = couple_data["weight"]
                
                # Get concentrations
                ox_conc = speciation_results.get(oxidized, 0.0)
                red_conc = speciation_results.get(reduced, 0.0)
                
                # Handle special cases
                if oxidized == "H2O":
                    ox_conc = 55.5  # mol/L for water
                if reduced == "H2O":
                    red_conc = 55.5  # mol/L for water
                
                # Calculate Eh if both species are present and ratio is valid
                if ox_conc > 0 and red_conc > 0:
                    try:
                        # Nernst equation: Eh = E0 + (RT/nF) * ln([ox]/[red])
                        R = 8.314  # J/(mol·K)
                        F = 96485  # C/mol
                        T = temp + 273.15  # K
                        
                        # Calculate Eh
                        ratio = ox_conc / red_conc
                        if ratio > 0:  # Ensure ratio is positive for log calculation
                            eh = E0 + (R * T / (n * F)) * math.log(ratio)
                            
                            # Add to weighted average
                            final_eh += eh * weight
                            valid_couples += 1
                    except (ValueError, ZeroDivisionError):
                        # Skip this couple if calculation fails
                        continue
            
            # Calculate final Eh (weighted average)
            if valid_couples > 0:
                # Normalize by the sum of weights of valid couples only
                total_weight = sum(couple["weight"] for couple in REDOX_COUPLES.values())
                final_eh = final_eh / total_weight
            else:
                final_eh = 0.0  # Default to neutral
            
            # Calculate ORP
            final_orp = self.calculate_orp_from_eh(final_eh, temp)
            
            # Determine redox status
            if final_eh > 0.2:
                redox_status = "Oxidizing"
                status_color = "#ffcccc"  # Light red
            elif final_eh < -0.2:
                redox_status = "Reducing"
                status_color = "#ccf2ff"  # Light blue
            else:
                redox_status = "Neutral"
                status_color = "#e8f5e8"  # Light green
            
            # Update display
            if hasattr(self.main_window, 'eh_value'):
                self.main_window.eh_value.setText(f"{final_eh:.3f} V")
            if hasattr(self.main_window, 'orp_value'):
                self.main_window.orp_value.setText(f"{final_orp:.0f} mV")
            if hasattr(self.main_window, 'redox_status_value'):
                self.main_window.redox_status_value.setText(redox_status)
                self.main_window.redox_status_value.setStyleSheet(f"background: {status_color}; padding: 3px 6px; border-radius: 3px; border: 1px solid #28A745; font-size: 11px;")
            
        except Exception as e:
            # Set default values if calculation fails
            if hasattr(self.main_window, 'eh_value'):
                self.main_window.eh_value.setText("0.000 V")
            if hasattr(self.main_window, 'orp_value'):
                self.main_window.orp_value.setText("0 mV")
            if hasattr(self.main_window, 'redox_status_value'):
                self.main_window.redox_status_value.setText("Neutral")
    
    def populate_redox_table(self, formatted_molkg, formatted_mmoll):
        """Populate the redox table with calculated values."""
        try:
            if not hasattr(self.main_window, 'redox_table'):
                return
                
            # Clear existing table
            self.main_window.redox_table.setRowCount(0)
            
            # Get speciation results
            speciation_results = formatted_molkg["individual_species"]
            precipitation_results = formatted_molkg.get("precipitation", {})
            
            # Define redox couples with detailed information
            redox_couples = {
                "Fe++/Fe+++": {
                    "oxidized": "Fe+++", "reduced": "Fe++", "E0": 0.77, "n": 1,
                    "reaction": "Fe+++ + e- = Fe++",
                    "typical_ox": 0.5, "typical_red": 0.2,
                    "recommendation": "Add Fe+++ (0.1-1 mg/L) for oxidizing conditions",
                    "weight": 0.25
                },
                "NO3-/NO2-": {
                    "oxidized": "NO3-", "reduced": "NO2-", "E0": 0.94, "n": 2,
                    "reaction": "NO3- + 2H+ + 2e- = NO2- + H2O",
                    "typical_ox": 3.0, "typical_red": 0.1,
                    "recommendation": "Add NO3- (1-10 mg/L) for oxidizing conditions",
                    "weight": 0.20
                },
                "Mn++/MnO2": {
                    "oxidized": "MnO2(s)", "reduced": "Mn++", "E0": 1.23, "n": 2,
                    "reaction": "MnO2(s) + 4H+ + 2e- = Mn++ + 2H2O",
                    "typical_ox": 0.0, "typical_red": 0.1,
                    "recommendation": "Add Mn++ (0.1-1 mg/L) for reducing conditions",
                    "weight": 0.15
                },
                "Mn++/MnO4-": {
                    "oxidized": "MnO4-", "reduced": "Mn++", "E0": 1.51, "n": 5,
                    "reaction": "MnO4- + 8H+ + 5e- = Mn++ + 4H2O",
                    "typical_ox": 0.5, "typical_red": 0.1,
                    "recommendation": "Add MnO4- (0.5-2 mg/L) for oxidation treatment",
                    "weight": 0.10
                },
                "Mn++/Mn(OH)2": {
                    "oxidized": "Mn(OH)2(s)", "reduced": "Mn++", "E0": 0.95, "n": 2,
                    "reaction": "Mn(OH)2(s) + 2H+ + 2e- = Mn++ + 2H2O",
                    "typical_ox": 0.0, "typical_red": 0.1,
                    "recommendation": "Add Mn++ (0.1-1 mg/L) for reducing conditions",
                    "weight": 0.05
                },
                "SO4--/HS-": {
                    "oxidized": "SO4--", "reduced": "HS-", "E0": -0.22, "n": 8,
                    "reaction": "SO4-- + 9H+ + 8e- = HS- + 4H2O",
                    "typical_ox": 40.0, "typical_red": 0.1,
                    "recommendation": "Add HS- (0.1-1 mg/L) for reducing conditions",
                    "weight": 0.15
                },
                "O2/H2O": {
                    "oxidized": "O2(aq)", "reduced": "H2O", "E0": 1.23, "n": 4,
                    "reaction": "O2(aq) + 4H+ + 4e- = 2H2O",
                    "typical_ox": 8.0, "typical_red": 55.5,
                    "recommendation": "Add O2(aq) (5-10 mg/L) for aerobic conditions",
                    "weight": 0.10
                },
                "ClO-/Cl-": {
                    "oxidized": "ClO-", "reduced": "Cl-", "E0": 0.89, "n": 2,
                    "reaction": "ClO- + H2O + 2e- = Cl- + 2OH-",
                    "typical_ox": 0.0, "typical_red": 100.0,
                    "recommendation": "Add ClO- (1-5 mg/L) for disinfection",
                    "weight": 0.05
                },
                "CN-/HCN": {
                    "oxidized": "CN-", "reduced": "HCN", "E0": -0.97, "n": 2,
                    "reaction": "CN- + 2H+ + 2e- = HCN",
                    "typical_ox": 1.0, "typical_red": 0.1,
                    "recommendation": "Add HCN (0.1-1 mg/L) for reducing conditions",
                    "weight": 0.05
                },
                "CN-/OCN-": {
                    "oxidized": "OCN-", "reduced": "CN-", "E0": 0.33, "n": 2,
                    "reaction": "OCN- + H2O + 2e- = CN- + 2OH-",
                    "typical_ox": 0.1, "typical_red": 1.0,
                    "recommendation": "Add OCN- (0.1-1 mg/L) for oxidizing conditions",
                    "weight": 0.03
                },
                "CN-/SCN-": {
                    "oxidized": "SCN-", "reduced": "CN-", "E0": 0.77, "n": 2,
                    "reaction": "SCN- + 2e- = CN- + S--",
                    "typical_ox": 0.0, "typical_red": 1.0,
                    "recommendation": "Add SCN- (0.1-1 mg/L) for thiocyanate chemistry",
                    "weight": 0.02
                }
            }
            
            # Calculate temperature and pH
            temp = float(self.main_window.temp_input.text() or 25.0)
            ph = float(self.main_window.ph_input.text() or 7.0)
            
            # Process each redox couple
            redox_rows = []
            final_eh = 0.0
            total_weight = 0.0
            
            for couple_name, couple_data in redox_couples.items():
                oxidized = couple_data["oxidized"]
                reduced = couple_data["reduced"]
                E0 = couple_data["E0"]
                n = couple_data["n"]
                weight = couple_data["weight"]
                
                # Get concentrations
                ox_conc = speciation_results.get(oxidized, 0.0)
                red_conc = speciation_results.get(reduced, 0.0)
                
                # Check precipitation results for solid phases
                if oxidized.endswith("(s)"):
                    ox_conc = precipitation_results.get(oxidized, 0.0)
                if reduced.endswith("(s)"):
                    red_conc = precipitation_results.get(reduced, 0.0)
                
                # Handle special cases
                if oxidized == "H2O":
                    ox_conc = 55.5  # mol/L for water
                if reduced == "H2O":
                    red_conc = 55.5  # mol/L for water
                
                # Calculate ratio and Eh
                ratio = ox_conc / red_conc if red_conc > 0 else 0.0
                eh = 0.0
                orp = 0.0
                status = "Missing both"
                recommendation = couple_data["recommendation"]
                
                if ox_conc > 0 and red_conc > 0:
                    try:
                        # Nernst equation
                        R = 8.314  # J/(mol·K)
                        F = 96485  # C/mol
                        T = temp + 273.15  # K
                        
                        if ratio > 0:
                            eh = E0 + (R * T / (n * F)) * math.log(ratio)
                            orp = self.calculate_orp_from_eh(eh, temp)
                            status = "Complete"
                            
                            # Add to final Eh calculation
                            final_eh += eh * weight
                            total_weight += weight
                    except (ValueError, ZeroDivisionError):
                        status = "Calculation error"
                elif ox_conc > 0:
                    status = f"Missing {reduced}"
                    recommendation = f"Add {reduced} for complete redox couple"
                elif red_conc > 0:
                    status = f"Missing {oxidized}"
                    recommendation = f"Add {oxidized} for complete redox couple"
                
                redox_rows.append({
                    "couple": couple_name,
                    "oxidized": oxidized,
                    "reduced": reduced,
                    "ratio": ratio,
                    "eh": eh,
                    "orp": orp,
                    "status": status,
                    "recommendation": recommendation,
                    "weight": weight
                })
            
            # Calculate final Eh
            if total_weight > 0:
                final_eh = final_eh / total_weight
            final_orp = self.calculate_orp_from_eh(final_eh, temp)
            
            # Add final Eh row
            redox_rows.append({
                "couple": "FINAL Eh",
                "oxidized": "",
                "reduced": "",
                "ratio": 0.0,
                "eh": final_eh,
                "orp": final_orp,
                "status": "Weighted Average",
                "recommendation": "Overall redox potential (Ag/AgCl ref.)",
                "weight": 0.0
            })
            
            # Populate table
            self.main_window.redox_table.setRowCount(len(redox_rows))
            
            for i, row_data in enumerate(redox_rows):
                # Set row data
                self.main_window.redox_table.setItem(i, 0, QTableWidgetItem(row_data["couple"]))
                self.main_window.redox_table.setItem(i, 1, QTableWidgetItem(row_data["oxidized"]))
                self.main_window.redox_table.setItem(i, 2, QTableWidgetItem(row_data["reduced"]))
                self.main_window.redox_table.setItem(i, 3, QTableWidgetItem(f"{row_data['ratio']:.2e}"))
                self.main_window.redox_table.setItem(i, 4, QTableWidgetItem(f"{row_data['eh']:.3f}"))
                self.main_window.redox_table.setItem(i, 5, QTableWidgetItem(f"{row_data['orp']:.0f}"))
                self.main_window.redox_table.setItem(i, 6, QTableWidgetItem(row_data["status"]))
                self.main_window.redox_table.setItem(i, 7, QTableWidgetItem(row_data["recommendation"]))
                self.main_window.redox_table.setItem(i, 8, QTableWidgetItem(f"{row_data['weight']:.2f}"))
                
                # Color coding for final Eh row
                if row_data["couple"] == "FINAL Eh":
                    for col in range(9):
                        item = self.main_window.redox_table.item(i, col)
                        if item:
                            item.setBackground(QColor(255, 255, 0))  # Yellow background
                            item.setFont(QFont("Arial", 10, QFont.Bold))
                    
                    # Color code Eh and ORP based on redox conditions
                    eh_item = self.main_window.redox_table.item(i, 4)
                    orp_item = self.main_window.redox_table.item(i, 5)
                    
                    if final_eh > 0.2:
                        eh_item.setBackground(QColor(255, 200, 200))  # Light red
                        orp_item.setBackground(QColor(255, 200, 200))
                    elif final_eh < -0.2:
                        eh_item.setBackground(QColor(200, 200, 255))  # Light blue
                        orp_item.setBackground(QColor(200, 200, 255))
                    else:
                        eh_item.setBackground(QColor(200, 255, 200))  # Light green
                        orp_item.setBackground(QColor(200, 255, 200))
                else:
                    # Color code status column
                    status_item = self.main_window.redox_table.item(i, 6)
                    if row_data["status"] == "Complete":
                        status_item.setBackground(QColor(200, 255, 200))  # Green
                    elif "Missing" in row_data["status"]:
                        status_item.setBackground(QColor(255, 255, 200))  # Yellow
                    else:
                        status_item.setBackground(QColor(255, 200, 200))  # Red
                    
                    # Color code Eh column
                    eh_item = self.main_window.redox_table.item(i, 4)
                    if row_data["eh"] > 0.2:
                        eh_item.setBackground(QColor(255, 200, 200))  # Light red
                    elif row_data["eh"] < -0.2:
                        eh_item.setBackground(QColor(200, 200, 255))  # Light blue
                    else:
                        eh_item.setBackground(QColor(200, 255, 200))  # Light green
                    
                    # Color code ORP column
                    orp_item = self.main_window.redox_table.item(i, 5)
                    if row_data["orp"] > 200:
                        orp_item.setBackground(QColor(255, 200, 200))  # Light red
                    elif row_data["orp"] < -200:
                        orp_item.setBackground(QColor(200, 200, 255))  # Light blue
                    else:
                        orp_item.setBackground(QColor(200, 255, 200))  # Light green
                        
        except Exception as e:
            # Handle any errors in redox table population
            pass 