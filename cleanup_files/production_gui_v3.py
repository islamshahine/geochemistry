#!/usr/bin/env python3
"""
Production GUI for Engine V3 - Advanced Optimization Features
A comprehensive GUI application for geochemical calculations with real-time monitoring.
"""

import sys
import os
import time
import threading
import json
from pathlib import Path
from typing import Dict, Any, Optional, List

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Try to import PySide6
try:
    from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                   QHBoxLayout, QGridLayout, QTabWidget, QLabel, 
                                   QPushButton, QTextEdit, QLineEdit, QSpinBox, 
                                   QDoubleSpinBox, QCheckBox, QGroupBox, QProgressBar,
                                   QTableWidget, QTableWidgetItem, QComboBox, QSlider,
                                   QSplitter, QFrame, QMessageBox, QFileDialog)
    from PySide6.QtCore import Qt, QTimer, Signal, QThread, pyqtSignal
    from PySide6.QtGui import QFont, QPalette, QColor, QIcon
    PYSIDE6_AVAILABLE = True
except ImportError:
    PYSIDE6_AVAILABLE = False
    print("PySide6 not available, using console interface")

from engine_v3 import EnhancedGeochemicalEngineV3

if PYSIDE6_AVAILABLE:
    class CalculationWorker(QThread):
        """Worker thread for calculations."""
        calculation_complete = pyqtSignal(dict)
        progress_update = pyqtSignal(int)
        
        def __init__(self, engine, input_data, calc_type):
            super().__init__()
            self.engine = engine
            self.input_data = input_data
            self.calc_type = calc_type
        
        def run(self):
            """Run calculation in background thread."""
            try:
                start_time = time.time()
                
                if self.calc_type == "speciation_optimized":
                    result = self.engine.calculate_speciation_only_optimized(
                        self.input_data['totals'],
                        self.input_data['pH'],
                        self.input_data['temperature_c'],
                        self.input_data['activity_model']
                    )
                elif self.calc_type == "complete_optimized":
                    result = self.engine.solve_complete_system_optimized(self.input_data)
                elif self.calc_type == "precipitation_optimized":
                    result = self.engine.calculate_precipitation_only_optimized(
                        self.input_data['free_concentrations'],
                        self.input_data['activity_coefficients'],
                        self.input_data['temperature_c']
                    )
                else:
                    result = self.engine.calculate_speciation_only(
                        self.input_data['totals'],
                        self.input_data['pH'],
                        self.input_data['temperature_c'],
                        self.input_data['activity_model']
                    )
                
                execution_time = time.time() - start_time
                result['execution_time'] = execution_time
                result['calculation_type'] = self.calc_type
                
                self.calculation_complete.emit(result)
                
            except Exception as e:
                self.calculation_complete.emit({'error': str(e), 'calculation_type': self.calc_type})

    class EngineV3ProductionGUI(QMainWindow):
        """Production GUI for Engine V3."""
        
        def __init__(self):
            super().__init__()
            self.engine = EnhancedGeochemicalEngineV3()
            self.worker_thread = None
            self.calculation_history = []
            self.init_ui()
            self.setup_timers()
        
        def init_ui(self):
            """Initialize the user interface."""
            self.setWindowTitle("Engine V3 - Production Interface")
            self.setGeometry(100, 100, 1400, 900)
            
            # Set dark theme
            self.set_dark_theme()
            
            # Create central widget
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            
            # Create main layout
            main_layout = QHBoxLayout(central_widget)
            
            # Create splitter for left and right panels
            splitter = QSplitter(Qt.Horizontal)
            main_layout.addWidget(splitter)
            
            # Left panel - Input and controls
            left_panel = self.create_left_panel()
            splitter.addWidget(left_panel)
            
            # Right panel - Results and monitoring
            right_panel = self.create_right_panel()
            splitter.addWidget(right_panel)
            
            # Set splitter proportions
            splitter.setSizes([600, 800])
        
        def set_dark_theme(self):
            """Apply dark theme."""
            palette = QPalette()
            palette.setColor(QPalette.Window, QColor(53, 53, 53))
            palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
            palette.setColor(QPalette.Base, QColor(25, 25, 25))
            palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
            palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
            palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
            palette.setColor(QPalette.Text, QColor(255, 255, 255))
            palette.setColor(QPalette.Button, QColor(53, 53, 53))
            palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
            palette.setColor(QPalette.BrightText, QColor(255, 0, 0))
            palette.setColor(QPalette.Link, QColor(42, 130, 218))
            palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
            palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
            
            self.setPalette(palette)
        
        def create_left_panel(self):
            """Create the left panel with input controls."""
            panel = QWidget()
            layout = QVBoxLayout(panel)
            
            # Title
            title = QLabel("Engine V3 - Input Parameters")
            title.setFont(QFont("Arial", 14, QFont.Bold))
            title.setAlignment(Qt.AlignCenter)
            layout.addWidget(title)
            
            # Input parameters group
            input_group = QGroupBox("Chemical Composition")
            input_layout = QGridLayout(input_group)
            
            # Species inputs
            self.species_inputs = {}
            species_list = [
                'Ca++', 'Mg++', 'Na+', 'K+', 'Fe++', 'Al+++',
                'Cl-', 'SO4--', 'HCO3-', 'CO3--', 'OH-', 'NO3-'
            ]
            
            for i, species in enumerate(species_list):
                label = QLabel(f"{species} (mg/L):")
                spinbox = QDoubleSpinBox()
                spinbox.setRange(0, 10000)
                spinbox.setValue(100 if i < 6 else 200)
                spinbox.setSuffix(" mg/L")
                self.species_inputs[species] = spinbox
                input_layout.addWidget(label, i // 3, (i % 3) * 2)
                input_layout.addWidget(spinbox, i // 3, (i % 3) * 2 + 1)
            
            layout.addWidget(input_group)
            
            # Physical parameters group
            phys_group = QGroupBox("Physical Parameters")
            phys_layout = QGridLayout(phys_group)
            
            # pH
            phys_layout.addWidget(QLabel("pH:"), 0, 0)
            self.ph_input = QDoubleSpinBox()
            self.ph_input.setRange(0, 14)
            self.ph_input.setValue(7.5)
            self.ph_input.setDecimals(2)
            phys_layout.addWidget(self.ph_input, 0, 1)
            
            # Temperature
            phys_layout.addWidget(QLabel("Temperature (°C):"), 0, 2)
            self.temp_input = QDoubleSpinBox()
            self.temp_input.setRange(-50, 150)
            self.temp_input.setValue(25.0)
            self.temp_input.setDecimals(1)
            phys_layout.addWidget(self.temp_input, 0, 3)
            
            # Activity model
            phys_layout.addWidget(QLabel("Activity Model:"), 1, 0)
            self.activity_model = QComboBox()
            self.activity_model.addItems(['davies', 'debye-huckel', 'bromley'])
            phys_layout.addWidget(self.activity_model, 1, 1)
            
            layout.addWidget(phys_group)
            
            # Calculation options group
            calc_group = QGroupBox("Calculation Options")
            calc_layout = QVBoxLayout(calc_group)
            
            # Calculation type
            calc_layout.addWidget(QLabel("Calculation Type:"))
            self.calc_type = QComboBox()
            self.calc_type.addItems([
                "Speciation (Optimized)",
                "Complete System (Optimized)", 
                "Precipitation (Optimized)",
                "Speciation (Regular)"
            ])
            calc_layout.addWidget(self.calc_type)
            
            # Optimization settings
            self.enable_optimization = QCheckBox("Enable Optimization")
            self.enable_optimization.setChecked(True)
            calc_layout.addWidget(self.enable_optimization)
            
            self.enable_caching = QCheckBox("Enable Caching")
            self.enable_caching.setChecked(True)
            calc_layout.addWidget(self.enable_caching)
            
            layout.addWidget(calc_group)
            
            # Action buttons
            actions_group = QGroupBox("Actions")
            actions_layout = QVBoxLayout(actions_group)
            
            self.calculate_btn = QPushButton("Run Calculation")
            self.calculate_btn.clicked.connect(self.run_calculation)
            actions_layout.addWidget(self.calculate_btn)
            
            self.clear_cache_btn = QPushButton("Clear Cache")
            self.clear_cache_btn.clicked.connect(self.clear_cache)
            actions_layout.addWidget(self.clear_cache_btn)
            
            self.save_results_btn = QPushButton("Save Results")
            self.save_results_btn.clicked.connect(self.save_results)
            actions_layout.addWidget(self.save_results_btn)
            
            self.load_input_btn = QPushButton("Load Input")
            self.load_input_btn.clicked.connect(self.load_input)
            actions_layout.addWidget(self.load_input_btn)
            
            layout.addWidget(actions_group)
            
            # Progress bar
            self.progress_bar = QProgressBar()
            self.progress_bar.setVisible(False)
            layout.addWidget(self.progress_bar)
            
            layout.addStretch()
            return panel
        
        def create_right_panel(self):
            """Create the right panel with results and monitoring."""
            panel = QWidget()
            layout = QVBoxLayout(panel)
            
            # Create tab widget
            self.tab_widget = QTabWidget()
            layout.addWidget(self.tab_widget)
            
            # Create tabs
            self.create_results_tab()
            self.create_monitoring_tab()
            self.create_history_tab()
            self.create_analytics_tab()
        
        def create_results_tab(self):
            """Create the results display tab."""
            tab = QWidget()
            layout = QVBoxLayout(tab)
            
            # Results title
            title = QLabel("Calculation Results")
            title.setFont(QFont("Arial", 12, QFont.Bold))
            layout.addWidget(title)
            
            # Results text area
            self.results_text = QTextEdit()
            self.results_text.setReadOnly(True)
            layout.addWidget(self.results_text)
            
            self.tab_widget.addTab(tab, "Results")
        
        def create_monitoring_tab(self):
            """Create the monitoring tab."""
            tab = QWidget()
            layout = QVBoxLayout(tab)
            
            # Performance metrics
            metrics_group = QGroupBox("Performance Metrics")
            metrics_layout = QGridLayout(metrics_group)
            
            self.metrics_labels = {}
            metrics = self.engine.get_optimization_metrics()
            
            row = 0
            for category, data in metrics.items():
                if isinstance(data, dict):
                    for key, value in data.items():
                        label = QLabel(f"{key.replace('_', ' ').title()}:")
                        value_label = QLabel(str(value))
                        value_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
                        metrics_layout.addWidget(label, row, 0)
                        metrics_layout.addWidget(value_label, row, 1)
                        self.metrics_labels[f"{category}_{key}"] = value_label
                        row += 1
            
            layout.addWidget(metrics_group)
            
            # Cache statistics
            cache_group = QGroupBox("Cache Statistics")
            cache_layout = QGridLayout(cache_group)
            
            self.cache_labels = {}
            cache_stats = metrics['cache_stats']
            
            for i, (key, value) in enumerate(cache_stats.items()):
                label = QLabel(f"{key.replace('_', ' ').title()}:")
                value_label = QLabel(str(value))
                value_label.setStyleSheet("color: #2196F3; font-weight: bold;")
                cache_layout.addWidget(label, i, 0)
                cache_layout.addWidget(value_label, i, 1)
                self.cache_labels[key] = value_label
            
            layout.addWidget(cache_group)
            
            self.tab_widget.addTab(tab, "Monitoring")
        
        def create_history_tab(self):
            """Create the calculation history tab."""
            tab = QWidget()
            layout = QVBoxLayout(tab)
            
            # History table
            self.history_table = QTableWidget()
            self.history_table.setColumnCount(5)
            self.history_table.setHorizontalHeaderLabels([
                "Time", "Type", "Duration (s)", "Status", "Details"
            ])
            layout.addWidget(self.history_table)
            
            self.tab_widget.addTab(tab, "History")
        
        def create_analytics_tab(self):
            """Create the analytics tab."""
            tab = QWidget()
            layout = QVBoxLayout(tab)
            
            # Analytics content
            analytics_text = QTextEdit()
            analytics_text.setReadOnly(True)
            analytics_text.setHtml("""
            <h2>Performance Analytics</h2>
            <p>This tab will show detailed performance analytics including:</p>
            <ul>
                <li>Calculation time trends</li>
                <li>Cache efficiency analysis</li>
                <li>Solver performance comparison</li>
                <li>Memory usage statistics</li>
            </ul>
            <p>Analytics will be populated as calculations are performed.</p>
            """)
            layout.addWidget(analytics_text)
            
            self.tab_widget.addTab(tab, "Analytics")
        
        def setup_timers(self):
            """Setup timers for real-time updates."""
            self.metrics_timer = QTimer()
            self.metrics_timer.timeout.connect(self.update_metrics)
            self.metrics_timer.start(2000)  # Update every 2 seconds
        
        def update_metrics(self):
            """Update monitoring metrics."""
            try:
                metrics = self.engine.get_optimization_metrics()
                
                # Update cache statistics
                cache_stats = metrics['cache_stats']
                for key, label in self.cache_labels.items():
                    if key in cache_stats:
                        label.setText(str(cache_stats[key]))
                        
            except Exception as e:
                print(f"Metrics update error: {e}")
        
        def run_calculation(self):
            """Run a calculation."""
            if self.worker_thread and self.worker_thread.isRunning():
                return
            
            # Get input data
            totals = {}
            for species, spinbox in self.species_inputs.items():
                if spinbox.value() > 0:
                    totals[species] = spinbox.value()
            
            if not totals:
                QMessageBox.warning(self, "Warning", "Please enter at least one species concentration.")
                return
            
            input_data = {
                'totals': totals,
                'pH': self.ph_input.value(),
                'temperature_c': self.temp_input.value(),
                'activity_model': self.activity_model.currentText()
            }
            
            # Get calculation type
            calc_type_map = {
                "Speciation (Optimized)": "speciation_optimized",
                "Complete System (Optimized)": "complete_optimized",
                "Precipitation (Optimized)": "precipitation_optimized",
                "Speciation (Regular)": "speciation"
            }
            calc_type = calc_type_map[self.calc_type.currentText()]
            
            # Show progress
            self.progress_bar.setVisible(True)
            self.progress_bar.setRange(0, 0)
            
            # Disable button
            self.calculate_btn.setEnabled(False)
            
            # Start worker thread
            self.worker_thread = CalculationWorker(self.engine, input_data, calc_type)
            self.worker_thread.calculation_complete.connect(self.on_calculation_complete)
            self.worker_thread.start()
        
        def on_calculation_complete(self, result):
            """Handle calculation completion."""
            # Hide progress
            self.progress_bar.setVisible(False)
            
            # Enable button
            self.calculate_btn.setEnabled(True)
            
            # Display results
            if 'error' in result:
                self.results_text.append(f"❌ Error: {result['error']}")
                self.add_to_history(result['calculation_type'], 0, "Failed", result['error'])
            else:
                execution_time = result.get('execution_time', 0)
                self.results_text.append(f"✅ {result['calculation_type']} completed in {execution_time:.3f}s")
                
                # Show detailed results
                self.display_detailed_results(result)
                
                # Add to history
                self.add_to_history(result['calculation_type'], execution_time, "Success", "Completed successfully")
                
                # Store in history
                self.calculation_history.append({
                    'timestamp': time.time(),
                    'type': result['calculation_type'],
                    'duration': execution_time,
                    'result': result
                })
        
        def display_detailed_results(self, result):
            """Display detailed calculation results."""
            details = f"""
            <h3>Calculation Results</h3>
            <p><strong>Type:</strong> {result.get('calculation_type', 'Unknown')}</p>
            <p><strong>Duration:</strong> {result.get('execution_time', 0):.3f}s</p>
            """
            
            if 'free_concentrations' in result:
                free_conc = result['free_concentrations']
                details += f"<p><strong>Free Species:</strong> {len(free_conc)}</p>"
                for species, conc in list(free_conc.items())[:5]:  # Show first 5
                    details += f"<p>&nbsp;&nbsp;{species}: {conc:.2e}</p>"
            
            if 'complex_concentrations' in result:
                complexes = result['complex_concentrations']
                details += f"<p><strong>Complexes:</strong> {len(complexes)}</p>"
            
            if 'ionic_strength' in result:
                details += f"<p><strong>Ionic Strength:</strong> {result['ionic_strength']:.3f}</p>"
            
            self.results_text.append(details)
        
        def add_to_history(self, calc_type, duration, status, details):
            """Add calculation to history table."""
            row = self.history_table.rowCount()
            self.history_table.insertRow(row)
            
            timestamp = time.strftime("%H:%M:%S")
            self.history_table.setItem(row, 0, QTableWidgetItem(timestamp))
            self.history_table.setItem(row, 1, QTableWidgetItem(calc_type))
            self.history_table.setItem(row, 2, QTableWidgetItem(f"{duration:.3f}"))
            self.history_table.setItem(row, 3, QTableWidgetItem(status))
            self.history_table.setItem(row, 4, QTableWidgetItem(details))
        
        def clear_cache(self):
            """Clear optimization cache."""
            self.engine.clear_optimization_cache()
            self.results_text.append("Cache cleared.")
            self.update_metrics()
        
        def save_results(self):
            """Save current results to file."""
            if not self.calculation_history:
                QMessageBox.warning(self, "Warning", "No results to save.")
                return
            
            filename, _ = QFileDialog.getSaveFileName(
                self, "Save Results", "", "JSON Files (*.json);;Text Files (*.txt)"
            )
            
            if filename:
                try:
                    with open(filename, 'w') as f:
                        json.dump(self.calculation_history, f, indent=2)
                    self.results_text.append(f"Results saved to {filename}")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to save results: {e}")
        
        def load_input(self):
            """Load input parameters from file."""
            filename, _ = QFileDialog.getOpenFileName(
                self, "Load Input", "", "JSON Files (*.json)"
            )
            
            if filename:
                try:
                    with open(filename, 'r') as f:
                        data = json.load(f)
                    
                    # Load species concentrations
                    if 'totals' in data:
                        for species, value in data['totals'].items():
                            if species in self.species_inputs:
                                self.species_inputs[species].setValue(value)
                    
                    # Load other parameters
                    if 'pH' in data:
                        self.ph_input.setValue(data['pH'])
                    if 'temperature_c' in data:
                        self.temp_input.setValue(data['temperature_c'])
                    if 'activity_model' in data:
                        index = self.activity_model.findText(data['activity_model'])
                        if index >= 0:
                            self.activity_model.setCurrentIndex(index)
                    
                    self.results_text.append(f"Input loaded from {filename}")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to load input: {e}")

def console_interface():
    """Console interface when PySide6 is not available."""
    print("🚀 Engine V3 Production Console Interface")
    print("=" * 50)
    
    engine = EnhancedGeochemicalEngineV3()
    
    while True:
        print("\nOptions:")
        print("1. Run Speciation Calculation")
        print("2. Run Complete System Calculation")
        print("3. Show Performance Metrics")
        print("4. Clear Cache")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ")
        
        if choice == "1":
            # Get input parameters
            totals = {}
            species_list = ['Ca++', 'Mg++', 'Na+', 'Cl-', 'SO4--']
            
            print("\nEnter concentrations (mg/L):")
            for species in species_list:
                try:
                    value = float(input(f"{species}: "))
                    if value > 0:
                        totals[species] = value
                except ValueError:
                    continue
            
            pH = float(input("pH: ") or "7.5")
            temp = float(input("Temperature (°C): ") or "25.0")
            
            # Run calculation
            print("\nRunning calculation...")
            start_time = time.time()
            result = engine.calculate_speciation_only_optimized(totals, pH, temp)
            duration = time.time() - start_time
            
            print(f"✅ Completed in {duration:.3f}s")
            print(f"Free species: {len(result.get('free_concentrations', {}))}")
            print(f"Complexes: {len(result.get('complex_concentrations', {}))}")
            
        elif choice == "2":
            print("Complete system calculation not implemented in console mode.")
            
        elif choice == "3":
            metrics = engine.get_optimization_metrics()
            print("\nPerformance Metrics:")
            for category, data in metrics.items():
                print(f"\n{category}:")
                if isinstance(data, dict):
                    for key, value in data.items():
                        print(f"  {key}: {value}")
            
        elif choice == "4":
            engine.clear_optimization_cache()
            print("Cache cleared.")
            
        elif choice == "5":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

def main():
    """Main application entry point."""
    if PYSIDE6_AVAILABLE:
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        window = EngineV3ProductionGUI()
        window.show()
        
        sys.exit(app.exec())
    else:
        console_interface()

if __name__ == "__main__":
    main() 