#!/usr/bin/env python3
"""
Precipitation Tab
================

Displays precipitation results including:
- Mineral saturation indices
- Precipitation amounts
- Mineral types
- Saturation states
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
import math
import numpy as np


class PrecipitationTab(QWidget):
    """Precipitation tab for displaying precipitation results."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the precipitation tab UI."""
        layout = QVBoxLayout()
        
        # Create controls
        controls_layout = QHBoxLayout()
        
        # Filter controls
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(['All Minerals', 'Precipitating Only', 'Saturated Only', 'Near Saturation', 'Undersaturated Only'])
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        controls_layout.addWidget(QLabel("Filter:"))
        controls_layout.addWidget(self.filter_combo)
        
        # Sort controls
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['Amount', 'Name', 'Saturation Index', 'Type'])
        self.sort_combo.currentTextChanged.connect(self.apply_sort)
        controls_layout.addWidget(QLabel("Sort by:"))
        controls_layout.addWidget(self.sort_combo)
        
        # Export button
        self.export_btn = QPushButton("Export")
        self.export_btn.clicked.connect(self.export_data)
        controls_layout.addWidget(self.export_btn)
        
        controls_layout.addStretch()
        layout.addLayout(controls_layout)
        
        # Create table
        self.create_precipitation_table()
        layout.addWidget(self.precipitation_table)
        
        # Create summary section
        self.create_summary_section()
        layout.addWidget(self.summary_group)
        
        self.setLayout(layout)
        
    def create_precipitation_table(self):
        """Create the precipitation table."""
        self.precipitation_table = QTableWidget()
        self.precipitation_table.setColumnCount(8)
        self.precipitation_table.setHorizontalHeaderLabels([
            'Mineral', 'Amount (mol/L)', 'Saturation Index', 
            'IAP', 'Ksp', 'IAP/Ksp', 'Type', 'Status'
        ])
        
        # Set table properties
        self.precipitation_table.setAlternatingRowColors(True)
        self.precipitation_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.precipitation_table.setSortingEnabled(True)
        
        # Set column widths
        self.precipitation_table.setColumnWidth(0, 120)  # Mineral name
        self.precipitation_table.setColumnWidth(1, 100)  # Amount
        self.precipitation_table.setColumnWidth(2, 100)  # Saturation index
        self.precipitation_table.setColumnWidth(3, 100)  # IAP
        self.precipitation_table.setColumnWidth(4, 100)  # Ksp
        self.precipitation_table.setColumnWidth(5, 100)  # IAP/Ksp
        self.precipitation_table.setColumnWidth(6, 80)   # Type
        self.precipitation_table.setColumnWidth(7, 100)  # Status
        
        # Set styling
        self.precipitation_table.setStyleSheet("""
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
        
    def create_summary_section(self):
        """Create summary section."""
        self.summary_group = QGroupBox("Precipitation Summary")
        layout = QVBoxLayout()
        
        self.summary_text = QTextEdit()
        self.summary_text.setMaximumHeight(100)
        self.summary_text.setReadOnly(True)
        self.summary_text.setStyleSheet("""
            QTextEdit {
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 8px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.summary_text)
        
        self.summary_group.setLayout(layout)
        
    def update_results(self, results):
        """Update the precipitation table with new results."""
        if not results:
            self.clear_results()
            return
            
        # Calculate precipitation data
        precipitation_data = self.calculate_precipitation_data(results)
        
        # Populate table
        self.populate_precipitation_table(precipitation_data)
        
        # Update summary
        self.update_summary(precipitation_data)
        
    def calculate_precipitation_data(self, results):
        """Calculate precipitation data from results."""
        precipitation_data = {}
        
        # Get precipitation results from engine
        precipitation_results = results.get('precipitation_results', {})
        
        print(f"🔧 DEBUG: Processing precipitation results: {len(precipitation_results)} minerals")
        
        # Process precipitation results from engine
        for mineral_name, mineral_data in precipitation_results.items():
            print(f"🔧 DEBUG: Processing mineral: {mineral_name}")
            print(f"🔧 DEBUG: Mineral data: {mineral_data}")
            
            # Handle different data formats from different engines
            if isinstance(mineral_data, dict):
                # Engine provides detailed precipitation data
                saturation_index = mineral_data.get('saturation_index', 0.0)
                iap = mineral_data.get('iap', 0.0)
                ksp = mineral_data.get('ksp', 1e-8)
                
                # Handle different status formats from different engines
                engine_status = mineral_data.get('status', 'undersaturated')
                if engine_status in ['saturated', 'Saturated']:
                    status = 'Saturated'
                elif engine_status in ['undersaturated', 'Undersaturated', 'Under-saturated']:
                    status = 'Undersaturated'
                elif engine_status in ['near_saturation', 'Near Saturation']:
                    status = 'Near Saturation'
                else:
                    # Use our own status determination
                    status = self.determine_status(saturation_index, 0.0)
                
                log_ksp = mineral_data.get('logK_25C', -10.0)
                
                # Get estimated precipitation amount from engine (convert mg/L to mol/L)
                amount_mg_l = mineral_data.get('estimated_amount_mg_l', 0.0)
                # Convert mg/L to mol/L (approximate conversion)
                amount = amount_mg_l / 1000.0  # Rough conversion
                
            else:
                # Fallback for simple amount values
                amount = float(mineral_data) if isinstance(mineral_data, (int, float)) else 0.0
                saturation_index = 0.0
                iap = 0.0
                ksp = 1e-8
                status = 'Undersaturated'
                log_ksp = -10.0
                
            # Determine mineral type
            mineral_type = self.determine_mineral_type(mineral_name)
            
            # Calculate IAP/Ksp ratio
            iap_ksp_ratio = iap / ksp if ksp > 0 else 0.0
            
            # Calculate log values for better display
            log_iap = np.log10(iap) if iap > 0 else -999.0
            log_ksp = np.log10(ksp) if ksp > 0 else -999.0
            
            precipitation_data[mineral_name] = {
                'amount': amount,
                'saturation_index': saturation_index,
                'iap': iap,
                'ksp': ksp,
                'log_iap': log_iap,
                'log_ksp': log_ksp,
                'iap_ksp_ratio': iap_ksp_ratio,
                'type': mineral_type,
                'status': status
            }
            
        return precipitation_data
        
    def determine_mineral_type(self, mineral_name):
        """Determine the type of mineral."""
        if 'Ca' in mineral_name and 'CO3' in mineral_name:
            return 'Carbonate'
        elif 'Ca' in mineral_name and 'SO4' in mineral_name:
            return 'Sulfate'
        elif 'Fe' in mineral_name:
            return 'Iron'
        elif 'Al' in mineral_name:
            return 'Aluminum'
        elif 'Mg' in mineral_name:
            return 'Magnesium'
        elif 'Na' in mineral_name:
            return 'Sodium'
        elif 'K' in mineral_name:
            return 'Potassium'
        else:
            return 'Other'
            
    def calculate_saturation_index(self, mineral_name, free_ions, activity_coeffs):
        """Calculate saturation index for a mineral (deprecated - now using engine values)."""
        # This method is deprecated - we now use the saturation index calculated by the engine
        # Keeping for backward compatibility but it should not be used
        return 0.0
            
    def determine_status(self, saturation_index, amount):
        """Determine the precipitation status using Working engine logic."""
        # Use Working engine's status determination logic
        if amount > 0:
            return 'Precipitating'
        elif saturation_index > 0.1:
            return 'Saturated'
        elif saturation_index < -0.1:
            return 'Undersaturated'
        else:
            return 'Near Saturation'
            
    def get_log_ksp(self, mineral_name):
        """Get log Ksp for a mineral (deprecated - now using engine values)."""
        # This method is deprecated - we now use the log Ksp calculated by the engine
        # Keeping for backward compatibility but it should not be used
        return -10.0  # default placeholder
        
    def populate_precipitation_table(self, precipitation_data):
        """Populate the precipitation table with data."""
        # Clear existing data
        self.precipitation_table.setRowCount(0)
        
        if not precipitation_data:
            return
            
        # Convert to list for sorting
        data_list = []
        for mineral_name, data in precipitation_data.items():
            data_list.append((mineral_name, data))
            
        # Apply current filter and sort
        filtered_data = self.apply_current_filter(data_list)
        sorted_data = self.apply_current_sort(filtered_data)
        
        # Populate table
        self.precipitation_table.setRowCount(len(sorted_data))
        
        for row, (mineral_name, data) in enumerate(sorted_data):
            # Mineral name
            self.precipitation_table.setItem(row, 0, QTableWidgetItem(mineral_name))
            
            # Amount
            amount_item = QTableWidgetItem(f"{data['amount']:.2e}")
            amount_item.setData(Qt.UserRole, data['amount'])
            self.precipitation_table.setItem(row, 1, amount_item)
            
            # Saturation index
            si_item = QTableWidgetItem(f"{data['saturation_index']:.3f}")
            si_item.setData(Qt.UserRole, data['saturation_index'])
            self.precipitation_table.setItem(row, 2, si_item)
            
            # IAP
            iap_item = QTableWidgetItem(f"{data['iap']:.2e}")
            iap_item.setData(Qt.UserRole, data['iap'])
            self.precipitation_table.setItem(row, 3, iap_item)
            
            # Ksp
            ksp_item = QTableWidgetItem(f"{data['ksp']:.2e}")
            ksp_item.setData(Qt.UserRole, data['ksp'])
            self.precipitation_table.setItem(row, 4, ksp_item)
            
            # IAP/Ksp ratio
            iap_ksp_item = QTableWidgetItem(f"{data['iap_ksp_ratio']:.3f}")
            iap_ksp_item.setData(Qt.UserRole, data['iap_ksp_ratio'])
            self.precipitation_table.setItem(row, 5, iap_ksp_item)
            
            # Type
            self.precipitation_table.setItem(row, 6, QTableWidgetItem(data['type']))
            
            # Status
            status_item = QTableWidgetItem(data['status'])
            if data['status'] == 'Saturated':
                status_item.setBackground(QColor(255, 200, 200))  # Light red
                status_item.setForeground(QColor(139, 0, 0))      # Dark red text
            elif data['status'] == 'Near Saturation':
                status_item.setBackground(QColor(255, 255, 200))  # Light yellow
                status_item.setForeground(QColor(184, 134, 11))   # Dark goldenrod text
            elif data['status'] == 'Undersaturated':
                status_item.setBackground(QColor(200, 255, 200))  # Light green
                status_item.setForeground(QColor(0, 100, 0))      # Dark green text
            elif data['status'] == 'Precipitating':
                status_item.setBackground(QColor(255, 150, 150))  # Light red
                status_item.setForeground(QColor(139, 0, 0))      # Dark red text
            self.precipitation_table.setItem(row, 7, status_item)
            
    def update_summary(self, precipitation_data):
        """Update the precipitation summary."""
        if not precipitation_data:
            self.summary_text.clear()
            return
            
        lines = []
        lines.append("=== PRECIPITATION SUMMARY ===")
        lines.append("")
        
        # Count by status
        status_counts = {}
        type_counts = {}
        total_amount = 0
        saturated_minerals = []
        undersaturated_minerals = []
        
        for mineral_name, data in precipitation_data.items():
            status = data['status']
            mineral_type = data['type']
            amount = data['amount']
            si = data['saturation_index']
            
            status_counts[status] = status_counts.get(status, 0) + 1
            type_counts[mineral_type] = type_counts.get(mineral_type, 0) + 1
            total_amount += amount
            
            if status == 'Saturated':
                saturated_minerals.append((mineral_name, si))
            elif status == 'Undersaturated':
                undersaturated_minerals.append((mineral_name, si))
            
        lines.append(f"Total Minerals: {len(precipitation_data)}")
        lines.append(f"Total Precipitation: {total_amount:.2e} mol/L")
        lines.append("")
        
        lines.append("By Status:")
        for status, count in sorted(status_counts.items()):
            lines.append(f"  {status}: {count}")
        lines.append("")
        
        lines.append("By Type:")
        for mineral_type, count in sorted(type_counts.items()):
            lines.append(f"  {mineral_type}: {count}")
        lines.append("")
        
        if saturated_minerals:
            lines.append("Saturated Minerals (SI > 0.1):")
            for mineral, si in sorted(saturated_minerals, key=lambda x: x[1], reverse=True):
                lines.append(f"  {mineral}: SI = {si:.3f}")
            lines.append("")
            
        if undersaturated_minerals:
            lines.append("Most Undersaturated Minerals (SI < -0.1):")
            for mineral, si in sorted(undersaturated_minerals, key=lambda x: x[1])[:5]:
                lines.append(f"  {mineral}: SI = {si:.3f}")
            
        self.summary_text.setPlainText("\n".join(lines))
        
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Minerals':
            return data_list
        elif filter_text == 'Precipitating Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Precipitating']
        elif filter_text == 'Saturated Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Saturated']
        elif filter_text == 'Near Saturation':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Near Saturation']
        elif filter_text == 'Undersaturated Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Undersaturated']
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'Amount':
            return sorted(data_list, key=lambda x: x[1]['amount'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Saturation Index':
            return sorted(data_list, key=lambda x: x[1]['saturation_index'], reverse=True)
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
        """Export precipitation data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the precipitation table and summary."""
        self.precipitation_table.setRowCount(0)
        self.summary_text.clear() 


 
            for mineral, si in sorted(undersaturated_minerals, key=lambda x: x[1])[:5]:
                lines.append(f"  {mineral}: SI = {si:.3f}")
            
        self.summary_text.setPlainText("\n".join(lines))
        
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Minerals':
            return data_list
        elif filter_text == 'Precipitating Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Precipitating']
        elif filter_text == 'Saturated Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Saturated']
        elif filter_text == 'Near Saturation':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Near Saturation']
        elif filter_text == 'Undersaturated Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Undersaturated']
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'Amount':
            return sorted(data_list, key=lambda x: x[1]['amount'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Saturation Index':
            return sorted(data_list, key=lambda x: x[1]['saturation_index'], reverse=True)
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
        """Export precipitation data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the precipitation table and summary."""
        self.precipitation_table.setRowCount(0)
        self.summary_text.clear() 


 
            for mineral, si in sorted(undersaturated_minerals, key=lambda x: x[1])[:5]:
                lines.append(f"  {mineral}: SI = {si:.3f}")
            
        self.summary_text.setPlainText("\n".join(lines))
        
    def apply_current_filter(self, data_list):
        """Apply the current filter to the data."""
        filter_text = self.filter_combo.currentText()
        
        if filter_text == 'All Minerals':
            return data_list
        elif filter_text == 'Precipitating Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Precipitating']
        elif filter_text == 'Saturated Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Saturated']
        elif filter_text == 'Near Saturation':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Near Saturation']
        elif filter_text == 'Undersaturated Only':
            return [(name, data) for name, data in data_list 
                   if data['status'] == 'Undersaturated']
        else:
            return data_list
            
    def apply_current_sort(self, data_list):
        """Apply the current sort to the data."""
        sort_text = self.sort_combo.currentText()
        
        if sort_text == 'Amount':
            return sorted(data_list, key=lambda x: x[1]['amount'], reverse=True)
        elif sort_text == 'Name':
            return sorted(data_list, key=lambda x: x[0])
        elif sort_text == 'Saturation Index':
            return sorted(data_list, key=lambda x: x[1]['saturation_index'], reverse=True)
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
        """Export precipitation data to CSV."""
        # TODO: Implement CSV export
        QMessageBox.information(self, "Export", "Export functionality will be implemented soon.")
        
    def clear_results(self):
        """Clear the precipitation table and summary."""
        self.precipitation_table.setRowCount(0)
        self.summary_text.clear() 


 