#!/usr/bin/env python3
"""
Free Ions Tab
=============

Displays free ion concentrations in a table format.
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
import pandas as pd


class FreeIonsTab(QWidget):
    """Free ions tab displaying free ion concentrations."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the free ions tab UI."""
        layout = QVBoxLayout()
        
        # Create title
        title = QLabel("Free Ion Concentrations")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Create description
        description = QLabel("Free ion concentrations in the solution (mol/L)")
        description.setStyleSheet("color: #666666; margin: 5px;")
        description.setAlignment(Qt.AlignCenter)
        layout.addWidget(description)
        
        # Create table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Species", "Concentration (mol/L)", "Activity Coefficient"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #cccccc;
                background-color: #ffffff;
                alternate-background-color: #f8f8f8;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 8px;
                border: 1px solid #cccccc;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table)
        
        # Create status label
        self.status_label = QLabel("No data available")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-style: italic; margin: 10px;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def update_results(self, results):
        """Update the free ions tab with new results."""
        free_ions = results.get('free_ions', {})
        activity_coefficients = results.get('activity_coefficients', {})
        
        if not free_ions:
            self.status_label.setText("No free ions data available")
            self.table.setRowCount(0)
            return
        
        # Prepare data for table
        table_data = []
        for species, concentration in free_ions.items():
            if isinstance(concentration, (int, float)) and concentration > 0:
                activity_coeff = activity_coefficients.get(species, 1.0)
                table_data.append([species, concentration, activity_coeff])
        
        # Sort by concentration (highest first)
        table_data.sort(key=lambda x: x[1], reverse=True)
        
        # Update table
        self.table.setRowCount(len(table_data))
        for row, (species, concentration, activity_coeff) in enumerate(table_data):
            # Species name
            species_item = QTableWidgetItem(species)
            species_item.setFlags(species_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, species_item)
            
            # Concentration
            conc_item = QTableWidgetItem(f"{concentration:.2e}")
            conc_item.setFlags(conc_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, conc_item)
            
            # Activity coefficient
            activity_item = QTableWidgetItem(f"{activity_coeff:.4f}")
            activity_item.setFlags(activity_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, activity_item)
        
        # Update status
        if table_data:
            self.status_label.setText(f"Showing {len(table_data)} free ions")
        else:
            self.status_label.setText("No significant free ions found")
        
        # Resize columns to content
        self.table.resizeColumnsToContents()
        
    def clear_results(self):
        """Clear the free ions tab."""
        self.table.setRowCount(0)
        self.status_label.setText("No data available") 
"""
Free Ions Tab
=============

Displays free ion concentrations in a table format.
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
import pandas as pd


class FreeIonsTab(QWidget):
    """Free ions tab displaying free ion concentrations."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the free ions tab UI."""
        layout = QVBoxLayout()
        
        # Create title
        title = QLabel("Free Ion Concentrations")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Create description
        description = QLabel("Free ion concentrations in the solution (mol/L)")
        description.setStyleSheet("color: #666666; margin: 5px;")
        description.setAlignment(Qt.AlignCenter)
        layout.addWidget(description)
        
        # Create table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Species", "Concentration (mol/L)", "Activity Coefficient"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #cccccc;
                background-color: #ffffff;
                alternate-background-color: #f8f8f8;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 8px;
                border: 1px solid #cccccc;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table)
        
        # Create status label
        self.status_label = QLabel("No data available")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-style: italic; margin: 10px;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def update_results(self, results):
        """Update the free ions tab with new results."""
        free_ions = results.get('free_ions', {})
        activity_coefficients = results.get('activity_coefficients', {})
        
        if not free_ions:
            self.status_label.setText("No free ions data available")
            self.table.setRowCount(0)
            return
        
        # Prepare data for table
        table_data = []
        for species, concentration in free_ions.items():
            if isinstance(concentration, (int, float)) and concentration > 0:
                activity_coeff = activity_coefficients.get(species, 1.0)
                table_data.append([species, concentration, activity_coeff])
        
        # Sort by concentration (highest first)
        table_data.sort(key=lambda x: x[1], reverse=True)
        
        # Update table
        self.table.setRowCount(len(table_data))
        for row, (species, concentration, activity_coeff) in enumerate(table_data):
            # Species name
            species_item = QTableWidgetItem(species)
            species_item.setFlags(species_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, species_item)
            
            # Concentration
            conc_item = QTableWidgetItem(f"{concentration:.2e}")
            conc_item.setFlags(conc_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, conc_item)
            
            # Activity coefficient
            activity_item = QTableWidgetItem(f"{activity_coeff:.4f}")
            activity_item.setFlags(activity_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, activity_item)
        
        # Update status
        if table_data:
            self.status_label.setText(f"Showing {len(table_data)} free ions")
        else:
            self.status_label.setText("No significant free ions found")
        
        # Resize columns to content
        self.table.resizeColumnsToContents()
        
    def clear_results(self):
        """Clear the free ions tab."""
        self.table.setRowCount(0)
        self.status_label.setText("No data available") 
"""
Free Ions Tab
=============

Displays free ion concentrations in a table format.
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
import pandas as pd


class FreeIonsTab(QWidget):
    """Free ions tab displaying free ion concentrations."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the free ions tab UI."""
        layout = QVBoxLayout()
        
        # Create title
        title = QLabel("Free Ion Concentrations")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Create description
        description = QLabel("Free ion concentrations in the solution (mol/L)")
        description.setStyleSheet("color: #666666; margin: 5px;")
        description.setAlignment(Qt.AlignCenter)
        layout.addWidget(description)
        
        # Create table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Species", "Concentration (mol/L)", "Activity Coefficient"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #cccccc;
                background-color: #ffffff;
                alternate-background-color: #f8f8f8;
            }
            QHeaderView::section {
                background-color: #e0e0e0;
                padding: 8px;
                border: 1px solid #cccccc;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table)
        
        # Create status label
        self.status_label = QLabel("No data available")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-style: italic; margin: 10px;")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def update_results(self, results):
        """Update the free ions tab with new results."""
        free_ions = results.get('free_ions', {})
        activity_coefficients = results.get('activity_coefficients', {})
        
        if not free_ions:
            self.status_label.setText("No free ions data available")
            self.table.setRowCount(0)
            return
        
        # Prepare data for table
        table_data = []
        for species, concentration in free_ions.items():
            if isinstance(concentration, (int, float)) and concentration > 0:
                activity_coeff = activity_coefficients.get(species, 1.0)
                table_data.append([species, concentration, activity_coeff])
        
        # Sort by concentration (highest first)
        table_data.sort(key=lambda x: x[1], reverse=True)
        
        # Update table
        self.table.setRowCount(len(table_data))
        for row, (species, concentration, activity_coeff) in enumerate(table_data):
            # Species name
            species_item = QTableWidgetItem(species)
            species_item.setFlags(species_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, species_item)
            
            # Concentration
            conc_item = QTableWidgetItem(f"{concentration:.2e}")
            conc_item.setFlags(conc_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, conc_item)
            
            # Activity coefficient
            activity_item = QTableWidgetItem(f"{activity_coeff:.4f}")
            activity_item.setFlags(activity_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, activity_item)
        
        # Update status
        if table_data:
            self.status_label.setText(f"Showing {len(table_data)} free ions")
        else:
            self.status_label.setText("No significant free ions found")
        
        # Resize columns to content
        self.table.resizeColumnsToContents()
        
    def clear_results(self):
        """Clear the free ions tab."""
        self.table.setRowCount(0)
        self.status_label.setText("No data available") 
 