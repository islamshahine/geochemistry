#!/usr/bin/env python3
"""
Organized Geochemical Engine GUI
================================

A clean, organized GUI with:
- Input tab for all parameters
- Results tab with sub-tabs for different result types
- Modular design with separate classes for each tab
"""

import sys
import os
import time
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QColor

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

# Import engines
try:
    from engine_working_unified import WorkingEngine
    print("✅ Working Engine (Unified) imported successfully")
except ImportError as e:
    print(f"❌ Working Engine (Unified) import error: {e}")
    WorkingEngine = None

try:
    from engine_optimized_unified import OptimizedEngine
    print("✅ Optimized Engine (Unified) imported successfully")
except ImportError as e:
    print(f"❌ Optimized Engine (Unified) import error: {e}")
    OptimizedEngine = None

try:
    from enhanced_engine_unified import EnhancedEngine
    print("✅ Enhanced Engine (Unified) imported successfully")
except ImportError as e:
    print(f"❌ Enhanced Engine (Unified) import error: {e}")
    EnhancedEngine = None

# Import tabs
from tabs import InputTab, ResultsTab


class CalculationThread(QThread):
    """Calculation thread to prevent GUI freezing."""
    calculation_finished = Signal(dict)
    calculation_error = Signal(str)
    progress_updated = Signal(int)
    
    def __init__(self, engine, input_data):
        super().__init__()
        self.engine = engine
        self.input_data = input_data
    
    def run(self):
        try:
            self.progress_updated.emit(10)
            
            # Extract input parameters
            totals = self.input_data.get('species', {})  # Use processed species from input processor
            pH = self.input_data.get('pH', 7.0)
            temperature = self.input_data.get('temperature', 25.0)
            activity_model = self.input_data.get('activity_model', 'auto')
            
            # Run main solver (includes speciation)
            self.progress_updated.emit(50)
            
            # Handle different engines
            if hasattr(self.engine, 'phreeqc_matched_speciation_solver'):
                print("🔧 DEBUG: Using engine's phreeqc_matched_speciation_solver method")
                # All engines (Working, Enhanced, Optimized) return a tuple
                solver_result_tuple = self.engine.phreeqc_matched_speciation_solver(
                    totals, pH, temperature, activity_model
                )
                
                print(f"🔧 DEBUG: Solver result tuple length: {len(solver_result_tuple)}")
                print(f"🔧 DEBUG: Solver result tuple: {solver_result_tuple}")
                
                # All engines return: speciation, complexes, precip, hydroxide_species_report, density, weak_acid_speciation, all_activities, conductivity_result
                if len(solver_result_tuple) >= 7:
                    speciation, complexes, precip, hydroxide_species_report, density, weak_acid_speciation, all_activities = solver_result_tuple[:7]
                    conductivity_result = solver_result_tuple[7] if len(solver_result_tuple) > 7 else {}
                    
                    print(f"🔧 DEBUG: Speciation count: {len(speciation)}")
                    print(f"🔧 DEBUG: Complexes count: {len(complexes)}")
                    print(f"🔧 DEBUG: Precipitation count: {len(precip)}")
                    print(f"🔧 DEBUG: Weak acid speciation count: {len(weak_acid_speciation)}")
                    print(f"🔧 DEBUG: Conductivity result: {conductivity_result}")
                    
                    # Convert to the expected format
                    solver_results = {
                        'free_ions': speciation,
                        'complex_concentrations': complexes,
                        'precipitation_results': precip,
                        'hydroxide_species_report': hydroxide_species_report,
                        'density': density,
                        'weak_acid_speciation': weak_acid_speciation,
                        'ionic_strength': self.engine.calculate_ionic_strength(speciation),
                        'activity_coefficients': all_activities,
                        'conductivity_result': conductivity_result  # Add conductivity result
                    }
                else:
                    print(f"🔧 DEBUG: Unexpected solver result format: {len(solver_result_tuple)} values")
                    # Fallback for unexpected format
                    solver_results = {
                        'free_ions': {},
                        'complex_concentrations': {},
                        'precipitation_results': {},
                        'hydroxide_species_report': {},
                        'density': 1.0,
                        'weak_acid_speciation': {},
                        'ionic_strength': 0.0,
                        'activity_coefficients': {},
                        'conductivity_result': {}
                    }
            else:
                print("🔧 DEBUG: Engine does not have phreeqc_matched_speciation_solver method")
                # Fallback for engines without the method
                solver_results = {
                    'free_ions': {},
                    'complex_concentrations': {},
                    'precipitation_results': {},
                    'hydroxide_species_report': {},
                    'density': 1.0,
                    'weak_acid_speciation': {},
                    'ionic_strength': 0.0,
                    'activity_coefficients': {},
                    'conductivity_result': {}
                }
            
            self.progress_updated.emit(80)
            
            # Calculate mass balances
            mass_balances = self.calculate_mass_balances(totals, solver_results)
            
            # Add performance metrics
            performance = {
                'calculation_time': time.time() - self.start_time,
                'memory_usage': 'N/A'  # Could be implemented with psutil
            }
            
            # Prepare final results
            results = {
                'input_data': {
                    **self.input_data,
                    'totals': self.input_data.get('species', {})  # Add totals for summary tab
                },
                'free_ions': solver_results.get('free_ions', {}),
                'complex_concentrations': solver_results.get('complex_concentrations', {}),
                'precipitation_results': solver_results.get('precipitation_results', {}),
                'hydroxide_species_report': solver_results.get('hydroxide_species_report', {}),
                'weak_acid_speciation': solver_results.get('weak_acid_speciation', {}),
                'mass_balances': mass_balances,
                'ionic_strength': solver_results.get('ionic_strength', 0.0),
                'activity_coefficients': solver_results.get('activity_coefficients', {}),
                'density': solver_results.get('density', 1.0),
                'conductivity_result': solver_results.get('conductivity_result', {}), # Add conductivity result to final results
                'temperature': self.input_data.get('temperature', 25.0),  # Add temperature
                'pH': self.input_data.get('pH', 7.0),  # Add pH
                'performance': performance
            }
            
            self.progress_updated.emit(100)
            self.calculation_finished.emit(results)
            
        except Exception as e:
            self.calculation_error.emit(str(e))
            
    def calculate_mass_balances(self, totals, solver_results):
        """Calculate mass balances for all elements."""
        mass_balances = {}
        
        free_ions = solver_results.get('free_ions', {})
        complex_concentrations = solver_results.get('complex_concentrations', {})
        precipitation_results = solver_results.get('precipitation_results', {})
        
        # Load complexes database to get reactant information
        import json
        try:
            with open('databases/complexes.json', 'r') as f:
                complexes_db = json.load(f)
        except:
            complexes_db = []
        
        # Create a mapping of complex names to their reactants
        complex_reactants = {}
        for complex_data in complexes_db:
            if isinstance(complex_data, dict):
                product = complex_data.get('product', '')
                reactants = complex_data.get('reactants', {})
                if product and reactants:
                    complex_reactants[product] = reactants
        
        # Process each input element
        for element, total_conc in totals.items():
            # Get free ion concentration
            free_conc = free_ions.get(element, 0.0)
            
            # Calculate complexed concentration
            complexed_conc = 0.0
            
            # Handle both dictionary and list formats for complex_concentrations
            if isinstance(complex_concentrations, dict):
                # Dictionary format (Working, Enhanced engines)
                for complex_name, complex_conc in complex_concentrations.items():
                    # Get the reactants for this complex
                    reactants = complex_reactants.get(complex_name, {})
                    # Check if this element is a reactant in this complex
                    if element in reactants:
                        stoichiometry = reactants[element]
                        # Ensure complex_conc is a number
                        if isinstance(complex_conc, (int, float)):
                            complexed_conc += complex_conc * stoichiometry
                        elif isinstance(complex_conc, dict):
                            # If it's a dict, try to get the concentration value
                            conc_value = complex_conc.get('concentration', 0.0)
                            if isinstance(conc_value, (int, float)):
                                complexed_conc += conc_value * stoichiometry
            elif isinstance(complex_concentrations, list):
                # List format (Optimized engine)
                for complex_data in complex_concentrations:
                    if isinstance(complex_data, dict):
                        complex_name = complex_data.get('name', '')
                        concentration = complex_data.get('concentration', 0.0)
                        # Get the reactants for this complex
                        reactants = complex_reactants.get(complex_name, {})
                        # Check if this element is a reactant in this complex
                        if element in reactants and isinstance(concentration, (int, float)):
                            stoichiometry = reactants[element]
                            complexed_conc += concentration * stoichiometry
                    
            # Calculate precipitated concentration
            precipitated_conc = 0.0
            for mineral_name, mineral_data in precipitation_results.items():
                if isinstance(mineral_data, dict):
                    # Get reactants from the mineral data
                    reactants = mineral_data.get('reactants', {})
                    # Check if this element is a reactant in this mineral
                    if element in reactants:
                        stoichiometry = reactants[element]
                        # Get the estimated amount
                        estimated_amount = mineral_data.get('estimated_amount_mg_l', 0.0)
                        if isinstance(estimated_amount, (int, float)) and estimated_amount > 0:
                            # Convert mg/L to mol/L (approximate conversion)
                            # This is a simplified conversion - in practice, you'd need molecular weights
                            precipitated_conc += estimated_amount * stoichiometry / 1000.0  # Rough conversion
                else:
                    # Fallback: check if element name is in mineral name
                    if element in mineral_name:
                        if isinstance(mineral_data, (int, float)):
                            precipitated_conc += mineral_data
                    
            mass_balances[element] = {
                'total': total_conc,
                'free': free_conc,
                'complexed': complexed_conc,
                'precipitated': precipitated_conc
            }
            
        return mass_balances


