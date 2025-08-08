#!/usr/bin/env python3
"""
Demo Script for Visualization Enhancement
========================================

This script demonstrates the enhanced visualization capabilities
for the geochemical engine.
"""

import sys
import os
import numpy as np

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from gui.visualization_enhancement import VisualizationEnhancement
    from engine_optimized import OptimizedEngine
    print("✅ Successfully imported visualization enhancement system")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)


def demo_speciation_diagrams():
    """Demonstrate speciation diagrams."""
    print("\n🔬 DEMO: Speciation Diagrams")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = VisualizationEnhancement(engine=engine)
    
    # Create speciation diagrams for different acids
    acids = ['H2CO3', 'H3PO4', 'H2S', 'HCN']
    
    for acid in acids:
        print(f"📊 Creating speciation diagram for {acid}...")
        try:
            canvas = visualizer.create_speciation_diagram(
                acid_name=acid,
                pH_range=(0, 14),
                total_conc=0.001,
                temperature=25.0
            )
            if canvas:
                print(f"✅ Successfully created speciation diagram for {acid}")
                # Save the plot
                canvas.figure.savefig(f"speciation_{acid}.png", dpi=300, bbox_inches='tight')
                print(f"📁 Saved: speciation_{acid}.png")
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
    visualizer = VisualizationEnhancement(engine=engine)
    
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
        canvas = visualizer.create_activity_coefficients_comparison(
            species=sample_data,
            ionic_strength=0.1
        )
        if canvas:
            print("✅ Successfully created activity coefficient comparison")
            # Save the plot
            canvas.figure.savefig("activity_coefficients_comparison.png", dpi=300, bbox_inches='tight')
            print("📁 Saved: activity_coefficients_comparison.png")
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
    visualizer = VisualizationEnhancement(engine=engine)
    
    print("📊 Creating temperature effects plot...")
    try:
        canvas = visualizer.create_temperature_effects_plot(
            pH=7.0,
            temperature_range=(0, 100)
        )
        if canvas:
            print("✅ Successfully created temperature effects plot")
            # Save the plot
            canvas.figure.savefig("temperature_effects.png", dpi=300, bbox_inches='tight')
            print("📁 Saved: temperature_effects.png")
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
    visualizer = VisualizationEnhancement(engine=engine)
    
    # Sample solution composition
    solution_composition = {
        "Na+": 0.004, "Ca++": 0.001, "Mg++": 0.001, "K+": 0.0003,
        "Cl-": 0.004, "SO4--": 0.0008, "HCO3-": 0.003,
        "Fe+++": 0.00001, "Al+++": 0.000074, "Cu++": 0.00001, "Zn++": 0.000005
    }
    
    print("📊 Creating charge balance visualization...")
    try:
        canvas = visualizer.create_charge_balance_plot(
            solution_composition=solution_composition
        )
        if canvas:
            print("✅ Successfully created charge balance visualization")
            # Save the plot
            canvas.figure.savefig("charge_balance.png", dpi=300, bbox_inches='tight')
            print("📁 Saved: charge_balance.png")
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
    visualizer = VisualizationEnhancement(engine=engine)
    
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
        canvas = visualizer.create_complex_formation_plot(
            free_ions=free_ions,
            activity_coeffs=activity_coeffs
        )
        if canvas:
            print("✅ Successfully created complex formation visualization")
            # Save the plot
            canvas.figure.savefig("complex_formation.png", dpi=300, bbox_inches='tight')
            print("📁 Saved: complex_formation.png")
        else:
            print("❌ Failed to create complex formation visualization")
    except Exception as e:
        print(f"❌ Error creating complex formation visualization: {e}")


def demo_comprehensive_dashboard():
    """Demonstrate comprehensive dashboard creation."""
    print("\n🔬 DEMO: Comprehensive Dashboard")
    print("="*40)
    
    # Initialize engine and visualizer
    engine = OptimizedEngine()
    visualizer = VisualizationEnhancement(engine=engine)
    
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
        canvases = visualizer.create_comprehensive_dashboard(
            sample_data=sample_data,
            pH=7.0,
            temperature=25.0
        )
        
        print(f"✅ Successfully created {len(canvases)} visualization canvases:")
        for name in canvases.keys():
            print(f"   ✓ {name}")
        
        # Save all canvases
        for name, canvas in canvases.items():
            try:
                canvas.figure.savefig(f"{name}.png", dpi=300, bbox_inches='tight')
                print(f"📁 Saved: {name}.png")
            except Exception as e:
                print(f"❌ Error saving {name}: {e}")
        
    except Exception as e:
        print(f"❌ Error creating comprehensive dashboard: {e}")


def main():
    """Run all visualization demos."""
    print("🎨 VISUALIZATION ENHANCEMENT DEMO")
    print("="*50)
    
    # Run individual demos
    demo_speciation_diagrams()
    demo_activity_coefficients()
    demo_temperature_effects()
    demo_charge_balance()
    demo_complex_formation()
    
    # Run comprehensive dashboard demo
    demo_comprehensive_dashboard()
    
    print("\n🎉 All visualization demos completed!")
    print("📁 Check the current directory for all generated plots")


if __name__ == "__main__":
    main() 