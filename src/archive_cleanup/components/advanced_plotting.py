import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QComboBox, QPushButton, QGroupBox, QGridLayout, QSpinBox, QDoubleSpinBox
from PySide6.QtCore import Qt
import math

from ..core.constants import MOLECULAR_WEIGHTS, VALENCE


class AdvancedPlotting:
    """Advanced plotting functionality for speciation and Pourbaix diagrams."""
    
    def __init__(self, main_window):
        self.main_window = main_window
        
        # Define weak acid systems for speciation plots
        self.weak_acid_systems = {
            'Carbonate': {
                'total_name': 'total [HCO3]',
                'species': ['H2CO3', 'HCO3-', 'CO3--'],
                'pKas': [6.35, 10.33],  # pKa1, pKa2
                'color': '#2E86AB'
            },
            'Phosphate': {
                'total_name': 'total[PO4]',
                'species': ['H3PO4', 'H2PO4-', 'HPO4--', 'PO4---'],
                'pKas': [2.15, 7.20, 12.35],  # pKa1, pKa2, pKa3
                'color': '#A23B72'
            },
            'Sulfide': {
                'total_name': 'total [S--]',
                'species': ['H2S', 'HS-', 'S--'],
                'pKas': [7.05, 11.96],  # pKa1, pKa2
                'color': '#F18F01'
            },
            'Ammonium': {
                'total_name': 'total [NH4]',
                'species': ['NH4+', 'NH3'],
                'pKas': [9.25],  # pKa
                'color': '#C73E1D'
            },
            'Borate': {
                'total_name': 'Total[B]',
                'species': ['H3BO3', 'H2BO3-'],
                'pKas': [9.24],  # pKa
                'color': '#8B4513'
            },
            'Silicate': {
                'total_name': 'total[Si]',
                'species': ['H4SiO4', 'H3SiO4-', 'H2SiO4--'],
                'pKas': [9.86, 13.1],  # pKa1, pKa2
                'color': '#4682B4'
            },
            'Cyanide': {
                'total_name': 'total[CN]',
                'species': ['HCN', 'CN-'],
                'pKas': [9.21],  # pKa
                'color': '#FF4500'
            }
        }
        
        # Define Pourbaix diagram elements
        self.pourbaix_elements = {
            'Iron': {
                'species': ['Fe++', 'Fe+++', 'Fe(OH)2', 'Fe(OH)3'],
                'color': '#8B0000',
                'E0_values': [0.77, -0.44, 0.77]  # Fe++/Fe+++, Fe++/Fe(OH)2, Fe+++/Fe(OH)3
            },
            'Manganese': {
                'species': ['Mn++', 'MnO2', 'MnO4-'],
                'color': '#8B008B',
                'E0_values': [1.23, 1.51]  # Mn++/MnO2, Mn++/MnO4-
            },
            'Sulfur': {
                'species': ['H2S', 'HS-', 'S--', 'SO4--'],
                'color': '#FFD700',
                'E0_values': [-0.22]  # SO4--/HS-
            }
        }
    
    def create_plotting_tab(self):
        """Create the advanced plotting tab with speciation and Pourbaix diagrams."""
        plotting_widget = QWidget()
        layout = QVBoxLayout()
        
        # Create tab widget for different plot types
        plot_tabs = QTabWidget()
        
        # Speciation vs pH tab
        speciation_tab = self._create_speciation_tab()
        plot_tabs.addTab(speciation_tab, "Weak Acid Speciation vs pH")
        
        # Pourbaix diagrams tab
        pourbaix_tab = self._create_pourbaix_tab()
        plot_tabs.addTab(pourbaix_tab, "Pourbaix Diagrams")
        
        layout.addWidget(plot_tabs)
        plotting_widget.setLayout(layout)
        
        return plotting_widget
    
    def _create_speciation_tab(self):
        """Create the speciation vs pH plotting tab."""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Controls group
        controls_group = QGroupBox("Plot Controls")
        controls_layout = QGridLayout()
        
        # System selection
        controls_layout.addWidget(QLabel("Weak Acid System:"), 0, 0)
        self.system_combo = QComboBox()
        self.system_combo.addItems(list(self.weak_acid_systems.keys()))
        controls_layout.addWidget(self.system_combo, 0, 1)
        
        # pH range
        controls_layout.addWidget(QLabel("pH Range:"), 1, 0)
        ph_layout = QHBoxLayout()
        self.ph_min = QDoubleSpinBox()
        self.ph_min.setRange(0, 14)
        self.ph_min.setValue(0)
        self.ph_min.setDecimals(1)
        ph_layout.addWidget(QLabel("Min:"))
        ph_layout.addWidget(self.ph_min)
        
        self.ph_max = QDoubleSpinBox()
        self.ph_max.setRange(0, 14)
        self.ph_max.setValue(14)
        self.ph_max.setDecimals(1)
        ph_layout.addWidget(QLabel("Max:"))
        ph_layout.addWidget(self.ph_max)
        controls_layout.addLayout(ph_layout, 1, 1)
        
        # Temperature
        controls_layout.addWidget(QLabel("Temperature (°C):"), 2, 0)
        self.temp_spin = QDoubleSpinBox()
        self.temp_spin.setRange(0, 100)
        self.temp_spin.setValue(25)
        self.temp_spin.setDecimals(1)
        controls_layout.addWidget(self.temp_spin, 2, 1)
        
        # Plot button
        plot_btn = QPushButton("Generate Speciation Plot")
        plot_btn.clicked.connect(self._plot_speciation_vs_ph)
        controls_layout.addWidget(plot_btn, 3, 0, 1, 2)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)
        
        # Plot area
        self.speciation_figure = Figure(figsize=(10, 8))
        self.speciation_canvas = FigureCanvas(self.speciation_figure)
        layout.addWidget(self.speciation_canvas)
        
        tab.setLayout(layout)
        return tab
    
    def _create_pourbaix_tab(self):
        """Create the Pourbaix diagrams tab."""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Controls group
        controls_group = QGroupBox("Pourbaix Diagram Controls")
        controls_layout = QGridLayout()
        
        # Element selection
        controls_layout.addWidget(QLabel("Element:"), 0, 0)
        self.element_combo = QComboBox()
        self.element_combo.addItems(list(self.pourbaix_elements.keys()))
        controls_layout.addWidget(self.element_combo, 0, 1)
        
        # pH range
        controls_layout.addWidget(QLabel("pH Range:"), 1, 0)
        ph_layout = QHBoxLayout()
        self.pourbaix_ph_min = QDoubleSpinBox()
        self.pourbaix_ph_min.setRange(0, 14)
        self.pourbaix_ph_min.setValue(0)
        self.pourbaix_ph_min.setDecimals(1)
        ph_layout.addWidget(QLabel("Min:"))
        ph_layout.addWidget(self.pourbaix_ph_min)
        
        self.pourbaix_ph_max = QDoubleSpinBox()
        self.pourbaix_ph_max.setRange(0, 14)
        self.pourbaix_ph_max.setValue(14)
        self.pourbaix_ph_max.setDecimals(1)
        ph_layout.addWidget(QLabel("Max:"))
        ph_layout.addWidget(self.pourbaix_ph_max)
        controls_layout.addLayout(ph_layout, 1, 1)
        
        # Eh range
        controls_layout.addWidget(QLabel("Eh Range (V):"), 2, 0)
        eh_layout = QHBoxLayout()
        self.eh_min = QDoubleSpinBox()
        self.eh_min.setRange(-2, 2)
        self.eh_min.setValue(-1)
        self.eh_min.setDecimals(2)
        eh_layout.addWidget(QLabel("Min:"))
        eh_layout.addWidget(self.eh_min)
        
        self.eh_max = QDoubleSpinBox()
        self.eh_max.setRange(-2, 2)
        self.eh_max.setValue(1)
        self.eh_max.setDecimals(2)
        eh_layout.addWidget(QLabel("Max:"))
        eh_layout.addWidget(self.eh_max)
        controls_layout.addLayout(eh_layout, 2, 1)
        
        # Plot button
        pourbaix_btn = QPushButton("Generate Pourbaix Diagram")
        pourbaix_btn.clicked.connect(self._plot_pourbaix_diagram)
        controls_layout.addWidget(pourbaix_btn, 3, 0, 1, 2)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)
        
        # Plot area
        self.pourbaix_figure = Figure(figsize=(10, 8))
        self.pourbaix_canvas = FigureCanvas(self.pourbaix_figure)
        layout.addWidget(self.pourbaix_canvas)
        
        tab.setLayout(layout)
        return tab
    
    def _plot_speciation_vs_ph(self):
        """Plot weak acid speciation vs pH."""
        try:
            # Get selected system
            system_name = self.system_combo.currentText()
            system_data = self.weak_acid_systems[system_name]
            
            # Get current total concentration from GUI
            total_conc = self._get_total_concentration(system_data['total_name'])
            if total_conc <= 0:
                # Use a default concentration for demonstration
                total_conc = 0.01  # 10 mmol/L
            
            # Get pH range
            ph_min = self.ph_min.value()
            ph_max = self.ph_max.value()
            ph_range = np.linspace(ph_min, ph_max, 200)
            
            # Get temperature
            temp = self.temp_spin.value()
            
            # Calculate speciation for each pH
            speciation_data = {}
            for species in system_data['species']:
                speciation_data[species] = []
            
            for ph in ph_range:
                # Calculate speciation using the engine
                totals = {system_name: total_conc}
                speciation = self._calculate_speciation_at_ph(totals, ph, temp, system_data)
                
                for species in system_data['species']:
                    speciation_data[species].append(speciation.get(species, 0))
            
            # Create plot
            self.speciation_figure.clear()
            ax = self.speciation_figure.add_subplot(111)
            
            # Plot each species
            colors = plt.cm.Set3(np.linspace(0, 1, len(system_data['species'])))
            for i, species in enumerate(system_data['species']):
                ax.plot(ph_range, speciation_data[species], 
                       label=species, color=colors[i], linewidth=2)
            
            # Add pKa lines
            for i, pka in enumerate(system_data['pKas']):
                if ph_min <= pka <= ph_max:
                    ax.axvline(x=pka, color='gray', linestyle='--', alpha=0.7,
                              label=f'pKa{i+1} = {pka:.2f}')
            
            ax.set_xlabel('pH')
            ax.set_ylabel('Mole Fraction')
            ax.set_title(f'{system_name} Speciation vs pH\n(Total: {total_conc:.3f} mol/L, T: {temp}°C)')
            ax.legend()
            ax.grid(True, alpha=0.3)
            ax.set_ylim(0, 1)
            
            self.speciation_canvas.draw()
            
        except Exception as e:
            print(f"Error plotting speciation: {e}")
    
    def _plot_pourbaix_diagram(self):
        """Plot Pourbaix diagram for selected element."""
        try:
            # Get selected element
            element_name = self.element_combo.currentText()
            element_data = self.pourbaix_elements[element_name]
            
            # Get ranges
            ph_min = self.pourbaix_ph_min.value()
            ph_max = self.pourbaix_ph_max.value()
            eh_min = self.eh_min.value()
            eh_max = self.eh_max.value()
            
            # Create pH and Eh grids
            ph_range = np.linspace(ph_min, ph_max, 100)
            eh_range = np.linspace(eh_min, eh_max, 100)
            PH, EH = np.meshgrid(ph_range, eh_range)
            
            # Create plot
            self.pourbaix_figure.clear()
            ax = self.pourbaix_figure.add_subplot(111)
            
            # Plot stability regions (simplified)
            if element_name == 'Iron':
                self._plot_iron_pourbaix(ax, PH, EH, element_data)
            elif element_name == 'Manganese':
                self._plot_manganese_pourbaix(ax, PH, EH, element_data)
            elif element_name == 'Sulfur':
                self._plot_sulfur_pourbaix(ax, PH, EH, element_data)
            
            ax.set_xlabel('pH')
            ax.set_ylabel('Eh (V vs SHE)')
            ax.set_title(f'{element_name} Pourbaix Diagram')
            ax.grid(True, alpha=0.3)
            
            self.pourbaix_canvas.draw()
            
        except Exception as e:
            print(f"Error plotting Pourbaix diagram: {e}")
    
    def _plot_iron_pourbaix(self, ax, PH, EH, element_data):
        """Plot Iron Pourbaix diagram."""
        # Simplified Iron Pourbaix diagram
        ph_range = PH[0, :]
        
        # Fe++/Fe+++ boundary
        E0_Fe2_Fe3 = 0.77
        EH_boundary1 = E0_Fe2_Fe3 + 0.059 * ph_range
        
        # Fe++/Fe(OH)2 boundary
        E0_Fe2_FeOH2 = -0.44
        EH_boundary2 = E0_Fe2_FeOH2 - 0.118 * ph_range
        
        # Fe+++/Fe(OH)3 boundary
        E0_Fe3_FeOH3 = 0.77
        EH_boundary3 = E0_Fe3_FeOH3 - 0.177 * ph_range
        
        # Plot boundaries
        ax.plot(ph_range, EH_boundary1, 'r-', linewidth=2, label='Fe++/Fe+++')
        ax.plot(ph_range, EH_boundary2, 'b-', linewidth=2, label='Fe++/Fe(OH)2')
        ax.plot(ph_range, EH_boundary3, 'g-', linewidth=2, label='Fe+++/Fe(OH)3')
        
        # Fill stability regions (simplified)
        ax.fill_between(ph_range, EH_boundary1, EH_boundary2, alpha=0.3, color='red')
        ax.fill_between(ph_range, EH_boundary1, EH_boundary3, alpha=0.3, color='blue')
        ax.fill_between(ph_range, EH_boundary2, EH_boundary3, alpha=0.3, color='green')
        
        ax.legend()
    
    def _plot_manganese_pourbaix(self, ax, PH, EH, element_data):
        """Plot Manganese Pourbaix diagram."""
        # Simplified Manganese Pourbaix diagram
        ph_range = PH[0, :]
        
        # Mn++/MnO2 boundary
        E0_Mn2_MnO2 = 1.23
        EH_boundary1 = E0_Mn2_MnO2 - 0.118 * ph_range
        
        # Mn++/MnO4- boundary
        E0_Mn2_MnO4 = 1.51
        EH_boundary2 = E0_Mn2_MnO4 - 0.236 * ph_range
        
        ax.plot(ph_range, EH_boundary1, 'r-', linewidth=2, label='Mn++/MnO2')
        ax.plot(ph_range, EH_boundary2, 'b-', linewidth=2, label='Mn++/MnO4-')
        
        ax.legend()
    
    def _plot_sulfur_pourbaix(self, ax, PH, EH, element_data):
        """Plot Sulfur Pourbaix diagram."""
        # Simplified Sulfur Pourbaix diagram
        ph_range = PH[0, :]
        
        # SO4--/HS- boundary
        E0_SO4_HS = -0.22
        EH_boundary1 = E0_SO4_HS - 0.059 * ph_range
        
        ax.plot(ph_range, EH_boundary1, 'r-', linewidth=2, label='SO4--/HS-')
        
        ax.legend()
    
    def _get_total_concentration(self, total_name):
        """Get total concentration from GUI inputs."""
        try:
            # Try to get from current GUI inputs
            if hasattr(self.main_window, 'anion_edits') and total_name in self.main_window.anion_edits:
                val = self.main_window.anion_edits[total_name]['mg/L'].text().strip()
                if val:
                    mg_l = float(val)
                    if total_name in MOLECULAR_WEIGHTS:
                        return mg_l / (MOLECULAR_WEIGHTS[total_name] * 1000)  # Convert to mol/L
                    else:
                        return mg_l / 1000  # Default conversion
        except:
            pass
        return 0.0
    
    def _calculate_speciation_at_ph(self, totals, ph, temp, system_data):
        """Calculate speciation at specific pH using simplified equilibrium."""
        speciation = {}
        H = 10**(-ph)
        
        # Get pKas (temperature corrected if needed)
        pKas = system_data['pKas']
        species = system_data['species']
        
        # Calculate equilibrium constants
        Ks = [10**(-pka) for pka in pKas]
        
        # Calculate alpha fractions (mole fractions)
        n = len(Ks)
        alphas = [0.0] * (n + 1)
        
        # Denominator for all alpha calculations
        denom = 1.0
        for i in range(1, n + 1):
            denom += np.prod(Ks[:i]) * H ** (-i)
        
        # Calculate each alpha fraction
        for i in range(n + 1):
            if i == 0:
                alphas[i] = 1.0 / denom
            else:
                alphas[i] = np.prod(Ks[:i]) * H ** (-i) / denom
        
        # Assign concentrations to species
        total = list(totals.values())[0]  # Get the total concentration
        for i, alpha in enumerate(alphas):
            if i < len(species):
                species_name = species[i]
                speciation[species_name] = total * alpha
        
        return speciation 