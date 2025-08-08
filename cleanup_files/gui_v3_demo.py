#!/usr/bin/env python3
"""
Engine V3 GUI Demo - Advanced Optimization Features
"""

import sys
import os
import time
import threading
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    from PySide6.QtWidgets import *
    from PySide6.QtCore import Qt, QTimer, Signal, QThread, pyqtSignal
    from PySide6.QtGui import QFont, QPalette, QColor
    PYSIDE6_AVAILABLE = True
except ImportError:
    PYSIDE6_AVAILABLE = False
    print("PySide6 not available, using console demo")

from engine_v3 import EnhancedGeochemicalEngineV3

if PYSIDE6_AVAILABLE:
    class OptimizationWorker(QThread):
        """Worker thread for optimization calculations."""
        calculation_complete = pyqtSignal(dict)
    
    def __init__(self, engine, input_data, calc_type):
        super().__init__()
        self.engine = engine
        self.input_data = input_data
        self.calc_type = calc_type
    
    def run(self):
        """Run the calculation in background thread."""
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
            else:
                result = self.engine.calculate_speciation_only(
                    self.input_data['totals'],
                    self.input_data['pH'],
                    self.input_data['temperature_c'],
                    self.input_data['activity_model']
                )
            
            execution_time = time.time() - start_time
            result['execution_time'] = execution_time
            
            self.calculation_complete.emit(result)
            
        except Exception as e:
            self.calculation_complete.emit({'error': str(e)})

