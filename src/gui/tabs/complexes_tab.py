#!/usr/bin/env python3
"""
Complexes Tab
============

Displays complexation results including:
- Complex concentrations
- Activity coefficients
- Formation percentages
- Grouped by cation
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
import math


class ComplexesTab(QWidget):
    """Complexes tab for displaying complexation results."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the optimized complexes tab UI with important info first."""
        layout = QVBoxLayout()
        
        # 1. KEY RESULTS SECTION (Most Important - Top Priority)
        self.create_key_results_section()
        layout.addWidget(self.key_results_group)
        
        # 2. Controls section
        self.create_controls_section()
        layout.addWidget(self.controls_group)
        
        # 3. Summary section
        self.create_summary_section()
        layout.addWidget(self.summary_group)
        
        # 4. Detailed table
        self.create_complexes_table()
        layout.addWidget(self.complexes_table)
        
        self.setLayout(layout)
    
    def create_key_results_section(self):
        """Create the key results section with most important complexation information."""
        self.key_results_group = QGroupBox("🔬 Key Complexation Results")
        self.key_results_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #9B59B6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #F8F4FD;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #2C3E50;
            }
        """)
        
        key_layout = QVBoxLayout()
        
        # Main complexation metrics
        metrics_layout = QHBoxLayout()
        
        # Total complexes count
        self.total_complexes_label = QLabel("Total Complexes: --")
        self.total_complexes_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #9B59B6;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #9B59B6;
            border-radius: 4px;
        """)
        self.total_complexes_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.total_complexes_label)
        
        # Total complexed concentration
        self.total_complexed_label = QLabel("Total Complexed: -- mol/L")
        self.total_complexed_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #E67E22;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #E67E22;
            border-radius: 4px;
        """)
        self.total_complexed_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.total_complexed_label)
        
        # Most significant complex
        self.most_significant_label = QLabel("Most Significant: --")
        self.most_significant_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #27AE60;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #27AE60;
            border-radius: 4px;
        """)
        self.most_significant_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.most_significant_label)
        
        key_layout.addLayout(metrics_layout)
        
        # Complexation breakdown
        breakdown_layout = QHBoxLayout()
        
        # Charged complexes
        self.charged_complexes_label = QLabel("Charged: --")
        self.charged_complexes_label.setStyleSheet("font-size: 14px; color: #3498DB;")
        breakdown_layout.addWidget(self.charged_complexes_label)
        
        # Neutral complexes
        self.neutral_complexes_label = QLabel("Neutral: --")
        self.neutral_complexes_label.setStyleSheet("font-size: 14px; color: #95A5A6;")
        breakdown_layout.addWidget(self.neutral_complexes_label)
        
        # Hydroxide complexes
        self.hydroxide_complexes_label = QLabel("Hydroxides: --")
        self.hydroxide_complexes_label.setStyleSheet("font-size: 14px; color: #E74C3C;")
        breakdown_layout.addWidget(self.hydroxide_complexes_label)
        
        breakdown_layout.addStretch()
        key_layout.addLayout(breakdown_layout)
        
        self.key_results_group.setLayout(key_layout)
    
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
        
        # Filter controls
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(['All Complexes', 'By Cation', 'Free Ions Only', 'Complexes Only', 'Hydroxides Only', 'Charged Only', 'Neutral Only'])
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        controls_layout.addWidget(QLabel("Filter:"))
        controls_layout.addWidget(self.filter_combo)
        
        # Sort controls
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['By Cation', 'Concentration', 'Name', 'Activity', 'Percentage', 'Type'])
        self.sort_combo.currentTextChanged.connect(self.apply_sort)
        controls_layout.addWidget(QLabel("Sort by:"))
        controls_layout.addWidget(self.sort_combo)
        
        # Export button
        self.export_btn = QPushButton("Export Data")
        self.export_btn.clicked.connect(self.export_data)
        controls_layout.addWidget(self.export_btn)
        
        controls_layout.addStretch()
        self.controls_group.setLayout(controls_layout)
    
    def create_summary_section(self):
        """Create the complexation summary section."""
        self.summary_group = QGroupBox("📊 Complexation Summary")
        self.summary_group.setFixedHeight(150)
        self.summary_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #95A5A6;
                border-radius: 5px;
                margin-top: 8px;
                padding-top: 8px;
            }
        """)
        
        summary_layout = QVBoxLayout()
        summary_layout.setAlignment(Qt.AlignTop)
        # Summary text - Increased height for better speciation display
        self.summary_text = QTextEdit()
        self.summary_text.setMaximumHeight(140)  # Increased for better speciation display
        self.summary_text.setMinimumHeight(130)  # Increased minimum height
        self.summary_text.setReadOnly(True)
        self.summary_text.setStyleSheet("""
            QTextEdit {
                background-color: #F8F9FA;
                border: 1px solid #BDC3C7;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
                font-size: 10px;  /* Reduced font size further */
                line-height: 1.1;  /* Even tighter line spacing */
                padding: 2px;      /* Reduced padding */
            }
        """)
        summary_layout.addWidget(self.summary_text)
        
        self.summary_group.setLayout(summary_layout)
        
    def create_complexes_table(self):
        """Create the complexes table."""
        self.complexes_table = QTableWidget()
        self.complexes_table.setColumnCount(8)
        self.complexes_table.setHorizontalHeaderLabels([
            'Complex', 'Concentration (mol/L)', 'Molality (mol/kg)', 
            'Activity Coefficient', 'Activity', 'Percentage (%)', 
            'Type', 'Cation'
        ])
        
        # Set table properties
        self.complexes_table.setAlternatingRowColors(True)
        self.complexes_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.complexes_table.setSortingEnabled(True)
        
        # Set column widths
        self.complexes_table.setColumnWidth(0, 150)  # Complex name
        self.complexes_table.setColumnWidth(1, 120)  # Concentration
        self.complexes_table.setColumnWidth(2, 120)  # Molality
        self.complexes_table.setColumnWidth(3, 120)  # Activity coefficient
        self.complexes_table.setColumnWidth(4, 100)  # Activity
        self.complexes_table.setColumnWidth(5, 100)  # Percentage
        self.complexes_table.setColumnWidth(6, 80)   # Type
        self.complexes_table.setColumnWidth(7, 80)   # Cation
        
        # Set styling
        self.complexes_table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #f5f5f5;
                gridline-color: #dddddd;
                border: 1px solid #cccccc;
            }
            QTableWidget::item {
                padding: 5px;
                color: #333333;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
                color: white;
            }
            QHeaderView::section {
                background-color: #5a5a5a;
                color: #ffffff;
                padding: 5px;
                border: 1px solid #555555;
                font-weight: bold;
            }
            QHeaderView::section:hover {
                background-color: #6a6a6a;
            }
        """)
        
    def update_results(self, results):
        """Update the complexes tab with new results."""
        if not results:
            self.clear_results()
            return
        
        # Calculate complexation data
        complexation_data = self.calculate_complexation_data(results)
        
        # Update KEY RESULTS SECTION (Most Important)
        self.update_key_results(complexation_data)
        
        # Update summary section
        self.update_summary_section(complexation_data)
        
        # Populate table
        self.populate_complexes_table(complexation_data)
    
    def update_key_results(self, complexation_data):
        """Update the key results section with complexation statistics."""
        if not complexation_data:
            self.total_complexes_label.setText("Total Complexes: --")
            self.total_complexed_label.setText("Total Complexed: -- mol/L")
            self.most_significant_label.setText("Most Significant: --")
            self.charged_complexes_label.setText("Charged: --")
            self.neutral_complexes_label.setText("Neutral: --")
            self.hydroxide_complexes_label.setText("Hydroxides: --")
            return
        
        # Separate free ions from complexes
        free_ions = {}
        complexes = {}
        
        for complex_name, data in complexation_data.items():
            if data.get('is_free_ion', False):
                free_ions[complex_name] = data
            else:
                complexes[complex_name] = data
        
        # Calculate statistics for complexes only
        total_complexes = len(complexes)
        total_complexed_conc = sum(data.get('concentration', 0) for data in complexes.values())
        
        # Find most significant complex (not free ion)
        most_significant = None
        max_concentration = 0
        for complex_name, data in complexes.items():
            concentration = data.get('concentration', 0)
            if concentration > max_concentration:
                max_concentration = concentration
                most_significant = complex_name
        
        # Count by type (only complexes, not free ions)
        charged_count = 0
        neutral_count = 0
        hydroxide_count = 0
        
        for complex_name, data in complexes.items():
            complex_type = data.get('type', 'Unknown')
            # Check for hydroxide complexes
            if 'OH' in complex_name:
                hydroxide_count += 1
            # Check for charged vs neutral based on the complex name
            elif complex_type in ['Carbonate', 'Sulfate', 'Chloride', 'Nitrate', 'Phosphate']:
                charged_count += 1
            else:
                neutral_count += 1
        
        # Update labels
        self.total_complexes_label.setText(f"Total Complexes: {total_complexes}")
        self.total_complexed_label.setText(f"Total Complexed: {total_complexed_conc:.6f} mol/L")
        
        if most_significant:
            most_sig_conc = complexes[most_significant].get('concentration', 0)
            self.most_significant_label.setText(f"Most Significant: {most_significant} ({most_sig_conc:.6f})")
        else:
            self.most_significant_label.setText("Most Significant: --")
        
        self.charged_complexes_label.setText(f"Charged: {charged_count}")
        self.neutral_complexes_label.setText(f"Neutral: {neutral_count}")
        self.hydroxide_complexes_label.setText(f"Hydroxides: {hydroxide_count}")
    
    def update_summary_section(self, complexation_data):
        """Update the summary section with proper speciation details."""
        if not complexation_data:
            self.summary_text.clear()
            return
        
        summary_text = "Complexation Summary:\n"
        summary_text += "=" * 30 + "\n"
        
        # Group by metal speciation (Fe++, Fe+++, Ca++, etc.)
        metal_speciation = {}
        metal_totals = {}
        
        for complex_name, data in complexation_data.items():
            concentration = data.get('concentration', 0)
            if concentration <= 1e-8:  # Skip insignificant species
                continue
                
            # Determine metal speciation
            metal_type = self.determine_metal_speciation(complex_name)
            
            if metal_type not in metal_speciation:
                metal_speciation[metal_type] = {
                    'free_ion': None,
                    'complexes': [],
                    'total': 0
                }
                metal_totals[metal_type] = 0
            
            # Categorize as free ion or complex
            if data.get('is_free_ion', False):
                metal_speciation[metal_type]['free_ion'] = (complex_name, data)
            else:
                metal_speciation[metal_type]['complexes'].append((complex_name, data))
            
            metal_totals[metal_type] += concentration
            metal_speciation[metal_type]['total'] = metal_totals[metal_type]
        
        # Show summary for each metal speciation
        for metal_type, speciation_data in metal_speciation.items():
            total_concentration = speciation_data['total']
            if total_concentration > 1e-6:
                summary_text += f"\n{metal_type} Speciation:\n"
                summary_text += f"Total {metal_type}: {total_concentration:.6f} mol/L\n"
                
                # Show free ion first
                free_ion = speciation_data['free_ion']
                if free_ion:
                    species_name, species_data = free_ion
                    concentration = species_data.get('concentration', 0)
                    percentage = (concentration / total_concentration * 100) if total_concentration > 0 else 0
                    summary_text += f"  {species_name} (Free): {concentration:.6f} mol/L ({percentage:.1f}%)\n"
                
                # Show complexes sorted by concentration
                complexes = speciation_data['complexes']
                if complexes:
                    # Sort complexes by concentration
                    sorted_complexes = sorted(complexes, 
                                           key=lambda x: x[1].get('concentration', 0), 
                                           reverse=True)
                    
                    for species_name, species_data in sorted_complexes:
                        concentration = species_data.get('concentration', 0)
                        percentage = (concentration / total_concentration * 100) if total_concentration > 0 else 0
                        complex_type = species_data.get('type', 'Complex')
                        summary_text += f"  {species_name} ({complex_type}): {concentration:.6f} mol/L ({percentage:.1f}%)\n"
        
        self.summary_text.setPlainText(summary_text)
    
    def determine_metal_speciation(self, complex_name):
        """Determine the metal speciation type (Fe++, Fe+++, Ca++, etc.)."""
        # Define metal speciation patterns
        metal_patterns = [
            ('Fe+++', 'Fe+++'), ('Fe++', 'Fe++'), ('Fe+', 'Fe+'),
            ('Al+++', 'Al+++'), ('Al++', 'Al++'), ('Al+', 'Al+'),
            ('Ca++', 'Ca++'), ('Ca+', 'Ca+'),
            ('Mg++', 'Mg++'), ('Mg+', 'Mg+'),
            ('Na+', 'Na+'),
            ('K+', 'K+'),
            ('H+', 'H+'),
            ('NH4+', 'NH4+'),
            ('Cu++', 'Cu++'), ('Cu+', 'Cu+'),
            ('Zn++', 'Zn++'), ('Zn+', 'Zn+'),
            ('Mn++', 'Mn++'), ('Mn+', 'Mn+'),
            ('Ni++', 'Ni++'), ('Ni+', 'Ni+'),
            ('Co++', 'Co++'), ('Co+', 'Co+'),
            ('Cr+++', 'Cr+++'), ('Cr++', 'Cr++'), ('Cr+', 'Cr+'),
            ('Pb++', 'Pb++'), ('Pb+', 'Pb+'),
            ('Cd++', 'Cd++'), ('Cd+', 'Cd+'),
            ('Hg++', 'Hg++'), ('Hg+', 'Hg+'),
            ('Ag+', 'Ag+'),
            ('Ba++', 'Ba++'), ('Ba+', 'Ba+'),
            ('Sr++', 'Sr++'), ('Sr+', 'Sr+'),
            ('Li+', 'Li+'),
            ('Rb+', 'Rb+'),
            ('Cs+', 'Cs+')
        ]
        
        # Check for exact matches first
        for pattern, metal_type in metal_patterns:
            if pattern in complex_name:
                return metal_type
        
        # Check for partial matches
        if 'Fe' in complex_name:
            # Determine Fe oxidation state from complex name
            if 'Fe+++' in complex_name or 'Fe3' in complex_name:
                return 'Fe+++'
            elif 'Fe++' in complex_name or 'Fe2' in complex_name:
                return 'Fe++'
            else:
                return 'Fe++'  # Default to Fe++
        elif 'Al' in complex_name:
            if 'Al+++' in complex_name or 'Al3' in complex_name:
                return 'Al+++'
            else:
                return 'Al+++'
        elif 'Ca' in complex_name:
            return 'Ca++'
        elif 'Mg' in complex_name:
            return 'Mg++'
        elif 'Na' in complex_name:
            return 'Na+'
        elif 'K' in complex_name:
            return 'K+'
        elif 'H' in complex_name:
            return 'H+'
        elif 'Cu' in complex_name:
            if 'Cu++' in complex_name or 'Cu2' in complex_name:
                return 'Cu++'
            else:
                return 'Cu+'
        elif 'Zn' in complex_name:
            return 'Zn++'
        elif 'Mn' in complex_name:
            return 'Mn++'
        elif 'Ni' in complex_name:
            return 'Ni++'
        elif 'Co' in complex_name:
            return 'Co++'
        elif 'Cr' in complex_name:
            if 'Cr+++' in complex_name or 'Cr3' in complex_name:
                return 'Cr+++'
            else:
                return 'Cr++'
        elif 'Pb' in complex_name:
            return 'Pb++'
        elif 'Cd' in complex_name:
            return 'Cd++'
        elif 'Hg' in complex_name:
            return 'Hg++'
        elif 'Ag' in complex_name:
            return 'Ag+'
        elif 'Ba' in complex_name:
            return 'Ba++'
        elif 'Sr' in complex_name:
            return 'Sr++'
        elif 'Li' in complex_name:
            return 'Li+'
        elif 'Rb' in complex_name:
            return 'Rb+'
        elif 'Cs' in complex_name:
            return 'Cs+'
        
        return 'Other'
        
    def calculate_complexation_data(self, results):
        """Calculate complexation data from results."""
        complexation_data = {}
        
        # Get basic data
        free_ions = results.get('free_ions', {})
        complex_concentrations = results.get('complex_concentrations', {})
        hydroxide_species_report = results.get('hydroxide_species_report', {})
        activity_coeffs = results.get('activity_coefficients', {})
        mass_balances = results.get('mass_balances', {})
        density = results.get('density', 1.0)
        
        # Debug: Check for Fe+++ specifically (only if needed)
        if 'Fe+++' in free_ions and free_ions['Fe+++'] > 0:
            print(f"🔧 DEBUG: Fe+++ concentration: {free_ions['Fe+++']}")
        if 'Fe++' in free_ions and free_ions['Fe++'] > 0:
            print(f"🔧 DEBUG: Fe++ concentration: {free_ions['Fe++']}")
        
        # Process free ions first
        for species, concentration in free_ions.items():
            if isinstance(concentration, (int, float)) and concentration >= 0:  # Changed from > 0 to >= 0 to show all species
                # Get activity coefficient from the actual data
                activity_coeff = activity_coeffs.get(species, 1.0)
                
                # Convert to molality
                molality = concentration / density
                
                # Calculate activity
                activity = molality * activity_coeff
                
                # Determine cation
                cation = self.determine_cation(species)
                
                # Determine type
                complex_type = self.determine_complex_type(species)
                
                # Calculate percentage
                percentage = self.calculate_percentage(species, concentration, mass_balances)
                
                complexation_data[species] = {
                    'concentration': concentration,
                    'molality': molality,
                    'activity_coefficient': activity_coeff,
                    'activity': activity,
                    'percentage': percentage,
                    'type': complex_type,
                    'cation': cation,
                    'is_free_ion': True
                }
        
        # Process complexes
        # Handle both dictionary and list formats for complex_concentrations
        if isinstance(complex_concentrations, dict):
            # Dictionary format (Working, Enhanced engines)
            for complex_name, concentration in complex_concentrations.items():
                # Handle different types of concentration values
                if isinstance(concentration, (int, float)):
                    actual_concentration = concentration
                elif isinstance(concentration, dict):
                    # If it's a dict, try to get the concentration value
                    actual_concentration = concentration.get('concentration', 0.0)
                    if not isinstance(actual_concentration, (int, float)):
                        actual_concentration = 0.0
                else:
                    actual_concentration = 0.0
                    
                if actual_concentration < 0:  # Changed from <= 0 to < 0 to show all complexes
                    continue
                    
                # Convert to molality
                molality = actual_concentration / density
                
                # Get activity coefficient from the actual data
                activity_coeff = activity_coeffs.get(complex_name, 1.0)
                
                # Calculate activity
                activity = molality * activity_coeff
                
                # Determine cation
                cation = self.determine_cation(complex_name)
                
                # Determine type
                complex_type = self.determine_complex_type(complex_name)
                
                # Calculate percentage
                percentage = self.calculate_percentage(complex_name, actual_concentration, mass_balances)
                
                complexation_data[complex_name] = {
                    'concentration': actual_concentration,
                    'molality': molality,
                    'activity_coefficient': activity_coeff,
                    'activity': activity,
                    'percentage': percentage,
                    'type': complex_type,
                    'cation': cation,
                    'is_free_ion': False
                }
        elif isinstance(complex_concentrations, list):
            # List format (Optimized engine)
            for complex_data in complex_concentrations:
                if isinstance(complex_data, dict):
                    complex_name = complex_data.get('name', '')
                    concentration = complex_data.get('concentration', 0.0)
                    
                    if concentration <= 0:
                        continue
                        
                    # Convert to molality
                    molality = concentration / density
                    
                    # Get activity coefficient from the actual data
                    activity_coeff = activity_coeffs.get(complex_name, 1.0)
                    
                    # Calculate activity
                    activity = molality * activity_coeff
                    
                    # Determine cation
                    cation = self.determine_cation(complex_name)
                    
                    # Determine type
                    complex_type = self.determine_complex_type(complex_name)
                    
                    # Calculate percentage
                    percentage = self.calculate_percentage(complex_name, concentration, mass_balances)
                    
                    complexation_data[complex_name] = {
                        'concentration': concentration,
                        'molality': molality,
                        'activity_coefficient': activity_coeff,
                        'activity': activity,
                        'percentage': percentage,
                        'type': complex_type,
                        'cation': cation,
                        'is_free_ion': False
                    }
        
        # Process hydroxide species from metal hydroxide speciation
        for metal_ion, hydroxide_species in hydroxide_species_report.items():
            if isinstance(hydroxide_species, dict):
                for species_name, concentration in hydroxide_species.items():
                    if species_name != metal_ion and concentration > 0:  # Skip the free metal ion itself
                        # Convert to molality
                        molality = concentration / density
                        
                        # Get activity coefficient
                        activity_coeff = activity_coeffs.get(species_name, 1.0)
                        
                        # Calculate activity
                        activity = molality * activity_coeff
                        
                        # Determine cation
                        cation = self.determine_cation(species_name)
                        
                        # Determine type (hydroxide complex)
                        complex_type = "Hydroxide"
                        
                        # Calculate percentage
                        percentage = self.calculate_percentage(species_name, concentration, mass_balances)
                        
                        complexation_data[species_name] = {
                            'concentration': concentration,
                            'molality': molality,
                            'activity_coefficient': activity_coeff,
                            'activity': activity,
                            'percentage': percentage,
                            'type': complex_type,
                            'cation': cation,
                            'is_free_ion': False,
                            'is_hydroxide': True
                        }
            
        return complexation_data
        
    def determine_cation(self, complex_name):
        """Determine the main cation in a complex."""
        # More comprehensive cation detection
        cations = [
            ('Fe+++', 'Fe+++'), ('Fe++', 'Fe++'), ('Fe+', 'Fe+'),
            ('Al+++', 'Al+++'), ('Al++', 'Al++'), ('Al+', 'Al+'),
            ('Ca++', 'Ca++'), ('Ca+', 'Ca+'),
            ('Mg++', 'Mg++'), ('Mg+', 'Mg+'),
            ('Na+', 'Na+'),
            ('K+', 'K+'),
            ('H+', 'H+'),
            ('NH4+', 'NH4+')
        ]
        
        for cation_pattern, cation_name in cations:
            if cation_pattern in complex_name:
                return cation_name
                
        # If no exact match, try partial matches
        if 'Fe' in complex_name:
            return 'Fe+++'
        elif 'Al' in complex_name:
            return 'Al+++'
        elif 'Ca' in complex_name:
            return 'Ca++'
        elif 'Mg' in complex_name:
            return 'Mg++'
        elif 'Na' in complex_name:
            return 'Na+'
        elif 'K' in complex_name:
            return 'K+'
        elif 'H' in complex_name:
            return 'H+'
            
        return 'Other'
        
    def determine_complex_type(self, complex_name):
        """Determine the type of complex."""
        if 'OH' in complex_name:
            return 'Hydroxide'
        elif 'CO3' in complex_name:
            return 'Carbonate'
        elif 'SO4' in complex_name:
            return 'Sulfate'
        elif 'Cl' in complex_name:
            return 'Chloride'
        elif 'NO3' in complex_name:
            return 'Nitrate'
        elif 'PO4' in complex_name:
            return 'Phosphate'
        else:
            return 'Other'
            
    def calculate_percentage(self, complex_name, concentration, mass_balances):
        """Calculate the percentage of total element in this complex."""
        # Find the cation
        cation = self.determine_cation(complex_name)
        
        # Debug: print what we're looking for
        print(f"DEBUG: Complex {complex_name}, cation: {cation}, concentration: {concentration}")
        print(f"DEBUG: Available mass_balances keys: {list(mass_balances.keys())}")
        
        if cation in mass_balances and isinstance(mass_balances[cation], dict):
            total = mass_balances[cation].get('total', 0)
            print(f"DEBUG: Found total for {cation}: {total}")
            if total > 0:
                percentage = (concentration / total) * 100
                print(f"DEBUG: Calculated percentage: {percentage}")
                return percentage
        elif cation != 'Other':
            # Try to find the cation in a different format
            for key in mass_balances:
                if cation in key or key in cation:
                    if isinstance(mass_balances[key], dict):
                        total = mass_balances[key].get('total', 0)
                        if total > 0:
                            return (concentration / total) * 100
                    elif isinstance(mass_balances[key], (int, float)) and mass_balances[key] > 0:
                        return (concentration / mass_balances[key]) * 100
                
        return 0.0
        
    def populate_complexes_table(self, complexation_data):
        """Populate the complexes table with data."""
        # Clear existing data
        self.complexes_table.setRowCount(0)
        
        if not complexation_data:
            return
            
        # Convert to list for sorting
        data_list = []
        for complex_name, data in complexation_data.items():
            data_list.append((complex_name, data))
            
        # Apply current filter and sort
        filtered_data = self.apply_current_filter(data_list)
        sorted_data = self.apply_current_sort(filtered_data)
        
        # Populate table
        self.complexes_table.setRowCount(len(sorted_data))
        
        for row, (complex_name, data) in enumerate(sorted_data):
            # Complex name - add indicators for different types
            display_name = complex_name
            if data.get('is_free_ion', False):
                display_name = f"{complex_name} (Free)"
            elif data.get('is_hydroxide', False):
                display_name = f"{complex_name} (OH)"
            
            name_item = QTableWidgetItem(display_name)
            if data.get('is_free_ion', False):
                name_item.setBackground(QColor(240, 248, 255))  # Light blue background for free ions
            elif data.get('is_hydroxide', False):
                name_item.setBackground(QColor(255, 248, 220))  # Light yellow background for hydroxides
            self.complexes_table.setItem(row, 0, name_item)
            
            # Concentration
            conc_item = QTableWidgetItem(f"{data['concentration']:.2e}")
            conc_item.setData(Qt.UserRole, data['concentration'])
            self.complexes_table.setItem(row, 1, conc_item)
            
            # Molality
            mol_item = QTableWidgetItem(f"{data['molality']:.2e}")
            mol_item.setData(Qt.UserRole, data['molality'])
            self.complexes_table.setItem(row, 2, mol_item)
            
            # Activity coefficient
            gamma_item = QTableWidgetItem(f"{data['activity_coefficient']:.4f}")
            gamma_item.setData(Qt.UserRole, data['activity_coefficient'])
            self.complexes_table.setItem(row, 3, gamma_item)
            
            # Activity
            activity_item = QTableWidgetItem(f"{data['activity']:.2e}")
            activity_item.setData(Qt.UserRole, data['activity'])
            self.complexes_table.setItem(row, 4, activity_item)
            
            # Percentage
            pct_item = QTableWidgetItem(f"{data['percentage']:.2f}")
            pct_item.setData(Qt.UserRole, data['percentage'])
            self.complexes_table.setItem(row, 5, pct_item)
            
            # Type
            self.complexes_table.setItem(row, 6, QTableWidgetItem(data['type']))
            
            # Cation
            self.complexes_table.setItem(row, 7, QTableWidgetItem(data['cation']))
            
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Complexes':
            return data_list
        elif filter_text == 'By Cation':
            # Group by cation and organize: Free ions first, then hydroxides, then other complexes
            grouped = {}
            for complex_name, data in data_list:
                cation = data['cation']
                if cation not in grouped:
                    grouped[cation] = {'free': [], 'hydroxide': [], 'other': []}
                
                if data.get('is_free_ion', False):
                    grouped[cation]['free'].append((complex_name, data))
                elif data.get('is_hydroxide', False):
                    grouped[cation]['hydroxide'].append((complex_name, data))
                else:
                    grouped[cation]['other'].append((complex_name, data))
            
            # Return organized by cation: free ions first, then hydroxides, then others
            result = []
            for cation in sorted(grouped.keys()):
                # Sort each group by concentration (highest first)
                grouped[cation]['free'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['hydroxide'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['other'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                
                # Add in order: free ions, hydroxides, other complexes
                result.extend(grouped[cation]['free'])
                result.extend(grouped[cation]['hydroxide'])
                result.extend(grouped[cation]['other'])
            
            return result
        elif filter_text == 'Free Ions Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_free_ion', False)]
        elif filter_text == 'Complexes Only':
            return [(name, data) for name, data in data_list 
                   if not data.get('is_free_ion', False)]
        elif filter_text == 'Hydroxides Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_hydroxide', False)]
        elif filter_text == 'Charged Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] != 1.0]
        elif filter_text == 'Neutral Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] == 1.0]
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'By Cation':
            # Sort by cation first, then by concentration within each cation
            return sorted(data_list, key=lambda x: (x[1]['cation'], -x[1]['concentration']))
        elif sort_text == 'Concentration':
            return sorted(data_list, key=lambda x: x[1]['concentration'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Activity':
            return sorted(data_list, key=lambda x: x[1]['activity'], reverse=True)
        elif sort_text == 'Percentage':
            return sorted(data_list, key=lambda x: x[1]['percentage'], reverse=True)
        elif sort_text == 'Type':
            return sorted(data_list, key=lambda x: x[1]['type'])
        else:
            return data_list
            
    def apply_filter(self):
        """Apply the selected filter."""
        # This will be called when filter changes
        # The actual filtering is done in update_results
        pass
        
    def apply_sort(self):
        """Apply the selected sort."""
        # This will be called when sort changes
        # The actual sorting is done in update_results
        pass
        
    def export_data(self):
        """Export complexes data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the complexes table."""
        self.complexes_table.setRowCount(0)
            
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Complexes':
            return data_list
        elif filter_text == 'By Cation':
            # Group by cation and organize: Free ions first, then hydroxides, then other complexes
            grouped = {}
            for complex_name, data in data_list:
                cation = data['cation']
                if cation not in grouped:
                    grouped[cation] = {'free': [], 'hydroxide': [], 'other': []}
                
                if data.get('is_free_ion', False):
                    grouped[cation]['free'].append((complex_name, data))
                elif data.get('is_hydroxide', False):
                    grouped[cation]['hydroxide'].append((complex_name, data))
                else:
                    grouped[cation]['other'].append((complex_name, data))
            
            # Return organized by cation: free ions first, then hydroxides, then others
            result = []
            for cation in sorted(grouped.keys()):
                # Sort each group by concentration (highest first)
                grouped[cation]['free'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['hydroxide'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['other'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                
                # Add in order: free ions, hydroxides, other complexes
                result.extend(grouped[cation]['free'])
                result.extend(grouped[cation]['hydroxide'])
                result.extend(grouped[cation]['other'])
            
            return result
        elif filter_text == 'Free Ions Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_free_ion', False)]
        elif filter_text == 'Complexes Only':
            return [(name, data) for name, data in data_list 
                   if not data.get('is_free_ion', False)]
        elif filter_text == 'Hydroxides Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_hydroxide', False)]
        elif filter_text == 'Charged Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] != 1.0]
        elif filter_text == 'Neutral Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] == 1.0]
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'By Cation':
            # Sort by cation first, then by concentration within each cation
            return sorted(data_list, key=lambda x: (x[1]['cation'], -x[1]['concentration']))
        elif sort_text == 'Concentration':
            return sorted(data_list, key=lambda x: x[1]['concentration'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Activity':
            return sorted(data_list, key=lambda x: x[1]['activity'], reverse=True)
        elif sort_text == 'Percentage':
            return sorted(data_list, key=lambda x: x[1]['percentage'], reverse=True)
        elif sort_text == 'Type':
            return sorted(data_list, key=lambda x: x[1]['type'])
        else:
            return data_list
            
    def apply_filter(self):
        """Apply the selected filter."""
        # This will be called when filter changes
        # The actual filtering is done in update_results
        pass
        
    def apply_sort(self):
        """Apply the selected sort."""
        # This will be called when sort changes
        # The actual sorting is done in update_results
        pass
        
    def export_data(self):
        """Export complexes data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the complexes table."""
        self.complexes_table.setRowCount(0)
    
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Complexes':
            return data_list
        elif filter_text == 'By Cation':
            # Group by cation and organize: Free ions first, then hydroxides, then other complexes
            grouped = {}
            for complex_name, data in data_list:
                cation = data['cation']
                if cation not in grouped:
                    grouped[cation] = {'free': [], 'hydroxide': [], 'other': []}
                
                if data.get('is_free_ion', False):
                    grouped[cation]['free'].append((complex_name, data))
                elif data.get('is_hydroxide', False):
                    grouped[cation]['hydroxide'].append((complex_name, data))
                else:
                    grouped[cation]['other'].append((complex_name, data))
            
            # Return organized by cation: free ions first, then hydroxides, then others
            result = []
            for cation in sorted(grouped.keys()):
                # Sort each group by concentration (highest first)
                grouped[cation]['free'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['hydroxide'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['other'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                
                # Add in order: free ions, hydroxides, other complexes
                result.extend(grouped[cation]['free'])
                result.extend(grouped[cation]['hydroxide'])
                result.extend(grouped[cation]['other'])
            
            return result
        elif filter_text == 'Free Ions Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_free_ion', False)]
        elif filter_text == 'Complexes Only':
            return [(name, data) for name, data in data_list 
                   if not data.get('is_free_ion', False)]
        elif filter_text == 'Hydroxides Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_hydroxide', False)]
        elif filter_text == 'Charged Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] != 1.0]
        elif filter_text == 'Neutral Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] == 1.0]
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'By Cation':
            # Sort by cation first, then by concentration within each cation
            return sorted(data_list, key=lambda x: (x[1]['cation'], -x[1]['concentration']))
        elif sort_text == 'Concentration':
            return sorted(data_list, key=lambda x: x[1]['concentration'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Activity':
            return sorted(data_list, key=lambda x: x[1]['activity'], reverse=True)
        elif sort_text == 'Percentage':
            return sorted(data_list, key=lambda x: x[1]['percentage'], reverse=True)
        elif sort_text == 'Type':
            return sorted(data_list, key=lambda x: x[1]['type'])
        else:
            return data_list
            
    def apply_filter(self):
        """Apply the selected filter."""
        # This will be called when filter changes
        # The actual filtering is done in update_results
        pass
        
    def apply_sort(self):
        """Apply the selected sort."""
        # This will be called when sort changes
        # The actual sorting is done in update_results
        pass
        
    def export_data(self):
        """Export complexes data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the complexes table."""
        self.complexes_table.setRowCount(0) 






#!/usr/bin/env python3
"""
Complexes Tab
============

Displays complexation results including:
- Complex concentrations
- Activity coefficients
- Formation percentages
- Grouped by cation
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
import math


class ComplexesTab(QWidget):
    """Complexes tab for displaying complexation results."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the optimized complexes tab UI with important info first."""
        layout = QVBoxLayout()
        
        # 1. KEY RESULTS SECTION (Most Important - Top Priority)
        self.create_key_results_section()
        layout.addWidget(self.key_results_group)
        
        # 2. Controls section
        self.create_controls_section()
        layout.addWidget(self.controls_group)
        
        # 3. Summary section
        self.create_summary_section()
        layout.addWidget(self.summary_group)
        
        # 4. Detailed table
        self.create_complexes_table()
        layout.addWidget(self.complexes_table)
        
        self.setLayout(layout)
    
    def create_key_results_section(self):
        """Create the key results section with most important complexation information."""
        self.key_results_group = QGroupBox("🔬 Key Complexation Results")
        self.key_results_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                border: 2px solid #9B59B6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #F8F4FD;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #2C3E50;
            }
        """)
        
        key_layout = QVBoxLayout()
        
        # Main complexation metrics
        metrics_layout = QHBoxLayout()
        
        # Total complexes count
        self.total_complexes_label = QLabel("Total Complexes: --")
        self.total_complexes_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #9B59B6;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #9B59B6;
            border-radius: 4px;
        """)
        self.total_complexes_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.total_complexes_label)
        
        # Total complexed concentration
        self.total_complexed_label = QLabel("Total Complexed: -- mol/L")
        self.total_complexed_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #E67E22;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #E67E22;
            border-radius: 4px;
        """)
        self.total_complexed_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.total_complexed_label)
        
        # Most significant complex
        self.most_significant_label = QLabel("Most Significant: --")
        self.most_significant_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #27AE60;
            padding: 8px;
            background-color: #FFFFFF;
            border: 1px solid #27AE60;
            border-radius: 4px;
        """)
        self.most_significant_label.setAlignment(Qt.AlignCenter)
        metrics_layout.addWidget(self.most_significant_label)
        
        key_layout.addLayout(metrics_layout)
        
        # Complexation breakdown
        breakdown_layout = QHBoxLayout()
        
        # Charged complexes
        self.charged_complexes_label = QLabel("Charged: --")
        self.charged_complexes_label.setStyleSheet("font-size: 14px; color: #3498DB;")
        breakdown_layout.addWidget(self.charged_complexes_label)
        
        # Neutral complexes
        self.neutral_complexes_label = QLabel("Neutral: --")
        self.neutral_complexes_label.setStyleSheet("font-size: 14px; color: #95A5A6;")
        breakdown_layout.addWidget(self.neutral_complexes_label)
        
        # Hydroxide complexes
        self.hydroxide_complexes_label = QLabel("Hydroxides: --")
        self.hydroxide_complexes_label.setStyleSheet("font-size: 14px; color: #E74C3C;")
        breakdown_layout.addWidget(self.hydroxide_complexes_label)
        
        breakdown_layout.addStretch()
        key_layout.addLayout(breakdown_layout)
        
        self.key_results_group.setLayout(key_layout)
    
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
        
        # Filter controls
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(['All Complexes', 'By Cation', 'Free Ions Only', 'Complexes Only', 'Hydroxides Only', 'Charged Only', 'Neutral Only'])
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        controls_layout.addWidget(QLabel("Filter:"))
        controls_layout.addWidget(self.filter_combo)
        
        # Sort controls
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['By Cation', 'Concentration', 'Name', 'Activity', 'Percentage', 'Type'])
        self.sort_combo.currentTextChanged.connect(self.apply_sort)
        controls_layout.addWidget(QLabel("Sort by:"))
        controls_layout.addWidget(self.sort_combo)
        
        # Export button
        self.export_btn = QPushButton("Export Data")
        self.export_btn.clicked.connect(self.export_data)
        controls_layout.addWidget(self.export_btn)
        
        controls_layout.addStretch()
        self.controls_group.setLayout(controls_layout)
    
    def create_summary_section(self):
        """Create the complexation summary section."""
        self.summary_group = QGroupBox("📊 Complexation Summary")
        self.summary_group.setFixedHeight(100)
        self.summary_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #95A5A6;
                border-radius: 5px;
                margin-top: 8px;
                padding-top: 8px;
            }
        """)
        
        summary_layout = QVBoxLayout()
        summary_layout.setAlignment(Qt.AlignTop)
        # Summary text - MUCH SMALLER HEIGHT
        self.summary_text = QTextEdit()
        self.summary_text.setMaximumHeight(100)  # Reduced from 80 to 50
        self.summary_text.setMinimumHeight(90)   # Reduced minimum height
        self.summary_text.setReadOnly(True)
        self.summary_text.setStyleSheet("""
            QTextEdit {
                background-color: #F8F9FA;
                border: 1px solid #BDC3C7;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
                font-size: 10px;  /* Reduced font size further */
                line-height: 1.1;  /* Even tighter line spacing */
                padding: 2px;      /* Reduced padding */
            }
        """)
        summary_layout.addWidget(self.summary_text)
        
        self.summary_group.setLayout(summary_layout)
        
    def create_complexes_table(self):
        """Create the complexes table."""
        self.complexes_table = QTableWidget()
        self.complexes_table.setColumnCount(8)
        self.complexes_table.setHorizontalHeaderLabels([
            'Complex', 'Concentration (mol/L)', 'Molality (mol/kg)', 
            'Activity Coefficient', 'Activity', 'Percentage (%)', 
            'Type', 'Cation'
        ])
        
        # Set table properties
        self.complexes_table.setAlternatingRowColors(True)
        self.complexes_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.complexes_table.setSortingEnabled(True)
        
        # Set column widths
        self.complexes_table.setColumnWidth(0, 150)  # Complex name
        self.complexes_table.setColumnWidth(1, 120)  # Concentration
        self.complexes_table.setColumnWidth(2, 120)  # Molality
        self.complexes_table.setColumnWidth(3, 120)  # Activity coefficient
        self.complexes_table.setColumnWidth(4, 100)  # Activity
        self.complexes_table.setColumnWidth(5, 100)  # Percentage
        self.complexes_table.setColumnWidth(6, 80)   # Type
        self.complexes_table.setColumnWidth(7, 80)   # Cation
        
        # Set styling
        self.complexes_table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #f5f5f5;
                gridline-color: #dddddd;
                border: 1px solid #cccccc;
            }
            QTableWidget::item {
                padding: 5px;
                color: #333333;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
                color: white;
            }
            QHeaderView::section {
                background-color: #5a5a5a;
                color: #ffffff;
                padding: 5px;
                border: 1px solid #555555;
                font-weight: bold;
            }
            QHeaderView::section:hover {
                background-color: #6a6a6a;
            }
        """)
        
    def update_results(self, results):
        """Update the complexes tab with new results."""
        if not results:
            self.clear_results()
            return
        
        # Calculate complexation data
        complexation_data = self.calculate_complexation_data(results)
        
        # Update KEY RESULTS SECTION (Most Important)
        self.update_key_results(complexation_data)
        
        # Update summary section
        self.update_summary_section(complexation_data)
        
        # Populate table
        self.populate_complexes_table(complexation_data)
    
    def update_key_results(self, complexation_data):
        """Update the key results section with complexation statistics."""
        if not complexation_data:
            self.total_complexes_label.setText("Total Complexes: --")
            self.total_complexed_label.setText("Total Complexed: -- mol/L")
            self.most_significant_label.setText("Most Significant: --")
            self.charged_complexes_label.setText("Charged: --")
            self.neutral_complexes_label.setText("Neutral: --")
            self.hydroxide_complexes_label.setText("Hydroxides: --")
            return
        
        # Separate free ions from complexes
        free_ions = {}
        complexes = {}
        
        for complex_name, data in complexation_data.items():
            if data.get('is_free_ion', False):
                free_ions[complex_name] = data
            else:
                complexes[complex_name] = data
        
        # Calculate statistics for complexes only
        total_complexes = len(complexes)
        total_complexed_conc = sum(data.get('concentration', 0) for data in complexes.values())
        
        # Find most significant complex (not free ion)
        most_significant = None
        max_concentration = 0
        for complex_name, data in complexes.items():
            concentration = data.get('concentration', 0)
            if concentration > max_concentration:
                max_concentration = concentration
                most_significant = complex_name
        
        # Count by type (only complexes, not free ions)
        charged_count = 0
        neutral_count = 0
        hydroxide_count = 0
        
        for complex_name, data in complexes.items():
            complex_type = data.get('type', 'Unknown')
            if complex_type == 'Charged':
                charged_count += 1
            elif complex_type == 'Neutral':
                neutral_count += 1
            elif complex_type == 'Hydroxide':
                hydroxide_count += 1
        
        # Update labels
        self.total_complexes_label.setText(f"Total Complexes: {total_complexes}")
        self.total_complexed_label.setText(f"Total Complexed: {total_complexed_conc:.6f} mol/L")
        
        if most_significant:
            most_sig_conc = complexes[most_significant].get('concentration', 0)
            self.most_significant_label.setText(f"Most Significant: {most_significant} ({most_sig_conc:.6f})")
        else:
            self.most_significant_label.setText("Most Significant: --")
        
        self.charged_complexes_label.setText(f"Charged: {charged_count}")
        self.neutral_complexes_label.setText(f"Neutral: {neutral_count}")
        self.hydroxide_complexes_label.setText(f"Hydroxides: {hydroxide_count}")
    
    def update_summary_section(self, complexation_data):
        """Update the summary section with complexation details."""
        if not complexation_data:
            self.summary_text.clear()
            return
        
        summary_text = "Complexation Summary:\n"
        summary_text += "=" * 30 + "\n"
        
        # Group by cation
        cation_groups = {}
        cation_totals = {}
        
        for complex_name, data in complexation_data.items():
            cation = data.get('cation', 'Unknown')
            concentration = data.get('concentration', 0)
            
            if cation not in cation_groups:
                cation_groups[cation] = []
                cation_totals[cation] = 0
            
            cation_groups[cation].append((complex_name, data))
            cation_totals[cation] += concentration
        
        # Show summary for each cation
        for cation, total_concentration in cation_totals.items():
            if cation != 'Unknown' and total_concentration > 1e-6:
                summary_text += f"\n{cation} total: {total_concentration:.6f} mol/L, 100%\n"
                
                # Sort all species for this cation by concentration
                if cation in cation_groups:
                    sorted_species = sorted(cation_groups[cation], 
                                         key=lambda x: x[1].get('concentration', 0), 
                                         reverse=True)
                    
                    for species_name, species_data in sorted_species:
                        concentration = species_data.get('concentration', 0)
                        if concentration > 1e-8:  # Only show significant species
                            percentage = (concentration / total_concentration * 100) if total_concentration > 0 else 0
                            summary_text += f"{species_name}: {concentration:.6f} mol/L ({percentage:.1f}%)\n"
        
        self.summary_text.setPlainText(summary_text)
        
    def calculate_complexation_data(self, results):
        """Calculate complexation data from results."""
        complexation_data = {}
        
        # Get basic data
        free_ions = results.get('free_ions', {})
        complex_concentrations = results.get('complex_concentrations', {})
        hydroxide_species_report = results.get('hydroxide_species_report', {})
        activity_coeffs = results.get('activity_coefficients', {})
        mass_balances = results.get('mass_balances', {})
        density = results.get('density', 1.0)
        
        # Process free ions first
        for species, concentration in free_ions.items():
            if isinstance(concentration, (int, float)) and concentration > 0:
                # Get activity coefficient from the actual data
                activity_coeff = activity_coeffs.get(species, 1.0)
                
                # Convert to molality
                molality = concentration / density
                
                # Calculate activity
                activity = molality * activity_coeff
                
                # Determine cation
                cation = self.determine_cation(species)
                
                # Determine type
                complex_type = self.determine_complex_type(species)
                
                # Calculate percentage
                percentage = self.calculate_percentage(species, concentration, mass_balances)
                
                complexation_data[species] = {
                    'concentration': concentration,
                    'molality': molality,
                    'activity_coefficient': activity_coeff,
                    'activity': activity,
                    'percentage': percentage,
                    'type': complex_type,
                    'cation': cation,
                    'is_free_ion': True
                }
        
        # Process complexes
        # Handle both dictionary and list formats for complex_concentrations
        if isinstance(complex_concentrations, dict):
            # Dictionary format (Working, Enhanced engines)
            for complex_name, concentration in complex_concentrations.items():
                # Handle different types of concentration values
                if isinstance(concentration, (int, float)):
                    actual_concentration = concentration
                elif isinstance(concentration, dict):
                    # If it's a dict, try to get the concentration value
                    actual_concentration = concentration.get('concentration', 0.0)
                    if not isinstance(actual_concentration, (int, float)):
                        actual_concentration = 0.0
                else:
                    actual_concentration = 0.0
                    
                if actual_concentration <= 0:
                    continue
                    
                # Convert to molality
                molality = actual_concentration / density
                
                # Get activity coefficient from the actual data
                activity_coeff = activity_coeffs.get(complex_name, 1.0)
                
                # Calculate activity
                activity = molality * activity_coeff
                
                # Determine cation
                cation = self.determine_cation(complex_name)
                
                # Determine type
                complex_type = self.determine_complex_type(complex_name)
                
                # Calculate percentage
                percentage = self.calculate_percentage(complex_name, actual_concentration, mass_balances)
                
                complexation_data[complex_name] = {
                    'concentration': actual_concentration,
                    'molality': molality,
                    'activity_coefficient': activity_coeff,
                    'activity': activity,
                    'percentage': percentage,
                    'type': complex_type,
                    'cation': cation,
                    'is_free_ion': False
                }
        elif isinstance(complex_concentrations, list):
            # List format (Optimized engine)
            for complex_data in complex_concentrations:
                if isinstance(complex_data, dict):
                    complex_name = complex_data.get('name', '')
                    concentration = complex_data.get('concentration', 0.0)
                    
                    if concentration <= 0:
                        continue
                        
                    # Convert to molality
                    molality = concentration / density
                    
                    # Get activity coefficient from the actual data
                    activity_coeff = activity_coeffs.get(complex_name, 1.0)
                    
                    # Calculate activity
                    activity = molality * activity_coeff
                    
                    # Determine cation
                    cation = self.determine_cation(complex_name)
                    
                    # Determine type
                    complex_type = self.determine_complex_type(complex_name)
                    
                    # Calculate percentage
                    percentage = self.calculate_percentage(complex_name, concentration, mass_balances)
                    
                    complexation_data[complex_name] = {
                        'concentration': concentration,
                        'molality': molality,
                        'activity_coefficient': activity_coeff,
                        'activity': activity,
                        'percentage': percentage,
                        'type': complex_type,
                        'cation': cation,
                        'is_free_ion': False
                    }
        
        # Process hydroxide species from metal hydroxide speciation
        for metal_ion, hydroxide_species in hydroxide_species_report.items():
            if isinstance(hydroxide_species, dict):
                for species_name, concentration in hydroxide_species.items():
                    if species_name != metal_ion and concentration > 0:  # Skip the free metal ion itself
                        # Convert to molality
                        molality = concentration / density
                        
                        # Get activity coefficient
                        activity_coeff = activity_coeffs.get(species_name, 1.0)
                        
                        # Calculate activity
                        activity = molality * activity_coeff
                        
                        # Determine cation
                        cation = self.determine_cation(species_name)
                        
                        # Determine type (hydroxide complex)
                        complex_type = "Hydroxide"
                        
                        # Calculate percentage
                        percentage = self.calculate_percentage(species_name, concentration, mass_balances)
                        
                        complexation_data[species_name] = {
                            'concentration': concentration,
                            'molality': molality,
                            'activity_coefficient': activity_coeff,
                            'activity': activity,
                            'percentage': percentage,
                            'type': complex_type,
                            'cation': cation,
                            'is_free_ion': False,
                            'is_hydroxide': True
                        }
            
        return complexation_data
        
    def determine_cation(self, complex_name):
        """Determine the main cation in a complex."""
        # More comprehensive cation detection
        cations = [
            ('Fe+++', 'Fe+++'), ('Fe++', 'Fe++'), ('Fe+', 'Fe+'),
            ('Al+++', 'Al+++'), ('Al++', 'Al++'), ('Al+', 'Al+'),
            ('Ca++', 'Ca++'), ('Ca+', 'Ca+'),
            ('Mg++', 'Mg++'), ('Mg+', 'Mg+'),
            ('Na+', 'Na+'),
            ('K+', 'K+'),
            ('H+', 'H+'),
            ('NH4+', 'NH4+')
        ]
        
        for cation_pattern, cation_name in cations:
            if cation_pattern in complex_name:
                return cation_name
                
        # If no exact match, try partial matches
        if 'Fe' in complex_name:
            return 'Fe+++'
        elif 'Al' in complex_name:
            return 'Al+++'
        elif 'Ca' in complex_name:
            return 'Ca++'
        elif 'Mg' in complex_name:
            return 'Mg++'
        elif 'Na' in complex_name:
            return 'Na+'
        elif 'K' in complex_name:
            return 'K+'
        elif 'H' in complex_name:
            return 'H+'
            
        return 'Other'
        
    def determine_complex_type(self, complex_name):
        """Determine the type of complex."""
        if 'OH' in complex_name:
            return 'Hydroxide'
        elif 'CO3' in complex_name:
            return 'Carbonate'
        elif 'SO4' in complex_name:
            return 'Sulfate'
        elif 'Cl' in complex_name:
            return 'Chloride'
        elif 'NO3' in complex_name:
            return 'Nitrate'
        elif 'PO4' in complex_name:
            return 'Phosphate'
        else:
            return 'Other'
            
    def calculate_percentage(self, complex_name, concentration, mass_balances):
        """Calculate the percentage of total element in this complex."""
        # Find the cation
        cation = self.determine_cation(complex_name)
        
        # Debug: print what we're looking for
        print(f"DEBUG: Complex {complex_name}, cation: {cation}, concentration: {concentration}")
        print(f"DEBUG: Available mass_balances keys: {list(mass_balances.keys())}")
        
        if cation in mass_balances and isinstance(mass_balances[cation], dict):
            total = mass_balances[cation].get('total', 0)
            print(f"DEBUG: Found total for {cation}: {total}")
            if total > 0:
                percentage = (concentration / total) * 100
                print(f"DEBUG: Calculated percentage: {percentage}")
                return percentage
        elif cation != 'Other':
            # Try to find the cation in a different format
            for key in mass_balances:
                if cation in key or key in cation:
                    if isinstance(mass_balances[key], dict):
                        total = mass_balances[key].get('total', 0)
                        if total > 0:
                            return (concentration / total) * 100
                    elif isinstance(mass_balances[key], (int, float)) and mass_balances[key] > 0:
                        return (concentration / mass_balances[key]) * 100
                
        return 0.0
        
    def populate_complexes_table(self, complexation_data):
        """Populate the complexes table with data."""
        # Clear existing data
        self.complexes_table.setRowCount(0)
        
        if not complexation_data:
            return
            
        # Convert to list for sorting
        data_list = []
        for complex_name, data in complexation_data.items():
            data_list.append((complex_name, data))
            
        # Apply current filter and sort
        filtered_data = self.apply_current_filter(data_list)
        sorted_data = self.apply_current_sort(filtered_data)
        
        # Populate table
        self.complexes_table.setRowCount(len(sorted_data))
        
        for row, (complex_name, data) in enumerate(sorted_data):
            # Complex name - add indicators for different types
            display_name = complex_name
            if data.get('is_free_ion', False):
                display_name = f"{complex_name} (Free)"
            elif data.get('is_hydroxide', False):
                display_name = f"{complex_name} (OH)"
            
            name_item = QTableWidgetItem(display_name)
            if data.get('is_free_ion', False):
                name_item.setBackground(QColor(240, 248, 255))  # Light blue background for free ions
            elif data.get('is_hydroxide', False):
                name_item.setBackground(QColor(255, 248, 220))  # Light yellow background for hydroxides
            self.complexes_table.setItem(row, 0, name_item)
            
            # Concentration
            conc_item = QTableWidgetItem(f"{data['concentration']:.2e}")
            conc_item.setData(Qt.UserRole, data['concentration'])
            self.complexes_table.setItem(row, 1, conc_item)
            
            # Molality
            mol_item = QTableWidgetItem(f"{data['molality']:.2e}")
            mol_item.setData(Qt.UserRole, data['molality'])
            self.complexes_table.setItem(row, 2, mol_item)
            
            # Activity coefficient
            gamma_item = QTableWidgetItem(f"{data['activity_coefficient']:.4f}")
            gamma_item.setData(Qt.UserRole, data['activity_coefficient'])
            self.complexes_table.setItem(row, 3, gamma_item)
            
            # Activity
            activity_item = QTableWidgetItem(f"{data['activity']:.2e}")
            activity_item.setData(Qt.UserRole, data['activity'])
            self.complexes_table.setItem(row, 4, activity_item)
            
            # Percentage
            pct_item = QTableWidgetItem(f"{data['percentage']:.2f}")
            pct_item.setData(Qt.UserRole, data['percentage'])
            self.complexes_table.setItem(row, 5, pct_item)
            
            # Type
            self.complexes_table.setItem(row, 6, QTableWidgetItem(data['type']))
            
            # Cation
            self.complexes_table.setItem(row, 7, QTableWidgetItem(data['cation']))
            
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Complexes':
            return data_list
        elif filter_text == 'By Cation':
            # Group by cation and organize: Free ions first, then hydroxides, then other complexes
            grouped = {}
            for complex_name, data in data_list:
                cation = data['cation']
                if cation not in grouped:
                    grouped[cation] = {'free': [], 'hydroxide': [], 'other': []}
                
                if data.get('is_free_ion', False):
                    grouped[cation]['free'].append((complex_name, data))
                elif data.get('is_hydroxide', False):
                    grouped[cation]['hydroxide'].append((complex_name, data))
                else:
                    grouped[cation]['other'].append((complex_name, data))
            
            # Return organized by cation: free ions first, then hydroxides, then others
            result = []
            for cation in sorted(grouped.keys()):
                # Sort each group by concentration (highest first)
                grouped[cation]['free'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['hydroxide'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                grouped[cation]['other'].sort(key=lambda x: x[1]['concentration'], reverse=True)
                
                # Add in order: free ions, hydroxides, other complexes
                result.extend(grouped[cation]['free'])
                result.extend(grouped[cation]['hydroxide'])
                result.extend(grouped[cation]['other'])
            
            return result
        elif filter_text == 'Free Ions Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_free_ion', False)]
        elif filter_text == 'Complexes Only':
            return [(name, data) for name, data in data_list 
                   if not data.get('is_free_ion', False)]
        elif filter_text == 'Hydroxides Only':
            return [(name, data) for name, data in data_list 
                   if data.get('is_hydroxide', False)]
        elif filter_text == 'Charged Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] != 1.0]
        elif filter_text == 'Neutral Only':
            return [(name, data) for name, data in data_list 
                   if data['activity_coefficient'] == 1.0]
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'By Cation':
            # Sort by cation first, then by concentration within each cation
            return sorted(data_list, key=lambda x: (x[1]['cation'], -x[1]['concentration']))
        elif sort_text == 'Concentration':
            return sorted(data_list, key=lambda x: x[1]['concentration'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Activity':
            return sorted(data_list, key=lambda x: x[1]['activity'], reverse=True)
        elif sort_text == 'Percentage':
            return sorted(data_list, key=lambda x: x[1]['percentage'], reverse=True)
        elif sort_text == 'Type':
            return sorted(data_list, key=lambda x: x[1]['type'])
        else:
            return data_list
            
    def apply_filter(self):
        """Apply the selected filter."""
        # This will be called when filter changes
        # The actual filtering is done in update_results
        pass
        
    def apply_sort(self):
        """Apply the selected sort."""
        # This will be called when sort changes
        # The actual sorting is done in update_results
        pass
        
    def export_data(self):
        """Export complexes data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the complexes table."""
        self.complexes_table.setRowCount(0) 