class OrganizedGeochemicalGUI(QMainWindow):
    """Main organized GUI window."""
    
    def __init__(self):
        super().__init__()
        self.current_engine = None
        self.setup_ui()
        self.setup_styles()
        self.setup_connections()
        
    def setup_ui(self):
        """Setup the main UI."""
        self.setWindowTitle("Enhanced Geochemical Engine - Organized GUI")
        
        # Get screen size and set appropriate window size
        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        # Set window size to 80% of screen size, but with reasonable limits
        window_width = min(int(screen_width * 0.5), 1400)# let the width be 50% of the screen width
        window_height = min(int(screen_height * 0.7), 900)
        
        # Center the window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.setGeometry(x, y, window_width, window_height)
        
        # Set minimum size to prevent window from becoming too small
        self.setMinimumSize(800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        layout = QVBoxLayout()
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        
        # Create tabs
        self.input_tab = InputTab()
        self.results_tab = ResultsTab()
        
        # Add tabs to tab widget
        self.tab_widget.addTab(self.input_tab, "Input")
        self.tab_widget.addTab(self.results_tab, "Results")
        
        layout.addWidget(self.tab_widget)
        
        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # Create progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        central_widget.setLayout(layout)
        
    def setup_styles(self):
        """Setup application styles."""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QTabWidget::pane {
                border: 1px solid #cccccc;
                background-color: #ffffff;
            }
            QTabWidget::tab-bar {
                alignment: left;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                color: #333333;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #ffffff;
                color: #000000;
            }
            QTabBar::tab:hover {
                background-color: #f0f0f0;
            }
            QStatusBar {
                background-color: #f5f5f5;
                color: #333333;
                border-top: 1px solid #cccccc;
            }
            QProgressBar {
                border: 1px solid #cccccc;
                border-radius: 3px;
                text-align: center;
                background-color: #f0f0f0;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 2px;
            }
        """)
        
    def setup_connections(self):
        """Setup signal connections."""
        # Connect input tab signals
        self.input_tab.calculation_requested.connect(self.run_calculation)
        self.input_tab.engine_changed.connect(self.on_engine_changed)
        
    def on_engine_changed(self, engine_name):
        """Handle engine selection change."""
        self.status_bar.showMessage(f"Engine changed to: {engine_name}")
        
    def run_calculation(self, input_data):
        """Run the geochemical calculation."""
        try:
            print("🔧 DEBUG: run_calculation called with input_data")
            print(f"🔧 DEBUG: Input data keys: {list(input_data.keys())}")
            
            # Get the selected engine
            engine_name = input_data.get('engine', 'Working')
            print(f"🔧 DEBUG: Selected engine: {engine_name}")
            
            if engine_name == 'Working' and WorkingEngine:
                engine = WorkingEngine()
                print("🔧 DEBUG: Working engine created")
            elif engine_name == 'Optimized' and OptimizedEngine:
                engine = OptimizedEngine()
                print("🔧 DEBUG: Optimized engine created")
            elif engine_name == 'Enhanced' and EnhancedEngine:
                engine = EnhancedEngine()
                print("🔧 DEBUG: Enhanced engine created")
            else:
                QMessageBox.critical(self, "Error", f"Engine '{engine_name}' is not available.")
                return
                
            # Use input processor to process the input data
            from input_processor import ComprehensiveInputProcessor
            input_processor = ComprehensiveInputProcessor(engine)
            
            # Extract basic parameters
            pH = input_data.get('pH', 7.0)
            temperature = input_data.get('temperature', 25.0)
            activity_model = input_data.get('activity_model', 'auto')
            units = input_data.get('units', 'mol/L')
            
            print(f"🔧 DEBUG: pH={pH}, temperature={temperature}, activity_model={activity_model}")
            
            # Process species concentrations
            species_input = input_data.get('species', {})
            print(f"🔧 DEBUG: Species input count: {len(species_input)}")
            
            processed_input = input_processor.process_input(
                species_input, 
                pH=pH, 
                temperature_c=temperature,
                units=units
            )
            
            if not processed_input.get('success', False):
                error_msg = processed_input.get('error', 'Unknown input processing error')
                print(f"🔧 DEBUG: Input processing failed: {error_msg}")
                self.on_calculation_error(error_msg)
                return
            
            print("🔧 DEBUG: Input processing successful")
            
            # Use processed input for calculation
            processed_input_data = {
                'pH': pH,
                'temperature': temperature,
                'activity_model': activity_model,
                'species': processed_input.get('normalized_input', species_input),
                'totals': processed_input.get('normalized_input', species_input),  # Add totals for summary tab
                'engine': engine_name
            }
            
            # Show progress
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.status_bar.showMessage("Calculating...")
            
            print("🔧 DEBUG: Starting calculation thread")
            
            # Create and start calculation thread
            self.calculation_thread = CalculationThread(engine, processed_input_data)
            self.calculation_thread.calculation_finished.connect(self.on_calculation_finished)
            self.calculation_thread.calculation_error.connect(self.on_calculation_error)
            self.calculation_thread.progress_updated.connect(self.progress_bar.setValue)
            
            # Store start time
            self.calculation_thread.start_time = time.time()
            
            # Start calculation
            self.calculation_thread.start()
            
        except Exception as e:
            print(f"🔧 DEBUG: Exception in run_calculation: {e}")
            self.on_calculation_error(f"Input processing error: {str(e)}")
        
    def on_calculation_finished(self, results):
        """Handle calculation completion."""
        print("🔧 DEBUG: on_calculation_finished called")
        print(f"🔧 DEBUG: Results keys: {list(results.keys())}")
        print(f"🔧 DEBUG: Free ions count: {len(results.get('free_ions', {}))}")
        print(f"🔧 DEBUG: Complexes count: {len(results.get('complex_concentrations', {}))}")
        print(f"🔧 DEBUG: Precipitation count: {len(results.get('precipitation_results', {}))}")
        print(f"🔧 DEBUG: Weak acids count: {len(results.get('weak_acid_speciation', {}))}")
        print(f"🔧 DEBUG: Conductivity result: {results.get('conductivity_result')}") # Print conductivity result
        
        # Hide progress bar
        self.progress_bar.setVisible(False)
        
        # Update results tab
        print("🔧 DEBUG: Updating results tab")
        self.results_tab.update_results(results)
        
        # Switch to results tab
        print("🔧 DEBUG: Switching to results tab")
        self.tab_widget.setCurrentIndex(1)
        
        # Update status
        calculation_time = results.get('performance', {}).get('calculation_time', 0)
        self.status_bar.showMessage(f"Calculation completed in {calculation_time:.3f} seconds")
        print("🔧 DEBUG: Calculation finished successfully")
        
    def on_calculation_error(self, error_msg):
        """Handle calculation error."""
        # Hide progress bar
        self.progress_bar.setVisible(False)
        
        # Show error message
        QMessageBox.critical(self, "Calculation Error", f"An error occurred during calculation:\n\n{error_msg}")
        
        # Update status
        self.status_bar.showMessage("Calculation failed")


def main():
    """Main function to run the GUI."""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Enhanced Geochemical Engine")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("Geochemical Research")
    
    # Create and show the main window
    window = OrganizedGeochemicalGUI()
    window.show()
    
    # Run the application
    sys.exit(app.exec())


if __name__ == "__main__":
    main() 