if PYSIDE6_AVAILABLE:
    class EngineV3DemoGUI(QMainWindow):
        """Main GUI application for Engine V3 demo."""
    
    def __init__(self):
        super().__init__()
        self.engine = EnhancedGeochemicalEngineV3()
        self.worker_thread = None
        self.init_ui()
        self.setup_timers()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Engine V3 - Advanced Optimization Demo")
        self.setGeometry(100, 100, 1000, 700)
        
        # Set dark theme
        self.set_dark_theme()
        
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.create_overview_tab()
        self.create_calculation_tab()
        self.create_optimization_tab()
    
    def set_dark_theme(self):
        """Apply dark theme to the application."""
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(53, 53, 53))
        palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
        palette.setColor(QPalette.Base, QColor(25, 25, 25))
        palette.setColor(QPalette.Text, QColor(255, 255, 255))
        palette.setColor(QPalette.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        
        self.setPalette(palette)
    
    def create_overview_tab(self):
        """Create the overview tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Title
        title = QLabel("Engine V3 - Advanced Optimization Demo")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Engine status
        status_group = QGroupBox("Engine Status")
        status_layout = QGridLayout(status_group)
        
        self.status_labels = {}
        status_info = self.engine.get_engine_status()
        
        row = 0
        for key, value in status_info.items():
            if key not in ['database_info', 'config', 'solver_stats', 'optimization_metrics']:
                label = QLabel(f"{key.replace('_', ' ').title()}:")
                value_label = QLabel(str(value))
                value_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
                status_layout.addWidget(label, row, 0)
                status_layout.addWidget(value_label, row, 1)
                self.status_labels[key] = value_label
                row += 1
        
        layout.addWidget(status_group)
        
        # Quick actions
        actions_group = QGroupBox("Quick Actions")
        actions_layout = QHBoxLayout(actions_group)
        
        refresh_btn = QPushButton("Refresh Status")
        refresh_btn.clicked.connect(self.refresh_status)
        actions_layout.addWidget(refresh_btn)
        
        clear_cache_btn = QPushButton("Clear Cache")
        clear_cache_btn.clicked.connect(self.clear_cache)
        actions_layout.addWidget(clear_cache_btn)
        
        test_btn = QPushButton("Run Quick Test")
        test_btn.clicked.connect(self.run_quick_test)
        actions_layout.addWidget(test_btn)
        
        layout.addWidget(actions_group)
        
        # Results display
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setMaximumHeight(200)
        layout.addWidget(QLabel("Results:"))
        layout.addWidget(self.results_text)
        
        self.tab_widget.addTab(tab, "Overview")
    
    def create_calculation_tab(self):
        """Create the calculation tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Input parameters
        input_group = QGroupBox("Input Parameters")
        input_layout = QGridLayout(input_group)
        
        # Species inputs
        self.species_inputs = {}
        species_list = ['Ca++', 'Mg++', 'Na+', 'Cl-', 'SO4--', 'HCO3-']
        
        for i, species in enumerate(species_list):
            label = QLabel(f"{species} (mg/L):")
            spinbox = QDoubleSpinBox()
            spinbox.setRange(0, 10000)
            spinbox.setValue(100 if i < 3 else 200)
            spinbox.setSuffix(" mg/L")
            self.species_inputs[species] = spinbox
            input_layout.addWidget(label, i // 3, (i % 3) * 2)
            input_layout.addWidget(spinbox, i // 3, (i % 3) * 2 + 1)
        
        # Other parameters
        row = 2
        input_layout.addWidget(QLabel("pH:"), row, 0)
        self.ph_input = QDoubleSpinBox()
        self.ph_input.setRange(0, 14)
        self.ph_input.setValue(7.5)
        self.ph_input.setDecimals(2)
        input_layout.addWidget(self.ph_input, row, 1)
        
        input_layout.addWidget(QLabel("Temperature (°C):"), row, 2)
        self.temp_input = QDoubleSpinBox()
        self.temp_input.setRange(-50, 150)
        self.temp_input.setValue(25.0)
        self.temp_input.setDecimals(1)
        input_layout.addWidget(self.temp_input, row, 3)
        
        layout.addWidget(input_group)
        
        # Calculation buttons
        calc_group = QGroupBox("Calculations")
        calc_layout = QHBoxLayout(calc_group)
        
        self.speciation_btn = QPushButton("Speciation (Regular)")
        self.speciation_btn.clicked.connect(lambda: self.run_calculation("speciation"))
        calc_layout.addWidget(self.speciation_btn)
        
        self.speciation_opt_btn = QPushButton("Speciation (Optimized)")
        self.speciation_opt_btn.clicked.connect(lambda: self.run_calculation("speciation_optimized"))
        calc_layout.addWidget(self.speciation_opt_btn)
        
        self.complete_btn = QPushButton("Complete System (Optimized)")
        self.complete_btn.clicked.connect(lambda: self.run_calculation("complete_optimized"))
        calc_layout.addWidget(self.complete_btn)
        
        layout.addWidget(calc_group)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Results
        self.calc_results = QTextEdit()
        self.calc_results.setReadOnly(True)
        layout.addWidget(QLabel("Calculation Results:"))
        layout.addWidget(self.calc_results)
        
        self.tab_widget.addTab(tab, "Calculations")
    
    def create_optimization_tab(self):
        """Create the optimization monitoring tab."""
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
        
        self.tab_widget.addTab(tab, "Optimization")
    
    def setup_timers(self):
        """Setup timers for real-time updates."""
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(2000)  # Update every 2 seconds
        
        self.metrics_timer = QTimer()
        self.metrics_timer.timeout.connect(self.update_metrics)
        self.metrics_timer.start(3000)  # Update every 3 seconds
    
    def update_status(self):
        """Update engine status display."""
        try:
            status = self.engine.get_engine_status()
            for key, label in self.status_labels.items():
                if key in status:
                    label.setText(str(status[key]))
        except Exception as e:
            print(f"Status update error: {e}")
    
    def update_metrics(self):
        """Update optimization metrics display."""
        try:
            metrics = self.engine.get_optimization_metrics()
            
            # Update cache statistics
            cache_stats = metrics['cache_stats']
            for key, label in self.cache_labels.items():
                if key in cache_stats:
                    label.setText(str(cache_stats[key]))
                    
        except Exception as e:
            print(f"Metrics update error: {e}")
    
    def refresh_status(self):
        """Refresh engine status."""
        self.update_status()
        self.results_text.append("Status refreshed.")
    
    def clear_cache(self):
        """Clear optimization cache."""
        self.engine.clear_optimization_cache()
        self.results_text.append("Cache cleared.")
        self.update_metrics()
    
    def run_quick_test(self):
        """Run a quick test calculation."""
        try:
            input_data = {
                'totals': {'Ca++': 100.0, 'Na+': 200.0, 'Cl-': 300.0},
                'pH': 7.5,
                'temperature_c': 25.0,
                'activity_model': 'davies'
            }
            
            start_time = time.time()
            result = self.engine.calculate_speciation_only_optimized(
                input_data['totals'], input_data['pH'], input_data['temperature_c']
            )
            execution_time = time.time() - start_time
            
            self.results_text.append(f"Quick test completed in {execution_time:.3f}s")
            self.results_text.append(f"Result keys: {list(result.keys())}")
            
        except Exception as e:
            self.results_text.append(f"Quick test failed: {e}")
    
    def run_calculation(self, calc_type):
        """Run a calculation in background thread."""
        if self.worker_thread and self.worker_thread.isRunning():
            return
        
        # Get input data
        totals = {}
        for species, spinbox in self.species_inputs.items():
            if spinbox.value() > 0:
                totals[species] = spinbox.value()
        
        input_data = {
            'totals': totals,
            'pH': self.ph_input.value(),
            'temperature_c': self.temp_input.value(),
            'activity_model': 'davies'
        }
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        # Disable buttons
        self.speciation_btn.setEnabled(False)
        self.speciation_opt_btn.setEnabled(False)
        self.complete_btn.setEnabled(False)
        
        # Start worker thread
        self.worker_thread = OptimizationWorker(self.engine, input_data, calc_type)
        self.worker_thread.calculation_complete.connect(self.on_calculation_complete)
        self.worker_thread.start()
    
    def on_calculation_complete(self, result):
        """Handle calculation completion."""
        # Hide progress
        self.progress_bar.setVisible(False)
        
        # Enable buttons
        self.speciation_btn.setEnabled(True)
        self.speciation_opt_btn.setEnabled(True)
        self.complete_btn.setEnabled(True)
        
        # Display results
        if 'error' in result:
            self.calc_results.append(f"❌ Error: {result['error']}")
        else:
            execution_time = result.get('execution_time', 0)
            self.calc_results.append(f"✅ Calculation completed in {execution_time:.3f}s")
            self.calc_results.append(f"Result keys: {list(result.keys())}")
            
            # Show some key results
            if 'free_concentrations' in result:
                free_conc = result['free_concentrations']
                self.calc_results.append(f"Free concentrations: {len(free_conc)} species")
            
            if 'complexes' in result:
                complexes = result['complexes']
                self.calc_results.append(f"Complexes: {len(complexes)} species")

if PYSIDE6_AVAILABLE:
    pass  # GUI class is already defined above

def console_demo():
    """Console-based demo when PySide6 is not available."""
    print("🚀 Engine V3 Console Demo")
    print("=" * 40)
    
    engine = EnhancedGeochemicalEngineV3()
    
    # Show engine status
    status = engine.get_engine_status()
    print(f"Engine Version: {status['version']}")
    print(f"Status: {status['status']}")
    print(f"Optimization Enabled: {status['optimization_enabled']}")
    
    # Show optimization metrics
    metrics = engine.get_optimization_metrics()
    print(f"\nCache Stats:")
    cache_stats = metrics['cache_stats']
    for key, value in cache_stats.items():
        print(f"  {key}: {value}")
    
    # Run test calculation
    print(f"\nRunning test calculation...")
    input_data = {
        'totals': {'Ca++': 100.0, 'Na+': 200.0, 'Cl-': 300.0},
        'pH': 7.5,
        'temperature_c': 25.0,
        'activity_model': 'davies'
    }
    
    start_time = time.time()
    result = engine.calculate_speciation_only_optimized(
        input_data['totals'], input_data['pH'], input_data['temperature_c']
    )
    execution_time = time.time() - start_time
    
    print(f"✅ Test completed in {execution_time:.3f}s")
    print(f"Result keys: {list(result.keys())}")
    
    # Show updated cache stats
    updated_metrics = engine.get_optimization_metrics()
    updated_cache = updated_metrics['cache_stats']
    print(f"\nUpdated Cache Stats:")
    for key, value in updated_cache.items():
        print(f"  {key}: {value}")

def main():
    """Main application entry point."""
    if PYSIDE6_AVAILABLE:
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        window = EngineV3DemoGUI()
        window.show()
        
        sys.exit(app.exec())
    else:
        console_demo()

if __name__ == "__main__":
    main() 


