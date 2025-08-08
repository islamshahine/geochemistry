#!/usr/bin/env python3
"""
Demo Script for Geochemical Visualization System
===============================================

This script demonstrates how to use the visualization system
to create professional-quality plots of geochemical data.
"""

import sys
import os
import numpy as np

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from visualization_system import GeochemicalVisualizer
    from engine_optimized import OptimizedEngine
    print("✅ Successfully imported visualization system")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)


def demo_speciation_diagrams():
    """Demonstrate speciation diagrams."""
    print("\n🔬 DEMO: Speciation Diagrams")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    # Create speciation diagrams for different acids
    acids = ['H2CO3', 'H3PO4', 'H2S', 'HCN']
    
    for acid in acids:
        print(f"📊 Creating speciation diagram for {acid}...")
        try:
            fig = visualizer.plot_speciation_diagram(
                acid_name=acid,
                pH_range=(0, 14),
                total_conc=0.001,
                temperature=25.0,
                save_plot=True
            )
            if fig:
                print(f"✅ Successfully created speciation diagram for {acid}")
            else:
                print(f"❌ Failed to create speciation diagram for {acid}")
        except Exception as e:
            print(f"❌ Error creating speciation diagram for {acid}: {e}")


def demo_activity_coefficients():
    """Demonstrate activity coefficient comparisons."""
    print("\n🔬 DEMO: Activity Coefficient Comparisons")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    # Sample solution composition
    sample_data = {
        "Na+": 0.004,      # 100 mg/L
        "Ca++": 0.001,     # 50 mg/L
        "Mg++": 0.001,     # 25 mg/L
        "Cl-": 0.004,      # 150 mg/L
        "SO4--": 0.0008,   # 75 mg/L
        "HCO3-": 0.003     # 200 mg/L
    }
    
    print("📊 Creating activity coefficient comparison...")
    try:
        fig = visualizer.plot_activity_coefficients_comparison(
            species=sample_data,
            ionic_strength=0.1,
            save_plot=True
        )
        if fig:
            print("✅ Successfully created activity coefficient comparison")
        else:
            print("❌ Failed to create activity coefficient comparison")
    except Exception as e:
        print(f"❌ Error creating activity coefficient comparison: {e}")


def demo_temperature_effects():
    """Demonstrate temperature effects visualization."""
    print("\n🔬 DEMO: Temperature Effects")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    print("📊 Creating temperature effects plot...")
    try:
        fig = visualizer.plot_temperature_effects(
            pH=7.0,
            temperature_range=(0, 100),
            save_plot=True
        )
        if fig:
            print("✅ Successfully created temperature effects plot")
        else:
            print("❌ Failed to create temperature effects plot")
    except Exception as e:
        print(f"❌ Error creating temperature effects plot: {e}")


def demo_charge_balance():
    """Demonstrate charge balance visualization."""
    print("\n🔬 DEMO: Charge Balance Visualization")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    # Sample solution composition
    solution_composition = {
        "Na+": 0.004, "Ca++": 0.001, "Mg++": 0.001, "K+": 0.0003,
        "Cl-": 0.004, "SO4--": 0.0008, "HCO3-": 0.003,
        "Fe+++": 0.00001, "Al+++": 0.000074, "Cu++": 0.00001, "Zn++": 0.000005
    }
    
    print("📊 Creating charge balance visualization...")
    try:
        fig = visualizer.plot_charge_balance(
            solution_composition=solution_composition,
            save_plot=True
        )
        if fig:
            print("✅ Successfully created charge balance visualization")
        else:
            print("❌ Failed to create charge balance visualization")
    except Exception as e:
        print(f"❌ Error creating charge balance visualization: {e}")


