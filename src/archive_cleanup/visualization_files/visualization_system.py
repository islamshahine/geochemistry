#!/usr/bin/env python3
"""
Comprehensive Geochemical Visualization System
============================================

This module provides comprehensive visualization capabilities for geochemical data:
- Speciation diagrams (pH vs concentration)
- Activity coefficient comparisons
- Temperature effects on pKw and speciation
- Charge balance visualization
- Complex formation diagrams
- Precipitation saturation indices
- Performance monitoring charts
- Database statistics

Uses matplotlib and seaborn for professional-quality plots.
"""

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
from datetime import datetime

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import engines
try:
    from engine_optimized import OptimizedEngine
    from engine_working_final import Engine as WorkingEngine
    print("✅ Successfully imported engines for visualization")
except ImportError as e:
    print(f"❌ Import error for engines: {e}")
    OptimizedEngine = None
    WorkingEngine = None

# Configure plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


class GeochemicalVisualizer:
    """Comprehensive visualization system for geochemical data."""
    
    def __init__(self, engine=None):
        """Initialize the visualizer with an engine instance."""
        self.engine = engine
        self.colors = sns.color_palette("husl", 10)
        self.output_dir = "visualization_output"
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        print("🎨 GeochemicalVisualizer initialized")
    
    def plot_speciation_diagram(self, acid_name: str, pH_range: Tuple[float, float] = (0, 14), 
                                total_conc: float = 0.001, temperature: float = 25.0,
                                save_plot: bool = True) -> plt.Figure:
        """
        Plot speciation diagram for a weak acid.
        
        Args:
            acid_name: Name of the acid (e.g., 'H2CO3', 'H3PO4')
            pH_range: Tuple of (min_pH, max_pH)
            total_conc: Total concentration in mol/L
            temperature: Temperature in Celsius
            save_plot: Whether to save the plot
            
        Returns:
            matplotlib Figure object
        """
        if not self.engine:
            print("❌ No engine available for speciation calculation")
            return None
        
        pH_values = np.linspace(pH_range[0], pH_range[1], 100)
        speciation_data = {}
        
        # Calculate speciation for each pH
        for pH in pH_values:
            try:
                result = self.engine.speciate_weak_acids({acid_name: total_conc}, pH, temperature)
                speciation_data[pH] = result
            except Exception as e:
                print(f"Warning: Error calculating speciation at pH {pH}: {e}")
                continue
        
        # Create the plot
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Get all species names
        all_species = set()
        for pH_data in speciation_data.values():
            all_species.update(pH_data.keys())
        
        # Plot each species
        for i, species in enumerate(sorted(all_species)):
            if species == acid_name:  # Main acid species
                continue
            
            concentrations = []
            pH_list = []
            
            for pH in pH_values:
                if pH in speciation_data and species in speciation_data[pH]:
                    concentrations.append(speciation_data[pH][species] / total_conc * 100)
                    pH_list.append(pH)
            
            if concentrations:
                ax.plot(pH_list, concentrations, label=species, linewidth=2, 
                       color=self.colors[i % len(self.colors)])
        
        # Plot the main acid species
        if acid_name in all_species:
            concentrations = []
            pH_list = []
            
            for pH in pH_values:
                if pH in speciation_data and acid_name in speciation_data[pH]:
                    concentrations.append(speciation_data[pH][acid_name] / total_conc * 100)
                    pH_list.append(pH)
            
            if concentrations:
                ax.plot(pH_list, concentrations, label=acid_name, linewidth=3, 
                       color='black', linestyle='--')
        
        ax.set_xlabel('pH', fontsize=12)
        ax.set_ylabel('Species Distribution (%)', fontsize=12)
        ax.set_title(f'Speciation Diagram for {acid_name} (Total: {total_conc:.3e} mol/L)', 
                    fontsize=14, fontweight='bold')
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, alpha=0.3)
        ax.set_xlim(pH_range)
        ax.set_ylim(0, 100)
        
        plt.tight_layout()
        
        if save_plot:
            filename = f"speciation_{acid_name.replace('+', 'p').replace('-', 'm')}.png"
            plt.savefig(os.path.join(self.output_dir, filename), dpi=300, bbox_inches='tight')
            print(f"📊 Saved speciation diagram: {filename}")
        
        return fig
    
    def plot_activity_coefficients_comparison(self, species: Dict[str, float], 
                                            ionic_strength: float = 0.1,
                                            save_plot: bool = True) -> plt.Figure:
        """
        Plot activity coefficients for different models.
        
        Args:
            species: Dictionary of species and their concentrations
            ionic_strength: Ionic strength in mol/L
            save_plot: Whether to save the plot
            
        Returns:
            matplotlib Figure object
        """
        if not self.engine:
            print("❌ No engine available for activity coefficient calculation")
            return None
        
        models = ['davies', 'bromley', 'sit', 'b_dot', 'pitzer', 'auto']
        model_results = {}
        
        # Calculate activity coefficients for each model
        for model in models:
            try:
                activity_coeffs = self.engine.calculate_all_activities(species, ionic_strength, model)
                model_results[model] = activity_coeffs
            except Exception as e:
                print(f"Warning: Error calculating {model} activity coefficients: {e}")
                continue
        
        # Create the plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Plot 1: Activity coefficients by model
        species_names = list(species.keys())
        x = np.arange(len(species_names))
        width = 0.15
        
        for i, model in enumerate(models):
            if model in model_results:
                coeffs = [model_results[model].get(species, 1.0) for species in species_names]
                ax1.bar(x + i * width, coeffs, width, label=model.upper(), alpha=0.8)
        
        ax1.set_xlabel('Species', fontsize=12)
        ax1.set_ylabel('Activity Coefficient (γ)', fontsize=12)
        ax1.set_title('Activity Coefficients by Model', fontsize=14, fontweight='bold')
        ax1.set_xticks(x + width * 2.5)
        ax1.set_xticklabels(species_names, rotation=45)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Model comparison for selected species
        selected_species = species_names[:min(4, len(species_names))]
        
        for species_name in selected_species:
            coeffs = []
            model_names = []
            
            for model in models:
                if model in model_results and species_name in model_results[model]:
                    coeffs.append(model_results[model][species_name])
                    model_names.append(model.upper())
            
            if coeffs:
                ax2.plot(model_names, coeffs, 'o-', label=species_name, linewidth=2, markersize=8)
        
        ax2.set_xlabel('Activity Model', fontsize=12)
        ax2.set_ylabel('Activity Coefficient (γ)', fontsize=12)
        ax2.set_title('Model Comparison for Selected Species', fontsize=14, fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        if save_plot:
            filename = f"activity_coefficients_comparison.png"
            plt.savefig(os.path.join(self.output_dir, filename), dpi=300, bbox_inches='tight')
            print(f"📊 Saved activity coefficients comparison: {filename}")
        
        return fig
    
    def plot_temperature_effects(self, pH: float = 7.0, 
                               temperature_range: Tuple[float, float] = (0, 100),
                               save_plot: bool = True) -> plt.Figure:
        """
        Plot temperature effects on pKw and OH- concentration.
        
        Args:
            pH: pH value for OH- calculation
            temperature_range: Tuple of (min_temp, max_temp) in Celsius
            save_plot: Whether to save the plot
            
        Returns:
            matplotlib Figure object
        """
        if not self.engine:
            print("❌ No engine available for temperature calculations")
            return None
        
        temperatures = np.linspace(temperature_range[0], temperature_range[1], 50)
        pKw_values = []
        oh_concentrations = []
        
        for temp in temperatures:
            try:
                pKw = self.engine.calculate_pKw(temp)
                oh_conc = self.engine.calculate_oh_conc(pH, temp)
                pKw_values.append(pKw)
                oh_concentrations.append(oh_conc)
            except Exception as e:
                print(f"Warning: Error calculating temperature effects at {temp}°C: {e}")
                continue
        
        # Create the plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Plot 1: pKw vs Temperature
        ax1.plot(temperatures, pKw_values, 'b-', linewidth=3, marker='o', markersize=6)
        ax1.set_xlabel('Temperature (°C)', fontsize=12)
        ax1.set_ylabel('pKw', fontsize=12)
        ax1.set_title('Temperature Dependence of pKw', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(11, 15)
        
        # Plot 2: OH- concentration vs Temperature
        ax2.semilogy(temperatures, oh_concentrations, 'r-', linewidth=3, marker='s', markersize=6)
        ax2.set_xlabel('Temperature (°C)', fontsize=12)
        ax2.set_ylabel('[OH⁻] (mol/L)', fontsize=12)
        ax2.set_title(f'OH⁻ Concentration vs Temperature (pH = {pH})', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_plot:
            filename = f"temperature_effects.png"
            plt.savefig(os.path.join(self.output_dir, filename), dpi=300, bbox_inches='tight')
            print(f"📊 Saved temperature effects plot: {filename}")
        
        return fig
    
    def plot_charge_balance(self, solution_composition: Dict[str, float],
                           save_plot: bool = True) -> plt.Figure:
        """
        Plot charge balance visualization.
        
        Args:
            solution_composition: Dictionary of species and concentrations
            save_plot: Whether to save the plot
            
        Returns:
            matplotlib Figure object
        """
        if not self.engine:
            print("❌ No engine available for charge balance calculation")
            return None
        
        try:
            charge_balance = self.engine.calculate_charge_balance(solution_composition)
            total_positive, total_negative, net_charge = charge_balance
        except Exception as e:
            print(f"Warning: Error calculating charge balance: {e}")
            return None
        
        # Create the plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Plot 1: Charge balance pie chart
        charges = [total_positive, total_negative]
        labels = ['Positive Charge', 'Negative Charge']
        colors = ['#ff9999', '#66b3ff']
        
        ax1.pie(charges, labels=labels, colors=colors, autopct='%1.2f%%', startangle=90)
        ax1.set_title('Charge Balance Distribution', fontsize=14, fontweight='bold')
        
        # Plot 2: Net charge bar
        ax2.bar(['Net Charge'], [abs(net_charge)], 
                color='green' if abs(net_charge) < 1e-6 else 'red', alpha=0.7)
        ax2.set_ylabel('Net Charge (eq/L)', fontsize=12)
        ax2.set_title('Net Charge Balance', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # Add text annotation
        ax2.text(0, abs(net_charge) + max(abs(net_charge) * 0.1, 1e-7), 
                f'{net_charge:.2e} eq/L', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        
        if save_plot:
            filename = f"charge_balance.png"
            plt.savefig(os.path.join(self.output_dir, filename), dpi=300, bbox_inches='tight')
            print(f"📊 Saved charge balance plot: {filename}")
        
        return fig
    
    def plot_complex_formation(self, free_ions: Dict[str, float],
                              activity_coeffs: Dict[str, float],
                              save_plot: bool = True) -> plt.Figure:
        """
        Plot complex formation results.
        
        Args:
            free_ions: Dictionary of free ion concentrations
            activity_coeffs: Dictionary of activity coefficients
            save_plot: Whether to save the plot
            
        Returns:
            matplotlib Figure object
        """
        if not self.engine:
            print("❌ No engine available for complex formation calculation")
            return None
        
        try:
            complex_result = self.engine.calculate_all_complexes(
                free_ions, activity_coeffs, self.engine.complexes, 25.0
            )
        except Exception as e:
            print(f"Warning: Error calculating complex formation: {e}")
            return None
        
        if not complex_result:
            print("No complexes formed under these conditions")
            return None
        
        # Filter out zero concentrations
        significant_complexes = {k: v for k, v in complex_result.items() if v > 1e-10}
        
        if not significant_complexes:
            print("No significant complexes formed")
            return None
        
        # Create the plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Plot 1: Complex concentrations
        complex_names = list(significant_complexes.keys())
        complex_concentrations = list(significant_complexes.values())
        
        bars = ax1.bar(range(len(complex_names)), complex_concentrations, 
                       color=self.colors[:len(complex_names)], alpha=0.8)
        ax1.set_xlabel('Complexes', fontsize=12)
        ax1.set_ylabel('Concentration (mol/L)', fontsize=12)
        ax1.set_title('Complex Formation Results', fontsize=14, fontweight='bold')
        ax1.set_xticks(range(len(complex_names)))
        ax1.set_xticklabels(complex_names, rotation=45, ha='right')
        ax1.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar, conc in zip(bars, complex_concentrations):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{conc:.2e}', ha='center', va='bottom', fontsize=8)
        
        # Plot 2: Pie chart of complex distribution
        total_complex_conc = sum(significant_complexes.values())
        if total_complex_conc > 0:
            percentages = [conc / total_complex_conc * 100 for conc in complex_concentrations]
            
            ax2.pie(percentages, labels=complex_names, autopct='%1.1f%%', startangle=90)
            ax2.set_title('Complex Distribution', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        if save_plot:
            filename = f"complex_formation.png"
            plt.savefig(os.path.join(self.output_dir, filename), dpi=300, bbox_inches='tight')
            print(f"📊 Saved complex formation plot: {filename}")
        
        return fig
    
    def plot_performance_monitoring(self, save_plot: bool = True) -> plt.Figure:
        """
        Plot performance monitoring statistics.
        
        Args:
            save_plot: Whether to save the plot
            
        Returns:
            matplotlib Figure object
        """
        if not self.engine or not hasattr(self.engine, 'get_performance_stats'):
            print("❌ No performance monitoring available")
            return None
        
        try:
            performance_stats = self.engine.get_performance_stats()
            calculation_history = self.engine.get_calculation_history()
        except Exception as e:
            print(f"Warning: Error getting performance stats: {e}")
            return None
        
        # Create the plot
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot 1: Performance metrics
        metrics = ['total_calculations', 'average_execution_time', 'cache_hits', 'cache_misses']
        values = [performance_stats.get(metric, 0) for metric in metrics]
        
        bars = ax1.bar(metrics, values, color=self.colors[:len(metrics)], alpha=0.8)
        ax1.set_title('Performance Metrics', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Value', fontsize=12)
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value:.2f}', ha='center', va='bottom')
        
        # Plot 2: Execution time over time (if history available)
        if calculation_history:
            timestamps = [datetime.fromisoformat(entry['timestamp']) for entry in calculation_history]
            execution_times = [entry['execution_time'] for entry in calculation_history]
            
            ax2.plot(timestamps, execution_times, 'o-', linewidth=2, markersize=6)
            ax2.set_title('Execution Time Over Time', fontsize=14, fontweight='bold')
            ax2.set_ylabel('Execution Time (s)', fontsize=12)
            ax2.grid(True, alpha=0.3)
            ax2.tick_params(axis='x', rotation=45)
        
        # Plot 3: Input species count distribution
        if calculation_history:
            input_counts = [entry['input_species_count'] for entry in calculation_history]
            ax3.hist(input_counts, bins=min(10, len(input_counts)), alpha=0.7, color='skyblue')
            ax3.set_title('Input Species Count Distribution', fontsize=14, fontweight='bold')
            ax3.set_xlabel('Number of Input Species', fontsize=12)
            ax3.set_ylabel('Frequency', fontsize=12)
            ax3.grid(True, alpha=0.3)
        
        # Plot 4: Activity model usage
        if calculation_history:
            activity_models = [entry.get('activity_model', 'unknown') for entry in calculation_history]
            model_counts = pd.Series(activity_models).value_counts()
            
            ax4.pie(model_counts.values, labels=model_counts.index, autopct='%1.1f%%', startangle=90)
            ax4.set_title('Activity Model Usage', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        if save_plot:
            filename = f"performance_monitoring.png"
            plt.savefig(os.path.join(self.output_dir, filename), dpi=300, bbox_inches='tight')
            print(f"📊 Saved performance monitoring plot: {filename}")
        
        return fig
    
    def create_comprehensive_dashboard(self, sample_data: Dict[str, float],
                                     pH: float = 7.0, temperature: float = 25.0,
                                     save_plots: bool = True) -> Dict[str, plt.Figure]:
        """
        Create a comprehensive dashboard with all visualizations.
        
        Args:
            sample_data: Sample solution composition
            pH: pH value for calculations
            temperature: Temperature in Celsius
            save_plots: Whether to save all plots
            
        Returns:
            Dictionary of figure objects
        """
        print("🎨 Creating comprehensive geochemical dashboard...")
        
        figures = {}
        
        # 1. Speciation diagrams for common acids
        acids = ['H2CO3', 'H3PO4', 'H2S', 'HCN']
        for acid in acids:
            try:
                fig = self.plot_speciation_diagram(acid, save_plot=save_plots)
                if fig:
                    figures[f'speciation_{acid}'] = fig
            except Exception as e:
                print(f"Warning: Could not create speciation diagram for {acid}: {e}")
        
        # 2. Activity coefficients comparison
        try:
            fig = self.plot_activity_coefficients_comparison(sample_data, save_plot=save_plots)
            if fig:
                figures['activity_coefficients'] = fig
        except Exception as e:
            print(f"Warning: Could not create activity coefficients plot: {e}")
        
        # 3. Temperature effects
        try:
            fig = self.plot_temperature_effects(pH, save_plot=save_plots)
            if fig:
                figures['temperature_effects'] = fig
        except Exception as e:
            print(f"Warning: Could not create temperature effects plot: {e}")
        
        # 4. Charge balance
        try:
            fig = self.plot_charge_balance(sample_data, save_plot=save_plots)
            if fig:
                figures['charge_balance'] = fig
        except Exception as e:
            print(f"Warning: Could not create charge balance plot: {e}")
        
        # 5. Complex formation
        try:
            # Use sample activity coefficients
            activity_coeffs = {species: 0.8 for species in sample_data.keys()}
            fig = self.plot_complex_formation(sample_data, activity_coeffs, save_plot=save_plots)
            if fig:
                figures['complex_formation'] = fig
        except Exception as e:
            print(f"Warning: Could not create complex formation plot: {e}")
        
        # 6. Performance monitoring
        try:
            fig = self.plot_performance_monitoring(save_plot=save_plots)
            if fig:
                figures['performance_monitoring'] = fig
        except Exception as e:
            print(f"Warning: Could not create performance monitoring plot: {e}")
        
        print(f"✅ Created {len(figures)} visualization plots")
        return figures
    
    def show_all_plots(self, figures: Dict[str, plt.Figure]):
        """Display all plots."""
        for name, fig in figures.items():
            plt.figure(fig.number)
            plt.show()


def main():
    """Main function to demonstrate visualization capabilities."""
    print("🎨 GEOCHEMICAL VISUALIZATION SYSTEM")
    print("="*50)
    
    # Initialize engine
    try:
        engine = OptimizedEngine()
        print("✅ Engine initialized successfully")
    except Exception as e:
        print(f"❌ Engine initialization failed: {e}")
        return
    
    # Initialize visualizer
    visualizer = GeochemicalVisualizer(engine)
    
    # Sample data for visualization
    sample_data = {
        "Na+": 0.004,      # 100 mg/L
        "Ca++": 0.001,     # 50 mg/L
        "Mg++": 0.001,     # 25 mg/L
        "Cl-": 0.004,      # 150 mg/L
        "SO4--": 0.0008,   # 75 mg/L
        "HCO3-": 0.003     # 200 mg/L
    }
    
    # Create comprehensive dashboard
    figures = visualizer.create_comprehensive_dashboard(sample_data)
    
    print(f"\n📊 Created {len(figures)} visualization plots:")
    for name in figures.keys():
        print(f"   ✓ {name}")
    
    print(f"\n📁 Plots saved in: {visualizer.output_dir}")
    print("🎉 Visualization system ready!")


if __name__ == "__main__":
    main() 