#!/usr/bin/env python3
"""
Enhanced Conductivity Tab
========================

Displays conductivity calculation results using the enhanced conductivity calculator
that matches PHREEQC/MINTEQ standards exactly:

- Total conductivity from different models (PHREEQC, Kohlrausch, Limiting, Extended)
- Species contributions to conductivity
- Temperature effects (0-100°C)
- Activity coefficient corrections
- pH-dependent conductivity for weak acids/bases
- Ionic strength effects
- Comparison with TDS estimates
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
import math
import csv
import os
from datetime import datetime
from typing import Optional


class ConductivityTab(QWidget):
    """Enhanced conductivity tab for displaying conductivity calculation results."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.conductivity_data = None
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the optimized conductivity tab UI with important info first."""
        layout = QVBoxLayout()
        
        # 1. KEY RESULTS SECTION (Most Important - Top Priority)
        self.create_key_results_section()
        layout.addWidget(self.key_results_group)
        
        # 2. Model comparison section
        self.create_model_comparison_section()
        layout.addWidget(self.model_comparison_group)
        
        # 3. Controls section
        self.create_controls_section()
        layout.addWidget(self.controls_group)
        
        # 4. Detailed table
        self.create_conductivity_table()
        layout.addWidget(self.conductivity_table)
        
        self.setLayout(layout)
    
    def create_key_results_section(self):
        """Create the key results section with most important information."""
        self.key_results_group = QGroupBox("🔍 Key Results")
        self.key_results_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #3498DB;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #EBF3FD;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #2C3E50;
            }
        """)
        
        key_layout = QVBoxLayout()
        
        # Main conductivity display (LARGE and PROMINENT)
        self.total_conductivity_label = QLabel("Total Conductivity: -- μS/cm")
        self.total_conductivity_label.setStyleSheet("""
            font-size: 20px; 
            font-weight: bold; 
            color: #2E86AB;
            padding: 5px;
            background-color: #FFFFFF;
            border: 2px solid #3498DB;
            border-radius: 5px;
        """)
        self.total_conductivity_label.setAlignment(Qt.AlignCenter)
        key_layout.addWidget(self.total_conductivity_label)
        
        # Key metrics in a horizontal layout
        metrics_layout = QHBoxLayout()
        
        # TDS estimation (Important metric)
        self.tds_label = QLabel("TDS: -- mg/L")
        self.tds_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #E74C3C;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #E74C3C;
            border-radius: 4px;
        """)
        self.tds_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.tds_label)
        
        # Ionic strength (Important metric)
        self.ionic_strength_label = QLabel("Ionic Strength: -- M")
        self.ionic_strength_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #27AE60;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #27AE60;
            border-radius: 4px;
        """)
        self.ionic_strength_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.ionic_strength_label)
        
        # Temperature and physical properties (Important for conductivity)
        self.temperature_info_label = QLabel("Temperature: 25.0 °C")
        self.temperature_info_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #F39C12;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #F39C12;
            border-radius: 4px;
        """)
        self.temperature_info_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.temperature_info_label)
        
        key_layout.addLayout(metrics_layout)
        
        # Physical properties row
        phys_layout = QHBoxLayout()
        
        # Viscosity
        self.viscosity_label = QLabel("Viscosity (η): -- cP")
        self.viscosity_label.setStyleSheet("font-size: 14px; color: #8E44AD;")
        phys_layout.addWidget(self.viscosity_label)
        
        # Density
        self.density_label = QLabel("Density (ρ): -- g/mL")
        self.density_label.setStyleSheet("font-size: 14px; color: #8E44AD;")
        phys_layout.addWidget(self.density_label)
        
        # Dielectric constant
        self.dielectric_label = QLabel("Dielectric constant (ε): --")
        self.dielectric_label.setStyleSheet("font-size: 14px; color: #8E44AD;")
        phys_layout.addWidget(self.dielectric_label)
        
        phys_layout.addStretch()
        key_layout.addLayout(phys_layout)
        
        self.key_results_group.setLayout(key_layout)
    
    def create_model_comparison_section(self):
        """Create the model comparison section."""
        self.model_comparison_group = QGroupBox("📊 Model Comparison")
        self.model_comparison_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #95A5A6;
                border-radius: 5px;
                margin-top: 8px;
                padding-top: 8px;
            }
        """)
        
        comparison_layout = QVBoxLayout()
        
        self.model_comparison_text = QTextEdit()
        self.model_comparison_text.setMaximumHeight(100)
        self.model_comparison_text.setReadOnly(True)
        self.model_comparison_text.setStyleSheet("""
            QTextEdit {
                background-color: #F8F9FA;
                border: 1px solid #BDC3C7;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
        """)
        comparison_layout.addWidget(self.model_comparison_text)
        
        self.model_comparison_group.setLayout(comparison_layout)
        
    def create_controls_section(self):
        """Create the controls section."""
        self.controls_group = QGroupBox("Controls")
        self.controls_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #95A5A6;
                border-radius: 5px;
                margin-top: 8px;
                padding-top: 8px;
            }
        """)
        
        controls_layout = QHBoxLayout()
        
        # Model selection
        self.model_combo = QComboBox()
        self.model_combo.addItems(['All Models', 'PHREEQC/MINTEQ', 'Kohlrausch', 'Limiting Law', 'Extended'])
        self.model_combo.currentTextChanged.connect(self.apply_model_filter)
        controls_layout.addWidget(QLabel("Model:"))
        controls_layout.addWidget(self.model_combo)
        
        # Temperature control
        self.temperature_spin = QDoubleSpinBox()
        self.temperature_spin.setRange(0, 100)
        self.temperature_spin.setValue(25.0)
        self.temperature_spin.setSuffix(" °C")
        self.temperature_spin.valueChanged.connect(self.on_temperature_changed)
        controls_layout.addWidget(QLabel("Temperature:"))
        controls_layout.addWidget(self.temperature_spin)
        
        # Activity coefficient toggle
        self.activity_checkbox = QCheckBox("Include Activity Corrections")
        self.activity_checkbox.setChecked(True)
        self.activity_checkbox.stateChanged.connect(self.on_activity_changed)
        controls_layout.addWidget(self.activity_checkbox)
        
        # Sort controls
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['Contribution', 'Species', 'Charge', 'Concentration'])
        self.sort_combo.currentTextChanged.connect(self.apply_sort)
        controls_layout.addWidget(QLabel("Sort by:"))
        controls_layout.addWidget(self.sort_combo)
        
        # Export button
        self.export_btn = QPushButton("Export Data")
        self.export_btn.clicked.connect(self.export_data)
        controls_layout.addWidget(self.export_btn)
        
        controls_layout.addStretch()
        self.controls_group.setLayout(controls_layout)
        
    def create_conductivity_table(self):
        """Create the conductivity table."""
        self.conductivity_table = QTableWidget()
        self.conductivity_table.setColumnCount(8)
        self.conductivity_table.setHorizontalHeaderLabels([
            'Species', 'Concentration (mol/L)', 'Charge', 'Limiting Conductivity (S·cm²/mol)',
            'Contribution (μS/cm)', 'Percentage (%)', 'Activity Coeff.', 'Model'
        ])
        
        # Set table properties
        self.conductivity_table.setAlternatingRowColors(True)
        self.conductivity_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.conductivity_table.setSortingEnabled(True)
        
        # Set column widths
        header = self.conductivity_table.horizontalHeader()
        header.setStretchLastSection(True)
        
        self.conductivity_table.setMinimumHeight(300)
        
    def update_results(self, results):
        """Update the conductivity tab with new results."""
        if not results:
            self.clear_results()
            return
            
        # Calculate conductivity data
        conductivity_data = self.calculate_conductivity_data(results)
        
        # Store the conductivity data for export functionality
        self.conductivity_data = conductivity_data
        
        # Update summary
        self.update_summary(conductivity_data)
        
        # Populate table
        self.populate_conductivity_table(conductivity_data)
        
    def on_temperature_changed(self, temperature):
        """Handle temperature change."""
        if self.conductivity_data:
            # Recalculate conductivity with new temperature
            self.recalculate_conductivity(temperature)
    
    def on_activity_changed(self, state):
        """Handle activity coefficient checkbox change."""
        if self.conductivity_data:
            # Recalculate conductivity with/without activity corrections
            self.recalculate_conductivity(self.temperature_spin.value())
    
    def recalculate_conductivity(self, temperature):
        """Recalculate conductivity with new parameters."""
        if not self.conductivity_data:
            return
            
        try:
            from conductivity_calculator import EnhancedConductivityCalculator
            calculator = EnhancedConductivityCalculator()
            
            # Get speciation from stored data
            speciation = self.speciation_data if hasattr(self, 'speciation_data') else {}
            pH = self.pH_data if hasattr(self, 'pH_data') else 7.0
            activity_coefficients = self.activity_coefficients if hasattr(self, 'activity_coefficients') else {}
            
            # Calculate with new temperature and activity settings
            include_activity = self.activity_checkbox.isChecked()
            
            result = calculator.calculate_conductivity(
                speciation, 
                temperature=temperature,
                model='phreeqc',
                include_activity_correction=include_activity,
                activity_coefficients=activity_coefficients if include_activity else None,
                pH=pH
            )
            
            # Update display
            self.update_conductivity_display(result, temperature)
            
        except Exception as e:
            print(f"Error recalculating conductivity: {e}")
    
    def update_conductivity_display(self, result, temperature):
        """Update the conductivity display with new results."""
        # Update main conductivity label
        conductivity = result.get('total_conductivity', 0.0)
        self.total_conductivity_label.setText(f"Total Conductivity: {conductivity:.1f} μS/cm")
        
        # Update temperature info using input temperature
        self.temperature_info_label.setText(f"Temperature: {temperature:.1f} °C")
        
        # Update ionic strength
        ionic_strength = result.get('ionic_strength', 0.0)
        self.ionic_strength_label.setText(f"Ionic Strength: {ionic_strength:.3f} M")
        
        # Update TDS estimation using database manager (after complexation)
        speciation = self.speciation_data if hasattr(self, 'speciation_data') else {}
        from database_manager import db_manager
        tds = db_manager.calculate_tds_from_species(speciation)
        self.tds_label.setText(f"Estimated TDS: {tds:.1f} mg/L")
        
        # Update detailed results
        self.update_detailed_results(result)
    
    def update_detailed_results(self, result):
        """Update the detailed results section."""
        # Species contributions
        species_contributions = result.get('species_contributions', {})
        contributions_text = ""
        for species, contribution in species_contributions.items():
            if contribution > 0:
                contributions_text += f"{species}: {contribution:.1f} μS/cm\n"
        
        self.contributions_text.setPlainText(contributions_text)
        
        # Activity coefficients (if available)
        activity_text = ""
        if hasattr(result, 'activity_coefficients'):
            for species, coeff in result.get('activity_coefficients', {}).items():
                activity_text += f"{species}: {coeff:.3f}\n"
        else:
            activity_text = "Activity coefficients not available"
        
        self.activity_text.setPlainText(activity_text)
    
    def calculate_conductivity_data(self, results):
        """Calculate conductivity data from engine results."""
        try:
            if 'conductivity_result' in results:
                # Use the conductivity result from the engine (after complexation)
                conductivity_result = results['conductivity_result']
                
                # Get speciation and activity coefficients for recalculation
                speciation = results.get('free_ions', {})  # Use free_ions from GUI results
                activity_coefficients = results.get('activity_coefficients', {})
                temperature = results.get('temperature', 25.0)
                pH = results.get('pH', 7.0)
                
                # Store data for recalculation
                self.speciation_data = speciation
                self.activity_coefficients = activity_coefficients
                self.temperature_data = temperature
                self.pH_data = pH
                
                # Calculate all models for comparison
                from conductivity_calculator import EnhancedConductivityCalculator
                calculator = EnhancedConductivityCalculator()
                
                # Get conductivity summary with all models
                conductivity_summary = calculator.get_conductivity_summary(
                    speciation, 
                    temperature=temperature,
                    activity_coefficients=activity_coefficients,
                    pH=pH
                )
                
                return conductivity_summary
            else:
                # Fallback: calculate conductivity using the enhanced calculator
                speciation = results.get('free_ions', {})  # Use free_ions from GUI results
                activity_coefficients = results.get('activity_coefficients', {})
                temperature = results.get('temperature', 25.0)
                pH = results.get('pH', 7.0)
                
                from conductivity_calculator import EnhancedConductivityCalculator
                calculator = EnhancedConductivityCalculator()
                
                conductivity_summary = calculator.get_conductivity_summary(
                    speciation, 
                    temperature=temperature,
                    activity_coefficients=activity_coefficients,
                    pH=pH
                )
                
                return conductivity_summary
                
        except Exception as e:
            print(f"Error calculating conductivity: {e}")
            return {}
    
    def update_summary(self, conductivity_data):
        """Update the conductivity summary display with optimized layout."""
        if not conductivity_data:
            self.clear_results()
            return
            
        # Get summary data
        summary = conductivity_data.get('summary', {})
        recommended_model = summary.get('recommended_model', 'phreeqc')
        
        # Update main conductivity display
        if recommended_model in conductivity_data:
            conductivity = conductivity_data[recommended_model].get('total_conductivity', 0.0)
            self.total_conductivity_label.setText(f"Total Conductivity: {conductivity:.1f} μS/cm")
            
            # Update TDS
            tds = summary.get('tds', 0.0)
            self.tds_label.setText(f"TDS: {tds:.1f} mg/L")
            
            # Update physical properties
            temperature = summary.get('temperature', 25.0)
            viscosity = summary.get('water_viscosity_cp', 0.890)
            density = summary.get('water_density_g_ml', 0.9970)
            dielectric = summary.get('dielectric_constant', 78.4)
            
            # Update physical properties labels
            self.temperature_info_label.setText(f"Temperature: {temperature:.1f}°C")
            self.viscosity_label.setText(f"Viscosity: {viscosity:.3f} cP")
            self.density_label.setText(f"Density: {density:.4f} g/mL")
            self.dielectric_label.setText(f"ε: {dielectric:.1f}")
            
            # Update ionic strength
            ionic_strength = conductivity_data[recommended_model].get('ionic_strength', 0.0)
            self.ionic_strength_label.setText(f"Ionic Strength: {ionic_strength:.3f} M")
        else:
            self.total_conductivity_label.setText("Total Conductivity: -- μS/cm")
            self.tds_label.setText("TDS: -- mg/L")
            self.temperature_info_label.setText("Temperature: --°C")
            self.viscosity_label.setText("Viscosity: -- cP")
            self.density_label.setText("Density: -- g/mL")
            self.dielectric_label.setText("ε: --")
            self.ionic_strength_label.setText("Ionic Strength: -- M")
        
        # Update model comparison
        comparison_text = "Conductivity Models Comparison:\n"
        models = ['phreeqc', 'kohlrausch', 'limiting', 'extended']
        
        for model in models:
            if model in conductivity_data:
                model_result = conductivity_data[model]
                model_conductivity = model_result.get('total_conductivity', 0.0)
                comparison_text += f"  {model.upper()}: {model_conductivity:.1f} μS/cm\n"
        
        self.model_comparison_text.setText(comparison_text)
        
        # Populate table
        self.populate_conductivity_table(conductivity_data)
    
    def populate_conductivity_table(self, conductivity_data):
        """Populate the conductivity table with enhanced data."""
        if not conductivity_data:
            self.conductivity_table.setRowCount(0)
            return
        
        # Get speciation and activity coefficients
        speciation = self.speciation_data if hasattr(self, 'speciation_data') else {}
        activity_coefficients = self.activity_coefficients if hasattr(self, 'activity_coefficients') else {}
        
        # Get the main result (PHREEQC model)
        main_result = conductivity_data.get('phreeqc', {})
        species_contributions = main_result.get('species_contributions', {})
        
        # Prepare table data
        table_data = []
        total_conductivity = main_result.get('total_conductivity', 0.0)
        
        for species, contribution in species_contributions.items():
            if contribution > 0:
                concentration = speciation.get(species, 0.0)
                charge = self._get_species_charge(species)
                limiting_conductivity = self._get_limiting_conductivity(species)
                percentage = (contribution / total_conductivity * 100) if total_conductivity > 0 else 0
                activity_coeff = activity_coefficients.get(species, 1.0)
                
                table_data.append({
                    'species': species,
                    'concentration': concentration,
                    'charge': charge,
                    'limiting_conductivity': limiting_conductivity,
                    'contribution': contribution,
                    'percentage': percentage,
                    'activity_coeff': activity_coeff,
                    'model': 'PHREEQC'
                })
        
        # Sort data
        table_data = self.apply_current_sort(table_data)
        
        # Populate table
        self.conductivity_table.setRowCount(len(table_data))
        
        for row, data in enumerate(table_data):
            # Species
            self.conductivity_table.setItem(row, 0, QTableWidgetItem(data['species']))
            
            # Concentration
            conc_item = QTableWidgetItem(f"{data['concentration']:.6f}")
            conc_item.setData(Qt.UserRole, data['concentration'])
            self.conductivity_table.setItem(row, 1, conc_item)
            
            # Charge
            charge_item = QTableWidgetItem(str(data['charge']) if data['charge'] is not None else "--")
            charge_item.setData(Qt.UserRole, data['charge'] or 0)
            self.conductivity_table.setItem(row, 2, charge_item)
            
            # Limiting conductivity
            limiting_item = QTableWidgetItem(f"{data['limiting_conductivity']:.1f}")
            limiting_item.setData(Qt.UserRole, data['limiting_conductivity'])
            self.conductivity_table.setItem(row, 3, limiting_item)
            
            # Contribution
            contrib_item = QTableWidgetItem(f"{data['contribution']:.1f}")
            contrib_item.setData(Qt.UserRole, data['contribution'])
            self.conductivity_table.setItem(row, 4, contrib_item)
            
            # Percentage
            pct_item = QTableWidgetItem(f"{data['percentage']:.1f}")
            pct_item.setData(Qt.UserRole, data['percentage'])
            self.conductivity_table.setItem(row, 5, pct_item)
            
            # Activity coefficient
            activity_item = QTableWidgetItem(f"{data['activity_coeff']:.3f}")
            activity_item.setData(Qt.UserRole, data['activity_coeff'])
            self.conductivity_table.setItem(row, 6, activity_item)
            
            # Model
            self.conductivity_table.setItem(row, 7, QTableWidgetItem(data['model']))
    
    def _get_species_charge(self, species_name: str) -> Optional[int]:
        """Get the charge of a species from its name."""
        # Count the number of + and - signs
        plus_count = species_name.count('+')
        minus_count = species_name.count('-')
        
        if plus_count > 0 and minus_count == 0:
            return plus_count
        elif minus_count > 0 and plus_count == 0:
            return -minus_count
        elif plus_count > 0 and minus_count > 0:
            # Handle cases like "NH4+" where there might be both
            if species_name.endswith('+'):
                return plus_count
            elif species_name.endswith('-'):
                return -minus_count
            else:
                return plus_count - minus_count
        else:
            return 0
    
    def _get_limiting_conductivity(self, species_name: str) -> float:
        """Get the limiting molar conductivity for a species from database."""
        from database_manager import db_manager
        return db_manager.get_limiting_conductivity(species_name)
    
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'Contribution':
            return sorted(data_list, key=lambda x: x['contribution'], reverse=True)
        elif sort_text == 'Species':
            return sorted(data_list, key=lambda x: x['species'])
        elif sort_text == 'Charge':
            return sorted(data_list, key=lambda x: x['charge'] or 0)
        elif sort_text == 'Concentration':
            return sorted(data_list, key=lambda x: x['concentration'], reverse=True)
        else:
            return data_list
    
    def apply_model_filter(self):
        """Apply the selected model filter."""
        # This will be called when model changes
        # The actual filtering is done in update_results
        pass
        
    def apply_sort(self):
        """Apply the selected sort."""
        # This will be called when sort changes
        # The actual sorting is done in update_results
        pass
        
    def export_data(self):
        """Export conductivity data to CSV with comprehensive information."""
        if not self.conductivity_data:
            QMessageBox.warning(self, "Export Error", "No conductivity data available to export.")
            return
        
        # Get file path from user
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Conductivity Data",
            f"conductivity_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header with timestamp
                writer.writerow(['Conductivity Data Export'])
                writer.writerow([f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'])
                writer.writerow([])
                
                # Export summary data
                self._export_summary_section(writer)
                
                # Export model comparisons
                self._export_model_comparisons(writer)
                
                # Export detailed species contributions
                self._export_species_contributions(writer)
                
                # Export physical properties
                self._export_physical_properties(writer)
            
            QMessageBox.information(
                self, 
                "Export Successful", 
                f"Conductivity data exported successfully to:\n{file_path}"
            )
            
        except Exception as e:
            QMessageBox.critical(
                self, 
                "Export Error", 
                f"Failed to export data:\n{str(e)}"
            )
    
    def _export_summary_section(self, writer):
        """Export summary section to CSV."""
        writer.writerow(['SUMMARY'])
        writer.writerow(['Parameter', 'Value', 'Unit'])
        
        summary = self.conductivity_data.get('summary', {})
        recommended_model = summary.get('recommended_model', 'phreeqc')
        
        if recommended_model in self.conductivity_data:
            model_data = self.conductivity_data[recommended_model]
            
            writer.writerow(['Total Conductivity', f"{model_data.get('total_conductivity', 0.0):.1f}", 'μS/cm'])
            writer.writerow(['TDS', f"{summary.get('tds', 0.0):.1f}", 'mg/L'])
            writer.writerow(['Ionic Strength', f"{model_data.get('ionic_strength', 0.0):.3f}", 'M'])
            writer.writerow(['Temperature', f"{summary.get('temperature', 25.0):.1f}", '°C'])
            writer.writerow(['Recommended Model', recommended_model.upper(), ''])
        
        writer.writerow([])
    
    def _export_model_comparisons(self, writer):
        """Export model comparison data to CSV."""
        writer.writerow(['MODEL COMPARISONS'])
        writer.writerow(['Model', 'Total Conductivity (μS/cm)', 'Notes'])
        
        models = ['phreeqc', 'kohlrausch', 'limiting', 'extended']
        model_names = ['PHREEQC/MINTEQ', 'Kohlrausch', 'Limiting Law', 'Extended']
        
        for model, model_name in zip(models, model_names):
            if model in self.conductivity_data:
                conductivity = self.conductivity_data[model].get('total_conductivity', 0.0)
                notes = "Recommended" if model == self.conductivity_data.get('summary', {}).get('recommended_model') else ""
                writer.writerow([model_name, f"{conductivity:.1f}", notes])
        
        writer.writerow([])
    
    def _export_species_contributions(self, writer):
        """Export detailed species contributions to CSV."""
        writer.writerow(['SPECIES CONTRIBUTIONS'])
        writer.writerow([
            'Species', 'Concentration (mol/L)', 'Charge', 
            'Limiting Conductivity (S·cm²/mol)', 'Contribution (μS/cm)', 
            'Percentage (%)', 'Activity Coefficient', 'Model'
        ])
        
        # Get speciation and activity coefficients
        speciation = self.speciation_data if hasattr(self, 'speciation_data') else {}
        activity_coefficients = self.activity_coefficients if hasattr(self, 'activity_coefficients') else {}
        
        # Get the main result (PHREEQC model)
        main_result = self.conductivity_data.get('phreeqc', {})
        species_contributions = main_result.get('species_contributions', {})
        total_conductivity = main_result.get('total_conductivity', 0.0)
        
        for species, contribution in species_contributions.items():
            if contribution > 0:
                concentration = speciation.get(species, 0.0)
                charge = self._get_species_charge(species)
                limiting_conductivity = self._get_limiting_conductivity(species)
                percentage = (contribution / total_conductivity * 100) if total_conductivity > 0 else 0
                activity_coeff = activity_coefficients.get(species, 1.0)
                
                writer.writerow([
                    species,
                    f"{concentration:.6f}",
                    str(charge) if charge is not None else "--",
                    f"{limiting_conductivity:.1f}",
                    f"{contribution:.1f}",
                    f"{percentage:.1f}",
                    f"{activity_coeff:.3f}",
                    'PHREEQC'
                ])
        
        writer.writerow([])
    
    def _export_physical_properties(self, writer):
        """Export physical properties to CSV."""
        writer.writerow(['PHYSICAL PROPERTIES'])
        writer.writerow(['Property', 'Value', 'Unit'])
        
        summary = self.conductivity_data.get('summary', {})
        
        writer.writerow(['Temperature', f"{summary.get('temperature', 25.0):.1f}", '°C'])
        writer.writerow(['Water Viscosity', f"{summary.get('water_viscosity_cp', 0.890):.3f}", 'cP'])
        writer.writerow(['Water Density', f"{summary.get('water_density_g_ml', 0.9970):.4f}", 'g/mL'])
        writer.writerow(['Dielectric Constant', f"{summary.get('dielectric_constant', 78.4):.1f}", ''])
        writer.writerow(['TDS', f"{summary.get('tds', 0.0):.1f}", 'mg/L'])
        
        writer.writerow([])
        
    def clear_results(self):
        """Clear the conductivity table and summary."""
        self.conductivity_table.setRowCount(0)
        self.total_conductivity_label.setText("Total Conductivity: -- μS/cm")
        self.model_comparison_text.clear()
        self.tds_label.setText("Estimated TDS: -- mg/L") 
        self.ionic_strength_label.setText("Ionic Strength: -- M")
        self.temperature_info_label.setText("Temperature: 25.0 °C")
        self.contributions_text.clear()
        self.activity_text.clear() 