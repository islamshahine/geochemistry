# =============================================================================
# FILE OPERATIONS
# =============================================================================

import json
import os
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget, QVBoxLayout
from PySide6.QtCore import QTimer

from ..core.constants import CATION_FIELDS, ANION_FIELDS, REDOX_SPECIES


class FileOperations:
    """File save/load operations for the main window."""
    
    def __init__(self, main_window):
        self.main_window = main_window
    
    def save_input_set(self):
        """Save current input values to a JSON file."""
        try:
            # Collect current input data
            data = {
                "cations": {k: self.main_window.ion_edits[k]['mg/L'].text() for k in CATION_FIELDS},
                "anions": {k: self.main_window.anion_edits[k]['mg/L'].text() for k in ANION_FIELDS},
                "redox": {k: self.main_window.redox_edits[k]['mg/L'].text() for k in REDOX_SPECIES},
                "temp": self.main_window.temp_input.text(),
                "ph": self.main_window.ph_input.text(),
                "precip": self.main_window.precip_checkbox.isChecked()
            }
            
            # Get save file path
            file_path, _ = QFileDialog.getSaveFileName(
                self.main_window,
                "Save Input Set",
                "",
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                # Ensure .json extension
                if not file_path.endswith('.json'):
                    file_path += '.json'
                
                # Save to file
                with open(file_path, 'w') as f:
                    json.dump(data, f, indent=2)
                
                QMessageBox.information(
                    self.main_window,
                    "Success",
                    f"Input set saved to:\n{file_path}"
                )
                
        except Exception as e:
            QMessageBox.critical(
                self.main_window,
                "Error",
                f"Failed to save input set:\n{str(e)}"
            )
    
    def load_input_set(self):
        """Load input values from a JSON file."""
        try:
            # Get load file path
            file_path, _ = QFileDialog.getOpenFileName(
                self.main_window,
                "Load Input Set",
                "",
                "JSON Files (*.json);;All Files (*)"
            )
            
            if file_path:
                # Load from file
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                # Apply cation values
                for k, v in data.get("cations", {}).items():
                    if k in self.main_window.ion_edits:
                        self.main_window.ion_edits[k]['mg/L'].setText(v)
                
                # Apply anion values
                for k, v in data.get("anions", {}).items():
                    if k in self.main_window.anion_edits:
                        self.main_window.anion_edits[k]['mg/L'].setText(v)
                
                # Apply redox values
                for k, v in data.get("redox", {}).items():
                    if k in self.main_window.redox_edits:
                        self.main_window.redox_edits[k]['mg/L'].setText(v)
                
                # Apply temperature and pH
                if "temp" in data:
                    self.main_window.temp_input.setText(data["temp"])
                if "ph" in data:
                    self.main_window.ph_input.setText(data["ph"])
                
                # Apply precipitation checkbox
                if "precip" in data:
                    self.main_window.precip_checkbox.setChecked(data["precip"])
                
                QMessageBox.information(
                    self.main_window,
                    "Success",
                    f"Input set loaded from:\n{file_path}"
                )
                
        except Exception as e:
            QMessageBox.critical(
                self.main_window,
                "Error",
                f"Failed to load input set:\n{str(e)}"
            )
    
    def plot_results(self):
        """Create plots of the calculation results."""
        try:
            if not hasattr(self.main_window, 'last_formatted'):
                QMessageBox.warning(
                    self.main_window,
                    "No Data",
                    "Please run a calculation first."
                )
                return
            
            # Import matplotlib here to avoid import issues
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
            from matplotlib.figure import Figure
            
            # Create a new window for plots
            plot_window = QWidget()
            plot_window.setWindowTitle("Geochemical Speciation Results")
            plot_window.setGeometry(100, 100, 800, 600)
            
            # Create figure with subplots
            fig = Figure(figsize=(10, 8))
            canvas = FigureCanvas(fig)
            
            # Get the results data
            results = self.main_window.last_formatted
            
            # Create subplots
            ax1 = fig.add_subplot(2, 2, 1)  # Speciation pie chart
            ax2 = fig.add_subplot(2, 2, 2)  # Concentration bar chart
            ax3 = fig.add_subplot(2, 2, 3)  # Charge balance
            ax4 = fig.add_subplot(2, 2, 4)  # Water quality parameters
            
            # Plot 1: Speciation pie chart (major species)
            if "individual_species" in results:
                species_data = results["individual_species"]
                # Get top 10 species by concentration
                sorted_species = sorted(species_data.items(), key=lambda x: x[1], reverse=True)[:10]
                labels = [sp[0] for sp in sorted_species]
                values = [sp[1] for sp in sorted_species]
                
                ax1.pie(values, labels=labels, autopct='%1.1f%%')
                ax1.set_title("Top 10 Species Distribution")
            
            # Plot 2: Concentration bar chart
            if "individual_species" in results:
                species_data = results["individual_species"]
                # Get top 15 species
                sorted_species = sorted(species_data.items(), key=lambda x: x[1], reverse=True)[:15]
                labels = [sp[0] for sp in sorted_species]
                values = [sp[1] for sp in sorted_species]
                
                ax2.bar(range(len(labels)), values)
                ax2.set_xticks(range(len(labels)))
                ax2.set_xticklabels(labels, rotation=45, ha='right')
                ax2.set_ylabel("Concentration (mmol/L)")
                ax2.set_title("Species Concentrations")
            
            # Plot 3: Charge balance
            if hasattr(self.main_window, 'charge_balance_data'):
                balance_data = self.main_window.charge_balance_data
                categories = ['Cations', 'Anions']
                values = [balance_data['total_cations'], balance_data['total_anions']]
                colors = ['#3498db', '#e74c3c']
                
                bars = ax3.bar(categories, values, color=colors)
                ax3.set_ylabel("Charge (meq/L)")
                ax3.set_title("Charge Balance")
                
                # Add value labels on bars
                for bar, value in zip(bars, values):
                    height = bar.get_height()
                    ax3.text(bar.get_x() + bar.get_width()/2., height,
                            f'{value:.2f}', ha='center', va='bottom')
            
            # Plot 4: Water quality parameters
            if hasattr(self.main_window, 'tds_value'):
                # Extract values from labels
                tds_text = self.main_window.tds_value.text()
                tds_val = float(tds_text.split()[0]) if tds_text else 0
                
                density_text = self.main_window.density_value.text()
                density_val = float(density_text.split()[0]) if density_text else 1.0
                
                viscosity_text = self.main_window.viscosity_value.text()
                viscosity_val = float(viscosity_text.split()[0]) if viscosity_text else 1.0
                
                params = ['TDS', 'Density', 'Viscosity']
                values = [tds_val, density_val, viscosity_val]
                units = ['mg/L', 'g/cm³', 'cP']
                
                bars = ax4.bar(params, values, color=['#2ecc71', '#f39c12', '#9b59b6'])
                ax4.set_title("Water Quality Parameters")
                
                # Add unit labels
                for bar, value, unit in zip(bars, values, units):
                    height = bar.get_height()
                    ax4.text(bar.get_x() + bar.get_width()/2., height,
                            f'{value:.2f}\n{unit}', ha='center', va='bottom')
            
            # Adjust layout
            fig.tight_layout()
            
            # Create layout for the plot window
            layout = QVBoxLayout()
            layout.addWidget(canvas)
            plot_window.setLayout(layout)
            
            # Show the plot window
            plot_window.show()
            
        except Exception as e:
            QMessageBox.critical(
                self.main_window,
                "Plot Error",
                f"Failed to create plots:\n{str(e)}"
            ) 