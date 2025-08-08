#!/usr/bin/env python3
"""
Results Tab
==========

Main results tab containing sub-tabs for:
- Summary
- Complexes
- Precipitation
- Weak Acid Speciation
- Future features
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from .summary_tab import SummaryTab
from .complexes_tab import ComplexesTab
from .precipitation_tab import PrecipitationTab
from .weak_acid_speciation_tab import WeakAcidSpeciationTab
from .weak_acid_plotting_tab import WeakAcidPlottingTab
from .free_ions_tab import FreeIonsTab
from .conductivity_tab import ConductivityTab


class ResultsTab(QWidget):
    """Results tab with sub-tabs for different result types."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the results tab UI."""
        layout = QVBoxLayout()
        
        # Create tab widget for sub-tabs
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        
        # Create sub-tabs
        self.summary_tab = SummaryTab()
        self.free_ions_tab = FreeIonsTab()
        self.complexes_tab = ComplexesTab()
        self.precipitation_tab = PrecipitationTab()
        self.weak_acid_speciation_tab = WeakAcidSpeciationTab()
        self.weak_acid_plotting_tab = WeakAcidPlottingTab()
        self.conductivity_tab = ConductivityTab()
        
        # Add sub-tabs to tab widget
        self.tab_widget.addTab(self.summary_tab, "Summary")
        self.tab_widget.addTab(self.free_ions_tab, "Free Ions")
        self.tab_widget.addTab(self.complexes_tab, "Complexes")
        self.tab_widget.addTab(self.precipitation_tab, "Precipitation")
        self.tab_widget.addTab(self.weak_acid_speciation_tab, "Weak Acid Speciation")
        self.tab_widget.addTab(self.weak_acid_plotting_tab, "Weak Acid Plotting")
        self.tab_widget.addTab(self.conductivity_tab, "Conductivity")
        
        # Add placeholder for future tabs
        self.future_tab = QWidget()
        future_layout = QVBoxLayout()
        future_label = QLabel("Future features will be added here...")
        future_label.setAlignment(Qt.AlignCenter)
        future_label.setStyleSheet("color: #888888; font-style: italic; font-size: 16px;")
        future_layout.addWidget(future_label)
        self.future_tab.setLayout(future_layout)
        self.tab_widget.addTab(self.future_tab, "Future")
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)
        
    def update_results(self, results):
        """Update all sub-tabs with new results."""
        self.summary_tab.update_results(results)
        self.free_ions_tab.update_results(results)
        self.complexes_tab.update_results(results)
        self.precipitation_tab.update_results(results)
        self.weak_acid_speciation_tab.update_results(results)
        self.weak_acid_plotting_tab.update_results(results)
        self.conductivity_tab.update_results(results)
        
    def clear_results(self):
        """Clear all sub-tabs."""
        self.summary_tab.clear_results()
        self.free_ions_tab.clear_results()
        self.complexes_tab.clear_results()
        self.precipitation_tab.clear_results()
        self.weak_acid_speciation_tab.clear_results()
        self.weak_acid_plotting_tab.clear_results()
        self.conductivity_tab.clear_results() 