def demo_complex_formation():
    """Demonstrate complex formation visualization."""
    print("\n🔬 DEMO: Complex Formation Visualization")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    # Sample free ions and activity coefficients
    free_ions = {
        "Fe+++": 0.00001,   # Most Fe is hydrolyzed
        "Cu++": 0.00001,    # Most Cu is hydrolyzed
        "Zn++": 0.000005,   # Most Zn is hydrolyzed
        "Cl-": 0.004,
        "SO4--": 0.0008,
        "HCO3-": 0.003
    }
    
    activity_coeffs = {
        "Fe+++": 0.1, "Cu++": 0.2, "Zn++": 0.3,
        "Cl-": 0.8, "SO4--": 0.6, "HCO3-": 0.9
    }
    
    print("📊 Creating complex formation visualization...")
    try:
        fig = visualizer.plot_complex_formation(
            free_ions=free_ions,
            activity_coeffs=activity_coeffs,
            save_plot=True
        )
        if fig:
            print("✅ Successfully created complex formation visualization")
        else:
            print("❌ Failed to create complex formation visualization")
    except Exception as e:
        print(f"❌ Error creating complex formation visualization: {e}")


def demo_performance_monitoring():
    """Demonstrate performance monitoring visualization."""
    print("\n🔬 DEMO: Performance Monitoring Visualization")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    # Run some calculations to generate performance data
    print("🔄 Running sample calculations to generate performance data...")
    sample_data = {"Na+": 0.004, "Cl-": 0.004}
    
    for i in range(5):
        try:
            # Run some calculations
            engine.calculate_ionic_strength(sample_data)
            engine.calculate_all_activities(sample_data, 0.1, 'davies')
            engine.calculate_all_complexes(sample_data, {'Na+': 0.8, 'Cl-': 0.8}, engine.complexes)
            print(f"   Completed calculation {i+1}/5")
        except Exception as e:
            print(f"   Warning: Error in calculation {i+1}: {e}")
    
    print("📊 Creating performance monitoring visualization...")
    try:
        fig = visualizer.plot_performance_monitoring(save_plot=True)
        if fig:
            print("✅ Successfully created performance monitoring visualization")
        else:
            print("❌ Failed to create performance monitoring visualization")
    except Exception as e:
        print(f"❌ Error creating performance monitoring visualization: {e}")


def demo_comprehensive_dashboard():
    """Demonstrate comprehensive dashboard creation."""
    print("\n🔬 DEMO: Comprehensive Dashboard")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = GeochemicalVisualizer(engine)
    
    # Sample data for dashboard
    sample_data = {
        "Na+": 0.004,      # 100 mg/L
        "Ca++": 0.001,     # 50 mg/L
        "Mg++": 0.001,     # 25 mg/L
        "Cl-": 0.004,      # 150 mg/L
        "SO4--": 0.0008,   # 75 mg/L
        "HCO3-": 0.003     # 200 mg/L
    }
    
    print("🎨 Creating comprehensive geochemical dashboard...")
    try:
        figures = visualizer.create_comprehensive_dashboard(
            sample_data=sample_data,
            pH=7.0,
            temperature=25.0,
            save_plots=True
        )
        
        print(f"✅ Successfully created {len(figures)} visualization plots:")
        for name in figures.keys():
            print(f"   ✓ {name}")
        
        print(f"\n📁 All plots saved in: {visualizer.output_dir}")
        
    except Exception as e:
        print(f"❌ Error creating comprehensive dashboard: {e}")


def main():
    """Run all visualization demos."""
    print("🎨 GEOCHEMICAL VISUALIZATION DEMO")
    print("="*50)
    
    # Run individual demos
    demo_speciation_diagrams()
    demo_activity_coefficients()
    demo_temperature_effects()
    demo_charge_balance()
    demo_complex_formation()
    demo_performance_monitoring()
    
    # Run comprehensive dashboard demo
    demo_comprehensive_dashboard()
    
    print("\n🎉 All visualization demos completed!")
    print("📁 Check the 'visualization_output' directory for all generated plots")


if __name__ == "__main__":
    main() 