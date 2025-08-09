#!/usr/bin/env python3
"""
Advanced Weak Acid Plotting Tab
===============================

Interactive plotting for weak acid speciation with:
- Dynamic pH range selection
- Alpha fraction visualization
- Interactive mouse controls
- Multiple pH line plotting
- Real-time calculations
"""

import sys
import os
import numpy as np
import math
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QFont, QColor, QPen, QBrush
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.patches as mpatches


class WeakAcidPlottingTab(QWidget):
    """Advanced plotting tab for weak acid speciation."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_results = None
        self.engine = None
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the plotting tab UI."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Advanced Weak Acid Speciation Plotting")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        layout.addWidget(title)
        
        # Controls section
        controls_group = QGroupBox("Plot Controls")
        controls_layout = QHBoxLayout()
        
        # pH range controls
        ph_layout = QVBoxLayout()
        ph_layout.addWidget(QLabel("pH Range:"))
        
        ph_range_layout = QHBoxLayout()
        self.ph_min_spin = QDoubleSpinBox()
        self.ph_min_spin.setRange(0, 14)
        self.ph_min_spin.setValue(0)
        self.ph_min_spin.setDecimals(1)
        self.ph_min_spin.setSuffix(" pH")
        
        self.ph_max_spin = QDoubleSpinBox()
        self.ph_max_spin.setRange(0, 14)
        self.ph_max_spin.setValue(14)
        self.ph_max_spin.setDecimals(1)
        self.ph_max_spin.setSuffix(" pH")
        
        ph_range_layout.addWidget(QLabel("Min:"))
        ph_range_layout.addWidget(self.ph_min_spin)
        ph_range_layout.addWidget(QLabel("Max:"))
        ph_range_layout.addWidget(self.ph_max_spin)
        ph_layout.addLayout(ph_range_layout)
        
        # Resolution control
        self.resolution_spin = QSpinBox()
        self.resolution_spin.setRange(10, 1000)
        self.resolution_spin.setValue(100)
        self.resolution_spin.setSuffix(" points")
        ph_layout.addWidget(QLabel("Resolution:"))
        ph_layout.addWidget(self.resolution_spin)
        
        controls_layout.addLayout(ph_layout)
        
        # Acid selection
        acid_layout = QVBoxLayout()
        acid_layout.addWidget(QLabel("Weak Acids:"))
        
        self.acid_list = QListWidget()
        self.acid_list.setSelectionMode(QListWidget.MultiSelection)
        self.acid_list.setMaximumHeight(150)
        acid_layout.addWidget(self.acid_list)
        
        controls_layout.addLayout(acid_layout)
        
        # Plot controls
        plot_layout = QVBoxLayout()
        
        self.plot_btn = QPushButton("Generate Plot")
        self.plot_btn.clicked.connect(self.generate_plot)
        plot_layout.addWidget(self.plot_btn)
        
        self.clear_btn = QPushButton("Clear Plot")
        self.clear_btn.clicked.connect(self.clear_plot)
        plot_layout.addWidget(self.clear_btn)
        
        self.add_line_btn = QPushButton("Add pH Line")
        self.add_line_btn.clicked.connect(self.add_ph_line)
        plot_layout.addWidget(self.add_line_btn)
        
        # pH line input
        ph_line_layout = QHBoxLayout()
        self.ph_line_spin = QDoubleSpinBox()
        self.ph_line_spin.setRange(0, 14)
        self.ph_line_spin.setValue(7.0)
        self.ph_line_spin.setDecimals(2)
        self.ph_line_spin.setSuffix(" pH")
        ph_line_layout.addWidget(QLabel("pH:"))
        ph_line_layout.addWidget(self.ph_line_spin)
        plot_layout.addLayout(ph_line_layout)
        
        controls_layout.addLayout(plot_layout)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)
        
        # Plot area
        plot_group = QGroupBox("Alpha Fraction Plot")
        plot_layout = QVBoxLayout()
        
        # Create matplotlib figure
        self.figure = Figure(figsize=(10, 6))
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        
        plot_layout.addWidget(self.canvas)
        plot_group.setLayout(plot_layout)
        layout.addWidget(plot_group)
        
        # Intersection table
        table_group = QGroupBox("Intersection Mole Fractions")
        table_layout = QVBoxLayout()
        
        # Create table for intersection data
        self.intersection_table = QTableWidget()
        self.intersection_table.setColumnCount(4)
        self.intersection_table.setHorizontalHeaderLabels(['pH Line', 'Acid', 'Species', 'Mole Fraction'])
        
        # Set table properties
        self.intersection_table.setAlternatingRowColors(True)
        self.intersection_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.intersection_table.setSortingEnabled(True)
        
        # Set column widths
        self.intersection_table.setColumnWidth(0, 80)   # pH Line
        self.intersection_table.setColumnWidth(1, 100)  # Acid
        self.intersection_table.setColumnWidth(2, 120)  # Species
        self.intersection_table.setColumnWidth(3, 120)  # Mole Fraction
        
        table_layout.addWidget(self.intersection_table)
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        # Status bar
        self.status_label = QLabel("Ready to plot")
        self.status_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
        # Initialize acid list
        self.initialize_acid_list()
        
    def initialize_acid_list(self):
        """Initialize the list of available weak acids from pKa database."""
        try:
            import json
            import os
            
            # Get the path to the pKa database
            current_dir = os.path.dirname(os.path.abspath(__file__))
            pka_file = os.path.join(current_dir, '..', '..', 'databases', 'pKas.json')
            
            with open(pka_file, 'r') as f:
                pka_database = json.load(f)
                
            # Get all acids from database
            acids = list(pka_database.keys())
            
            for acid in acids:
                item = QListWidgetItem(acid)
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                item.setCheckState(Qt.Unchecked)
                self.acid_list.addItem(item)
                
        except Exception as e:
            print(f"Error loading pKa database for acid list: {e}")
            # Fallback to hardcoded list
            acids = [
                'H2CO3', 'H3PO4', 'H2SO4', 'H4SiO4', 'H3BO3', 
                'H2S', 'NH4+', 'HF', 'HCN', 'H2SO3'
            ]
            
            for acid in acids:
                item = QListWidgetItem(acid)
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                item.setCheckState(Qt.Unchecked)
                self.acid_list.addItem(item)
    
    def update_results(self, results):
        """Update the tab with new results (optional)."""
        self.current_results = results
        
        # Get engine from results if available (optional)
        if 'engine' in results:
            self.engine = results['engine']
        
        self.status_label.setText("Ready to plot. Select acids and generate plot.")
    
    def generate_plot(self):
        """Generate the alpha fraction plot."""
        # No need for calculation results - plotting works independently
        
        # Get selected acids
        selected_acids = []
        for i in range(self.acid_list.count()):
            item = self.acid_list.item(i)
            if item.checkState() == Qt.Checked:
                selected_acids.append(item.text())
        
        if not selected_acids:
            QMessageBox.warning(self, "Warning", "Please select at least one weak acid.")
            return
        
        # Get pH range
        ph_min = self.ph_min_spin.value()
        ph_max = self.ph_max_spin.value()
        resolution = self.resolution_spin.value()
        
        if ph_min >= ph_max:
            QMessageBox.warning(self, "Warning", "pH min must be less than pH max.")
            return
        
        # Generate pH range
        ph_values = np.linspace(ph_min, ph_max, resolution)
        
        # Clear previous plot
        self.ax.clear()
        
        # Colors for different acids
        colors = ['#3498db', '#e74c3c', '#f39c12', '#9b59b6', '#1abc9c', 
                 '#34495e', '#e67e22', '#95a5a6', '#2c3e50', '#27ae60']
        
        # Plot each selected acid
        for i, acid in enumerate(selected_acids):
            color = colors[i % len(colors)]
            self.plot_acid_speciation(acid, ph_values, color)
        
        # Setup plot
        self.ax.set_xlabel('pH')
        self.ax.set_ylabel('Alpha Fraction')
        self.ax.set_title('Weak Acid Speciation vs pH')
        self.ax.grid(True, alpha=0.3)
        self.ax.legend()
        self.ax.set_ylim(0, 1)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText(f"Plot generated for {len(selected_acids)} acids")
    
    def plot_acid_speciation(self, acid_name, ph_values, color):
        """Plot speciation for a specific acid using pKa database."""
        # Load pKa database
        try:
            import json
            import os
            
            # Get the path to the pKa database
            current_dir = os.path.dirname(os.path.abspath(__file__))
            pka_file = os.path.join(current_dir, '..', '..', 'databases', 'pKas.json')
            
            with open(pka_file, 'r') as f:
                pka_database = json.load(f)
        except Exception as e:
            print(f"Error loading pKa database: {e}")
            return
        
        if acid_name not in pka_database:
            print(f"Acid {acid_name} not found in pKa database")
            return
        
        acid_data = pka_database[acid_name]
        species_mw = acid_data.get('species_mw', {})
        
        # Extract pKa values
        pka_values = []
        i = 1
        while f'pKa{i}' in acid_data:
            pka_values.append(acid_data[f'pKa{i}'])
            i += 1
        
        # If no numbered pKa values, try single 'pKa'
        if not pka_values and 'pKa' in acid_data:
            pka_values = [acid_data['pKa']]
        
        if not pka_values:
            print(f"No pKa values found for {acid_name}")
            return
            
        # Skip strong acids that are fully dissociated in pH 0-14
        if pka_values[0] < -1 and len(pka_values) == 1:
            print(f"Skipping {acid_name}: monoprotic strong acid (fully dissociated)")
            return
        
        # Get species names from species_mw
        species = list(species_mw.keys())
        
        # Create labels (convert to subscript/superscript)
        labels = []
        for species_name in species:
            label = species_name.replace('2', '₂').replace('3', '₃').replace('4', '₄')
            label = label.replace('+', '⁺').replace('-', '⁻')
            labels.append(label)
        
        # Calculate alpha fractions for each pH
        alpha_data = {}
        for species_name in species:
            alpha_data[species_name] = []
        
        print(f"DEBUG: Processing {acid_name} with {len(species)} species and {len(pka_values)} pKa values")
        print(f"DEBUG: Species: {species}")
        print(f"DEBUG: pKa values: {pka_values}")
        
        for ph in ph_values:
            H = 10**(-ph)
            
            # Calculate alpha fractions
            if pka_values[0] < -1:  # Strong acid case (like H2SO4, HCl, HNO3)
                print(f"DEBUG: Strong acid case for {acid_name}")
                if len(pka_values) >= 2:
                    pKa2 = pka_values[1]
                    Ka2 = 10**(-pKa2)
                    denominator = H + Ka2
                    alpha1 = Ka2 / denominator
                    alpha2 = H / denominator
                    alpha0 = 0.0
                    
                    alpha_data[species[0]].append(alpha0)
                    alpha_data[species[1]].append(alpha1)
                    alpha_data[species[2]].append(alpha2)
                else:
                    # For monoprotic strong acids like HCl, HNO3
                    print(f"DEBUG: Monoprotic strong acid - fully dissociated")
                    # These are fully dissociated, so no speciation to plot
                    continue
            else:  # Weak acid case
                print(f"DEBUG: Weak acid case for {acid_name}")
                # Calculate denominator D = [H+]^n + K1[H+]^(n-1) + K1K2[H+]^(n-2) + ... + K1K2...Kn
                denominator_terms = []
                
                # First term: [H+]^n
                denominator_terms.append(H**len(pka_values))
                
                # Subsequent terms: K1K2...Ki * [H+]^(n-i)
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    term = product_k * (H**(len(pka_values) - i))
                    denominator_terms.append(term)
                
                denominator = sum(denominator_terms)
                
                # Calculate alpha fractions
                # First species (fully protonated): α0 = [H+]^n / D
                alpha_data[species[0]].append((H**len(pka_values)) / denominator)
                
                # Subsequent species: αi = K1K2...Ki * [H+]^(n-i) / D
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    alpha_frac = (product_k * (H**(len(pka_values) - i))) / denominator
                    alpha_data[species[i]].append(alpha_frac)
        
        # Plot each species
        for i, species_name in enumerate(species):
            if species_name in alpha_data and len(alpha_data[species_name]) > 0:
                self.ax.plot(ph_values, alpha_data[species_name], 
                           color=color, linewidth=2, 
                           label=f"{acid_name} - {labels[i]}")
    
    def add_ph_line(self):
        """Add a vertical line at a specific pH value and calculate intersections."""
        ph_value = self.ph_line_spin.value()
        
        # Add vertical line
        self.ax.axvline(x=ph_value, color='red', linestyle='--', alpha=0.7, linewidth=2)
        
        # Add text label
        self.ax.text(ph_value + 0.1, 0.9, f'pH = {ph_value}', 
                    rotation=90, verticalalignment='top', color='red')
        
        # Calculate and display intersection data
        self.calculate_intersections(ph_value)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText(f"Added pH line at {ph_value} and calculated intersections")
    
    def calculate_intersections(self, ph_value):
        """Calculate mole fractions at the specified pH for all plotted acids."""
        # Clear previous intersection data
        self.intersection_table.setRowCount(0)
        
        # Get selected acids
        selected_acids = []
        for i in range(self.acid_list.count()):
            item = self.acid_list.item(i)
            if item.checkState() == Qt.Checked:
                selected_acids.append(item.text())
        
        if not selected_acids:
            return
        
        # Calculate intersections for each acid
        row = 0
        for acid_name in selected_acids:
            # Load pKa database
            try:
                import json
                import os
                
                current_dir = os.path.dirname(os.path.abspath(__file__))
                pka_file = os.path.join(current_dir, '..', '..', 'databases', 'pKas.json')
                
                with open(pka_file, 'r') as f:
                    pka_database = json.load(f)
            except Exception as e:
                print(f"Error loading pKa database: {e}")
                continue
            
            if acid_name not in pka_database:
                continue
            
            acid_data = pka_database[acid_name]
            species_mw = acid_data.get('species_mw', {})
            species = list(species_mw.keys())
            
            # Extract pKa values
            pka_values = []
            i = 1
            while f'pKa{i}' in acid_data:
                pka_values.append(acid_data[f'pKa{i}'])
                i += 1
            
            if not pka_values and 'pKa' in acid_data:
                pka_values = [acid_data['pKa']]
            
            if not pka_values:
                continue
            
            # Calculate alpha fractions at this pH
            H = 10**(-ph_value)
            
            if pka_values[0] < -1:  # Strong acid case
                if len(pka_values) >= 2:
                    pKa2 = pka_values[1]
                    Ka2 = 10**(-pKa2)
                    denominator = H + Ka2
                    alpha1 = Ka2 / denominator
                    alpha2 = H / denominator
                    alpha0 = 0.0
                    
                    # Add to table
                    if len(species) >= 3:
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[0]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha0:.4f}"))
                        row += 1
                        
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[1]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha1:.4f}"))
                        row += 1
                        
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[2]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha2:.4f}"))
                        row += 1
            else:  # Weak acid case
                # Calculate denominator
                denominator_terms = []
                denominator_terms.append(H**len(pka_values))
                
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    term = product_k * (H**(len(pka_values) - i))
                    denominator_terms.append(term)
                
                denominator = sum(denominator_terms)
                
                # Calculate alpha fractions
                alpha_fractions = []
                alpha_fractions.append((H**len(pka_values)) / denominator)
                
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    alpha_frac = (product_k * (H**(len(pka_values) - i))) / denominator
                    alpha_fractions.append(alpha_frac)
                
                # Add to table
                for i, species_name in enumerate(species):
                    if i < len(alpha_fractions):
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species_name))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha_fractions[i]:.4f}"))
                        row += 1
    
    def clear_plot(self):
        """Clear the current plot."""
        self.ax.clear()
        self.ax.set_xlabel('pH')
        self.ax.set_ylabel('Alpha Fraction')
        self.ax.set_title('Weak Acid Speciation vs pH')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_ylim(0, 1)
        
        # Clear intersection table
        self.intersection_table.setRowCount(0)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText("Plot cleared")
    
    def clear_results(self):
        """Clear all results from the tab."""
        self.current_results = None
        self.engine = None
        self.clear_plot()
        self.status_label.setText("Ready to plot") 
        
        # Add text label
        self.ax.text(ph_value + 0.1, 0.9, f'pH = {ph_value}', 
                    rotation=90, verticalalignment='top', color='red')
        
        # Calculate and display intersection data
        self.calculate_intersections(ph_value)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText(f"Added pH line at {ph_value} and calculated intersections")
    
    def calculate_intersections(self, ph_value):
        """Calculate mole fractions at the specified pH for all plotted acids."""
        # Clear previous intersection data
        self.intersection_table.setRowCount(0)
        
        # Get selected acids
        selected_acids = []
        for i in range(self.acid_list.count()):
            item = self.acid_list.item(i)
            if item.checkState() == Qt.Checked:
                selected_acids.append(item.text())
        
        if not selected_acids:
            return
        
        # Calculate intersections for each acid
        row = 0
        for acid_name in selected_acids:
            # Load pKa database
            try:
                import json
                import os
                
                current_dir = os.path.dirname(os.path.abspath(__file__))
                pka_file = os.path.join(current_dir, '..', '..', 'databases', 'pKas.json')
                
                with open(pka_file, 'r') as f:
                    pka_database = json.load(f)
            except Exception as e:
                print(f"Error loading pKa database: {e}")
                continue
            
            if acid_name not in pka_database:
                continue
            
            acid_data = pka_database[acid_name]
            species_mw = acid_data.get('species_mw', {})
            species = list(species_mw.keys())
            
            # Extract pKa values
            pka_values = []
            i = 1
            while f'pKa{i}' in acid_data:
                pka_values.append(acid_data[f'pKa{i}'])
                i += 1
            
            if not pka_values and 'pKa' in acid_data:
                pka_values = [acid_data['pKa']]
            
            if not pka_values:
                continue
            
            # Calculate alpha fractions at this pH
            H = 10**(-ph_value)
            
            if pka_values[0] < -1:  # Strong acid case
                if len(pka_values) >= 2:
                    pKa2 = pka_values[1]
                    Ka2 = 10**(-pKa2)
                    denominator = H + Ka2
                    alpha1 = Ka2 / denominator
                    alpha2 = H / denominator
                    alpha0 = 0.0
                    
                    # Add to table
                    if len(species) >= 3:
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[0]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha0:.4f}"))
                        row += 1
                        
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[1]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha1:.4f}"))
                        row += 1
                        
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[2]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha2:.4f}"))
                        row += 1
            else:  # Weak acid case
                # Calculate denominator
                denominator_terms = []
                denominator_terms.append(H**len(pka_values))
                
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    term = product_k * (H**(len(pka_values) - i))
                    denominator_terms.append(term)
                
                denominator = sum(denominator_terms)
                
                # Calculate alpha fractions
                alpha_fractions = []
                alpha_fractions.append((H**len(pka_values)) / denominator)
                
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    alpha_frac = (product_k * (H**(len(pka_values) - i))) / denominator
                    alpha_fractions.append(alpha_frac)
                
                # Add to table
                for i, species_name in enumerate(species):
                    if i < len(alpha_fractions):
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species_name))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha_fractions[i]:.4f}"))
                        row += 1
    
    def clear_plot(self):
        """Clear the current plot."""
        self.ax.clear()
        self.ax.set_xlabel('pH')
        self.ax.set_ylabel('Alpha Fraction')
        self.ax.set_title('Weak Acid Speciation vs pH')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_ylim(0, 1)
        
        # Clear intersection table
        self.intersection_table.setRowCount(0)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText("Plot cleared")
    
    def clear_results(self):
        """Clear all results from the tab."""
        self.current_results = None
        self.engine = None
        self.clear_plot()
        self.status_label.setText("Ready to plot") 
        
        # Add text label
        self.ax.text(ph_value + 0.1, 0.9, f'pH = {ph_value}', 
                    rotation=90, verticalalignment='top', color='red')
        
        # Calculate and display intersection data
        self.calculate_intersections(ph_value)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText(f"Added pH line at {ph_value} and calculated intersections")
    
    def calculate_intersections(self, ph_value):
        """Calculate mole fractions at the specified pH for all plotted acids."""
        # Clear previous intersection data
        self.intersection_table.setRowCount(0)
        
        # Get selected acids
        selected_acids = []
        for i in range(self.acid_list.count()):
            item = self.acid_list.item(i)
            if item.checkState() == Qt.Checked:
                selected_acids.append(item.text())
        
        if not selected_acids:
            return
        
        # Calculate intersections for each acid
        row = 0
        for acid_name in selected_acids:
            # Load pKa database
            try:
                import json
                import os
                
                current_dir = os.path.dirname(os.path.abspath(__file__))
                pka_file = os.path.join(current_dir, '..', '..', 'databases', 'pKas.json')
                
                with open(pka_file, 'r') as f:
                    pka_database = json.load(f)
            except Exception as e:
                print(f"Error loading pKa database: {e}")
                continue
            
            if acid_name not in pka_database:
                continue
            
            acid_data = pka_database[acid_name]
            species_mw = acid_data.get('species_mw', {})
            species = list(species_mw.keys())
            
            # Extract pKa values
            pka_values = []
            i = 1
            while f'pKa{i}' in acid_data:
                pka_values.append(acid_data[f'pKa{i}'])
                i += 1
            
            if not pka_values and 'pKa' in acid_data:
                pka_values = [acid_data['pKa']]
            
            if not pka_values:
                continue
            
            # Calculate alpha fractions at this pH
            H = 10**(-ph_value)
            
            if pka_values[0] < -1:  # Strong acid case
                if len(pka_values) >= 2:
                    pKa2 = pka_values[1]
                    Ka2 = 10**(-pKa2)
                    denominator = H + Ka2
                    alpha1 = Ka2 / denominator
                    alpha2 = H / denominator
                    alpha0 = 0.0
                    
                    # Add to table
                    if len(species) >= 3:
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[0]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha0:.4f}"))
                        row += 1
                        
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[1]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha1:.4f}"))
                        row += 1
                        
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species[2]))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha2:.4f}"))
                        row += 1
            else:  # Weak acid case
                # Calculate denominator
                denominator_terms = []
                denominator_terms.append(H**len(pka_values))
                
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    term = product_k * (H**(len(pka_values) - i))
                    denominator_terms.append(term)
                
                denominator = sum(denominator_terms)
                
                # Calculate alpha fractions
                alpha_fractions = []
                alpha_fractions.append((H**len(pka_values)) / denominator)
                
                for i in range(1, len(pka_values) + 1):
                    product_k = 1.0
                    for j in range(i):
                        product_k *= 10**(-pka_values[j])
                    alpha_frac = (product_k * (H**(len(pka_values) - i))) / denominator
                    alpha_fractions.append(alpha_frac)
                
                # Add to table
                for i, species_name in enumerate(species):
                    if i < len(alpha_fractions):
                        self.intersection_table.insertRow(row)
                        self.intersection_table.setItem(row, 0, QTableWidgetItem(f"{ph_value:.2f}"))
                        self.intersection_table.setItem(row, 1, QTableWidgetItem(acid_name))
                        self.intersection_table.setItem(row, 2, QTableWidgetItem(species_name))
                        self.intersection_table.setItem(row, 3, QTableWidgetItem(f"{alpha_fractions[i]:.4f}"))
                        row += 1
    
    def clear_plot(self):
        """Clear the current plot."""
        self.ax.clear()
        self.ax.set_xlabel('pH')
        self.ax.set_ylabel('Alpha Fraction')
        self.ax.set_title('Weak Acid Speciation vs pH')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_ylim(0, 1)
        
        # Clear intersection table
        self.intersection_table.setRowCount(0)
        
        # Refresh canvas
        self.canvas.draw()
        
        self.status_label.setText("Plot cleared")
    
    def clear_results(self):
        """Clear all results from the tab."""
        self.current_results = None
        self.engine = None
        self.clear_plot()
        self.status_label.setText("Ready to plot") 
        self.status_label.setText("Results cleared") 