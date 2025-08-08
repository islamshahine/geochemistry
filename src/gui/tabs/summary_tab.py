#!/usr/bin/env python3
"""
Summary Tab
==========

Displays comprehensive summary results in a single, well-organized edit box including:
- Basic parameters
- Ionic strength and activity coefficients
- Mass balance
- Performance metrics
- Key results summary
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
import time


class SummaryTab(QWidget):
    """Summary tab for displaying comprehensive overview results in a single organized view."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the summary tab UI with a single comprehensive edit box."""
        layout = QVBoxLayout()
        
        # Create scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Main widget for scroll area
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # Create single comprehensive summary section
        main_layout.addWidget(self.create_comprehensive_summary_section())
        
        # Add stretch
        main_layout.addStretch()
        
        main_widget.setLayout(main_layout)
        scroll.setWidget(main_widget)
        layout.addWidget(scroll)
        
        self.setLayout(layout)
        
    def create_comprehensive_summary_section(self):
        """Create comprehensive summary section with single edit box."""
        group_box = QGroupBox("Comprehensive Summary")
        layout = QVBoxLayout()
        
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        self.summary_text.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                padding: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
                line-height: 1.4;
                color: #212529;
            }
        """)
        
        # Set minimum height for better visibility
        self.summary_text.setMinimumHeight(600)
        
        layout.addWidget(self.summary_text)
        
        group_box.setLayout(layout)
        return group_box
        
    def update_results(self, results):
        """Update the comprehensive summary with new results."""
        if not results:
            self.clear_results()
            return
            
        # Generate comprehensive summary
        summary_text = self.generate_comprehensive_summary(results)
        self.summary_text.setPlainText(summary_text)
        
    def generate_comprehensive_summary(self, results):
        """Generate comprehensive summary text."""
        lines = []
        
        # Header
        lines.append("=" * 80)
        lines.append("                    GEOCHEMICAL ENGINE SUMMARY REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        # 1. BASIC INFORMATION
        lines.append("1. BASIC INFORMATION")
        lines.append("-" * 40)
        basic_info = self.format_basic_info(results)
        lines.extend(basic_info.split('\n'))
        lines.append("")
        
        # 2. IONIC STRENGTH & ACTIVITY
        lines.append("2. IONIC STRENGTH & ACTIVITY COEFFICIENTS")
        lines.append("-" * 40)
        ionic_info = self.format_ionic_strength(results)
        lines.extend(ionic_info.split('\n'))
        lines.append("")
        
        # 3. MASS BALANCE
        lines.append("3. MASS BALANCE")
        lines.append("-" * 40)
        mass_balance_info = self.format_mass_balance(results)
        lines.extend(mass_balance_info.split('\n'))
        lines.append("")
        
        # 4. KEY RESULTS SUMMARY
        lines.append("4. KEY RESULTS SUMMARY")
        lines.append("-" * 40)
        key_results = self.format_key_results_summary(results)
        lines.extend(key_results)
        lines.append("")
        
        # 5. PERFORMANCE METRICS
        lines.append("5. PERFORMANCE METRICS")
        lines.append("-" * 40)
        performance_info = self.format_performance(results)
        lines.extend(performance_info.split('\n'))
        lines.append("")
        
        # Footer
        lines.append("=" * 80)
        lines.append("End of Summary Report")
        lines.append("=" * 80)
        
        return "\n".join(lines)
        
    def format_basic_info(self, results):
        """Format basic information."""
        lines = []
        
        # Input parameters
        if 'input_data' in results:
            input_data = results['input_data']
            lines.append(f"pH:                    {input_data.get('pH', 'N/A'):.2f}")
            lines.append(f"Temperature:            {input_data.get('temperature', 'N/A'):.1f} °C")
            lines.append(f"Activity Model:         {input_data.get('activity_model', 'N/A')}")
            lines.append(f"Engine Type:            {input_data.get('engine', 'N/A')}")
            lines.append("")
            
            # Species count and input concentrations
            totals = input_data.get('totals', {})
            lines.append(f"Input Species Count:    {len(totals)}")
            lines.append("")
            
            if totals:
                lines.append("Input Concentrations (mol/L):")
                # Sort by concentration (highest first)
                sorted_totals = sorted(totals.items(), key=lambda x: x[1], reverse=True)
                for species, conc in sorted_totals:
                    if conc > 0:
                        lines.append(f"  {species:<12} {conc:.6f}")
        else:
            # Try to extract from other sources
            pH = results.get('pH', 'N/A')
            temperature = results.get('temperature', 'N/A')
            activity_model = results.get('activity_model', 'N/A')
            engine = results.get('engine', 'N/A')
            
            lines.append(f"pH:                    {pH}")
            lines.append(f"Temperature:            {temperature}")
            lines.append(f"Activity Model:         {activity_model}")
            lines.append(f"Engine Type:            {engine}")
            lines.append("")
            
            # Try to get totals from free_ions or other sources
            totals = results.get('totals', {})
            if not totals and 'free_ions' in results:
                totals = results['free_ions']  # Use free ions as fallback
            
            lines.append(f"Input Species Count:    {len(totals)}")
            lines.append("")
            
            if totals:
                lines.append("Input Concentrations (mol/L):")
                # Sort by concentration (highest first)
                sorted_totals = sorted(totals.items(), key=lambda x: x[1], reverse=True)
                for species, conc in sorted_totals:
                    if conc > 0:
                        lines.append(f"  {species:<12} {conc:.6f}")
            else:
                lines.append("No concentration data available")
        
        return "\n".join(lines)
        
    def format_ionic_strength(self, results):
        """Format ionic strength information."""
        lines = []
        
        # Try different possible keys for ionic strength
        ionic_strength = results.get('ionic_strength')
        if not ionic_strength:
            ionic_strength = results.get('I', 0)  # Alternative key
        
        if ionic_strength is not None:
            lines.append(f"Ionic Strength:         {ionic_strength:.6f}")
            lines.append("")
            
            # Activity coefficients for major species
            activity_coeffs = results.get('activity_coefficients', {})
            if not activity_coeffs:
                activity_coeffs = results.get('activity_coeffs', {})  # Alternative key
            
            if activity_coeffs:
                lines.append("Activity Coefficients (major species):")
                lines.append("")
                
                # Define major species in order of importance
                major_species = ['Ca++', 'Mg++', 'Na+', 'K+', 'Cl-', 'SO4--', 'HCO3-', 'CO3--', 'PO4---', 'F-']
                
                for species in major_species:
                    if species in activity_coeffs:
                        gamma = activity_coeffs[species]
                        lines.append(f"  {species:<12} {gamma:.4f}")
                
                # Show count of all activity coefficients
                total_coeffs = len(activity_coeffs)
                lines.append("")
                lines.append(f"Total Activity Coefficients: {total_coeffs}")
            else:
                lines.append("No activity coefficients available")
        else:
            lines.append("Ionic strength data not available")
        
        return "\n".join(lines)
        
    def format_mass_balance(self, results):
        """Format mass balance information."""
        lines = []
        
        mass_balances = results.get('mass_balances', {})
        
        if mass_balances:
            lines.append("Mass Balance Summary:")
            lines.append("")
            
            # Sort by total concentration (highest first)
            sorted_balances = sorted(mass_balances.items(), 
                                   key=lambda x: x[1].get('total', 0) if isinstance(x[1], dict) else 0, 
                                   reverse=True)
            
            for element, data in sorted_balances:
                if isinstance(data, dict):
                    total = data.get('total', 0)
                    free = data.get('free', 0)
                    complexed = data.get('complexed', 0)
                    precipitated = data.get('precipitated', 0)
                    
                    lines.append(f"{element}:")
                    lines.append(f"  Total Input:     {total:.6f}")
                    lines.append(f"  Free Ion:        {free:.6f}")
                    lines.append(f"  Complexed:       {complexed:.6f}")
                    lines.append(f"  Precipitated:    {precipitated:.6f}")
                    
                    # Check balance
                    calculated_total = free + complexed + precipitated
                    balance_error = abs(total - calculated_total)
                    if balance_error > 1e-10:
                        lines.append(f"  ⚠️  Balance Error: {balance_error:.2e}")
                    else:
                        lines.append(f"  ✓ Balance OK")
                    lines.append("")
        else:
            # Try to create a simple mass balance from available data
            lines.append("Mass Balance Summary (Simplified):")
            lines.append("")
            
            free_ions = results.get('free_ions', {})
            complexes = results.get('complex_concentrations', {})
            precip_results = results.get('precipitation_results', {})
            
            if free_ions:
                lines.append("Free Ions (mol/L):")
                # Sort by concentration
                sorted_free = sorted(free_ions.items(), key=lambda x: x[1], reverse=True)
                for species, conc in sorted_free[:10]:  # Show top 10
                    if conc > 0:
                        lines.append(f"  {species:<12} {conc:.6f}")
                lines.append("")
            
            if complexes:
                lines.append("Complexes (mol/L):")
                # Sort by concentration
                sorted_complexes = sorted(complexes.items(), key=lambda x: x[1], reverse=True)
                for complex_name, conc in sorted_complexes[:10]:  # Show top 10
                    if conc > 0:
                        lines.append(f"  {complex_name:<20} {conc:.6f}")
                lines.append("")
            
            if precip_results:
                lines.append("Precipitation Status:")
                saturated_count = sum(1 for v in precip_results.values() 
                                   if isinstance(v, dict) and 'saturated' in v.get('status', '').lower())
                lines.append(f"  Saturated Minerals: {saturated_count}")
        
        return "\n".join(lines)
        
    def format_key_results_summary(self, results):
        """Format key results summary section."""
        lines = []
        lines.append("KEY RESULTS SUMMARY")
        lines.append("-" * 40)
        
        # Basic results
        if 'speciation' in results:
            speciation = results['speciation']
            total_species = len([s for s in speciation.values() if s > 0])
            lines.append(f"Total Species:           {total_species}")
        
        if 'complexes' in results:
            complexes = results['complexes']
            total_complexes = len([c for c in complexes.values() if c > 0])
            lines.append(f"Total Complexes:         {total_complexes}")
        
        if 'precipitation' in results:
            precip = results['precipitation']
            saturated_minerals = len([p for p in precip.values() if p.get('saturated', False)])
            lines.append(f"Saturated Minerals:      {saturated_minerals}")
        
        # Physical properties section
        lines.append("")
        lines.append("PHYSICAL PROPERTIES")
        lines.append("-" * 40)
        
        # Get conductivity result for physical properties
        if 'conductivity_result' in results:
            cond_result = results['conductivity_result']
            if isinstance(cond_result, dict) and 'summary' in cond_result:
                summary = cond_result['summary']
                
                # Temperature
                temperature = summary.get('temperature', 25.0)
                lines.append(f"Temperature:             {temperature:.1f}°C")
                
                # Viscosity
                viscosity = summary.get('water_viscosity_cp', 0.890)
                lines.append(f"Viscosity:               {viscosity:.3f} cP")
                
                # Density
                density = summary.get('water_density_g_ml', 0.9970)
                lines.append(f"Density:                 {density:.4f} g/mL")
                
                # Dielectric constant
                dielectric = summary.get('dielectric_constant', 78.4)
                lines.append(f"Dielectric Constant (ε): {dielectric:.1f}")
                
                # TDS
                tds = summary.get('tds', 0.0)
                lines.append(f"TDS:                     {tds:.1f} mg/L")
                
                # Conductivity
                conductivity = summary.get('total_conductivity', 0.0)
                lines.append(f"Conductivity:            {conductivity:.1f} μS/cm")
            else:
                # Fallback if no summary data
                lines.append("Temperature:             --°C")
                lines.append("Viscosity:               -- cP")
                lines.append("Density:                 -- g/mL")
                lines.append("Dielectric Constant (ε): --")
                lines.append("TDS:                     -- mg/L")
                lines.append("Conductivity:            -- μS/cm")
        else:
            # No conductivity data
            lines.append("Temperature:             --°C")
            lines.append("Viscosity:               -- cP")
            lines.append("Density:                 -- g/mL")
            lines.append("Dielectric Constant (ε): --")
            lines.append("TDS:                     -- mg/L")
            lines.append("Conductivity:            -- μS/cm")
        
        # Ionic strength and activity
        lines.append("")
        lines.append("SOLUTION PROPERTIES")
        lines.append("-" * 40)
        
        if 'ionic_strength' in results:
            ionic_strength = results['ionic_strength']
            lines.append(f"Ionic Strength:           {ionic_strength:.3f} M")
        
        if 'activity_coefficients' in results:
            activity_coeffs = results['activity_coefficients']
            if activity_coeffs:
                avg_activity = sum(activity_coeffs.values()) / len(activity_coeffs)
                lines.append(f"Average Activity Coeff:   {avg_activity:.3f}")
        
        return lines
        
    def format_performance(self, results):
        """Format performance metrics."""
        lines = []
        
        performance = results.get('performance', {})
        
        if performance:
            calculation_time = performance.get('calculation_time', 0)
            memory_usage = performance.get('memory_usage', 'N/A')
            convergence = performance.get('convergence', 'N/A')
            
            lines.append(f"Calculation Time:        {calculation_time:.3f} seconds")
            lines.append(f"Memory Usage:            {memory_usage}")
            lines.append(f"Convergence:             {convergence}")
            lines.append("")
        else:
            # Try to extract from other sources
            calculation_time = results.get('calculation_time', 0)
            if calculation_time:
                lines.append(f"Calculation Time:        {calculation_time:.3f} seconds")
                lines.append("")
            else:
                lines.append("Performance data not available")
                lines.append("")
        
        # Engine-specific information
        engine_info = results.get('engine_info', {})
        if engine_info:
            lines.append("Engine Information:")
            lines.append(f"  Engine Type:           {engine_info.get('type', 'N/A')}")
            lines.append(f"  Solver Used:           {engine_info.get('solver', 'N/A')}")
            lines.append(f"  Iterations:            {engine_info.get('iterations', 'N/A')}")
        else:
            # Try to extract engine info from other sources
            engine_type = results.get('engine', 'N/A')
            if engine_type != 'N/A':
                lines.append("Engine Information:")
                lines.append(f"  Engine Type:           {engine_type}")
        
        return "\n".join(lines)
        
    def clear_results(self):
        """Clear the summary display."""
        self.summary_text.clear() 
            if free_ions:
                lines.append("Free Ions (mol/L):")
                # Sort by concentration
                sorted_free = sorted(free_ions.items(), key=lambda x: x[1], reverse=True)
                for species, conc in sorted_free[:10]:  # Show top 10
                    if conc > 0:
                        lines.append(f"  {species:<12} {conc:.6f}")
                lines.append("")
            
            if complexes:
                lines.append("Complexes (mol/L):")
                # Sort by concentration
                sorted_complexes = sorted(complexes.items(), key=lambda x: x[1], reverse=True)
                for complex_name, conc in sorted_complexes[:10]:  # Show top 10
                    if conc > 0:
                        lines.append(f"  {complex_name:<20} {conc:.6f}")
                lines.append("")
            
            if precip_results:
                lines.append("Precipitation Status:")
                saturated_count = sum(1 for v in precip_results.values() 
                                   if isinstance(v, dict) and 'saturated' in v.get('status', '').lower())
                lines.append(f"  Saturated Minerals: {saturated_count}")
        
        return "\n".join(lines)
        
    def format_key_results_summary(self, results):
        """Format key results summary section."""
        lines = []
        lines.append("KEY RESULTS SUMMARY")
        lines.append("-" * 40)
        
        # Basic results
        if 'speciation' in results:
            speciation = results['speciation']
            total_species = len([s for s in speciation.values() if s > 0])
            lines.append(f"Total Species:           {total_species}")
        
        if 'complexes' in results:
            complexes = results['complexes']
            total_complexes = len([c for c in complexes.values() if c > 0])
            lines.append(f"Total Complexes:         {total_complexes}")
        
        if 'precipitation' in results:
            precip = results['precipitation']
            saturated_minerals = len([p for p in precip.values() if p.get('saturated', False)])
            lines.append(f"Saturated Minerals:      {saturated_minerals}")
        
        # Physical properties section
        lines.append("")
        lines.append("PHYSICAL PROPERTIES")
        lines.append("-" * 40)
        
        # Get conductivity result for physical properties
        if 'conductivity_result' in results:
            cond_result = results['conductivity_result']
            if isinstance(cond_result, dict) and 'summary' in cond_result:
                summary = cond_result['summary']
                
                # Temperature
                temperature = summary.get('temperature', 25.0)
                lines.append(f"Temperature:             {temperature:.1f}°C")
                
                # Viscosity
                viscosity = summary.get('water_viscosity_cp', 0.890)
                lines.append(f"Viscosity:               {viscosity:.3f} cP")
                
                # Density
                density = summary.get('water_density_g_ml', 0.9970)
                lines.append(f"Density:                 {density:.4f} g/mL")
                
                # Dielectric constant
                dielectric = summary.get('dielectric_constant', 78.4)
                lines.append(f"Dielectric Constant (ε): {dielectric:.1f}")
                
                # TDS
                tds = summary.get('tds', 0.0)
                lines.append(f"TDS:                     {tds:.1f} mg/L")
                
                # Conductivity
                conductivity = summary.get('total_conductivity', 0.0)
                lines.append(f"Conductivity:            {conductivity:.1f} μS/cm")
            else:
                # Fallback if no summary data
                lines.append("Temperature:             --°C")
                lines.append("Viscosity:               -- cP")
                lines.append("Density:                 -- g/mL")
                lines.append("Dielectric Constant (ε): --")
                lines.append("TDS:                     -- mg/L")
                lines.append("Conductivity:            -- μS/cm")
        else:
            # No conductivity data
            lines.append("Temperature:             --°C")
            lines.append("Viscosity:               -- cP")
            lines.append("Density:                 -- g/mL")
            lines.append("Dielectric Constant (ε): --")
            lines.append("TDS:                     -- mg/L")
            lines.append("Conductivity:            -- μS/cm")
        
        # Ionic strength and activity
        lines.append("")
        lines.append("SOLUTION PROPERTIES")
        lines.append("-" * 40)
        
        if 'ionic_strength' in results:
            ionic_strength = results['ionic_strength']
            lines.append(f"Ionic Strength:           {ionic_strength:.3f} M")
        
        if 'activity_coefficients' in results:
            activity_coeffs = results['activity_coefficients']
            if activity_coeffs:
                avg_activity = sum(activity_coeffs.values()) / len(activity_coeffs)
                lines.append(f"Average Activity Coeff:   {avg_activity:.3f}")
        
        return lines
        
    def format_performance(self, results):
        """Format performance metrics."""
        lines = []
        
        performance = results.get('performance', {})
        
        if performance:
            calculation_time = performance.get('calculation_time', 0)
            memory_usage = performance.get('memory_usage', 'N/A')
            convergence = performance.get('convergence', 'N/A')
            
            lines.append(f"Calculation Time:        {calculation_time:.3f} seconds")
            lines.append(f"Memory Usage:            {memory_usage}")
            lines.append(f"Convergence:             {convergence}")
            lines.append("")
        else:
            # Try to extract from other sources
            calculation_time = results.get('calculation_time', 0)
            if calculation_time:
                lines.append(f"Calculation Time:        {calculation_time:.3f} seconds")
                lines.append("")
            else:
                lines.append("Performance data not available")
                lines.append("")
        
        # Engine-specific information
        engine_info = results.get('engine_info', {})
        if engine_info:
            lines.append("Engine Information:")
            lines.append(f"  Engine Type:           {engine_info.get('type', 'N/A')}")
            lines.append(f"  Solver Used:           {engine_info.get('solver', 'N/A')}")
            lines.append(f"  Iterations:            {engine_info.get('iterations', 'N/A')}")
        else:
            # Try to extract engine info from other sources
            engine_type = results.get('engine', 'N/A')
            if engine_type != 'N/A':
                lines.append("Engine Information:")
                lines.append(f"  Engine Type:           {engine_type}")
        
        return "\n".join(lines)
        
    def clear_results(self):
        """Clear the summary display."""
        self.summary_text.clear() 
            if free_ions:
                lines.append("Free Ions (mol/L):")
                # Sort by concentration
                sorted_free = sorted(free_ions.items(), key=lambda x: x[1], reverse=True)
                for species, conc in sorted_free[:10]:  # Show top 10
                    if conc > 0:
                        lines.append(f"  {species:<12} {conc:.6f}")
                lines.append("")
            
            if complexes:
                lines.append("Complexes (mol/L):")
                # Sort by concentration
                sorted_complexes = sorted(complexes.items(), key=lambda x: x[1], reverse=True)
                for complex_name, conc in sorted_complexes[:10]:  # Show top 10
                    if conc > 0:
                        lines.append(f"  {complex_name:<20} {conc:.6f}")
                lines.append("")
            
            if precip_results:
                lines.append("Precipitation Status:")
                saturated_count = sum(1 for v in precip_results.values() 
                                   if isinstance(v, dict) and 'saturated' in v.get('status', '').lower())
                lines.append(f"  Saturated Minerals: {saturated_count}")
        
        return "\n".join(lines)
        
    def format_key_results_summary(self, results):
        """Format key results summary section."""
        lines = []
        lines.append("KEY RESULTS SUMMARY")
        lines.append("-" * 40)
        
        # Basic results
        if 'speciation' in results:
            speciation = results['speciation']
            total_species = len([s for s in speciation.values() if s > 0])
            lines.append(f"Total Species:           {total_species}")
        
        if 'complexes' in results:
            complexes = results['complexes']
            total_complexes = len([c for c in complexes.values() if c > 0])
            lines.append(f"Total Complexes:         {total_complexes}")
        
        if 'precipitation' in results:
            precip = results['precipitation']
            saturated_minerals = len([p for p in precip.values() if p.get('saturated', False)])
            lines.append(f"Saturated Minerals:      {saturated_minerals}")
        
        # Physical properties section
        lines.append("")
        lines.append("PHYSICAL PROPERTIES")
        lines.append("-" * 40)
        
        # Get conductivity result for physical properties
        if 'conductivity_result' in results:
            cond_result = results['conductivity_result']
            if isinstance(cond_result, dict) and 'summary' in cond_result:
                summary = cond_result['summary']
                
                # Temperature
                temperature = summary.get('temperature', 25.0)
                lines.append(f"Temperature:             {temperature:.1f}°C")
                
                # Viscosity
                viscosity = summary.get('water_viscosity_cp', 0.890)
                lines.append(f"Viscosity:               {viscosity:.3f} cP")
                
                # Density
                density = summary.get('water_density_g_ml', 0.9970)
                lines.append(f"Density:                 {density:.4f} g/mL")
                
                # Dielectric constant
                dielectric = summary.get('dielectric_constant', 78.4)
                lines.append(f"Dielectric Constant (ε): {dielectric:.1f}")
                
                # TDS
                tds = summary.get('tds', 0.0)
                lines.append(f"TDS:                     {tds:.1f} mg/L")
                
                # Conductivity
                conductivity = summary.get('total_conductivity', 0.0)
                lines.append(f"Conductivity:            {conductivity:.1f} μS/cm")
            else:
                # Fallback if no summary data
                lines.append("Temperature:             --°C")
                lines.append("Viscosity:               -- cP")
                lines.append("Density:                 -- g/mL")
                lines.append("Dielectric Constant (ε): --")
                lines.append("TDS:                     -- mg/L")
                lines.append("Conductivity:            -- μS/cm")
        else:
            # No conductivity data
            lines.append("Temperature:             --°C")
            lines.append("Viscosity:               -- cP")
            lines.append("Density:                 -- g/mL")
            lines.append("Dielectric Constant (ε): --")
            lines.append("TDS:                     -- mg/L")
            lines.append("Conductivity:            -- μS/cm")
        
        # Ionic strength and activity
        lines.append("")
        lines.append("SOLUTION PROPERTIES")
        lines.append("-" * 40)
        
        if 'ionic_strength' in results:
            ionic_strength = results['ionic_strength']
            lines.append(f"Ionic Strength:           {ionic_strength:.3f} M")
        
        if 'activity_coefficients' in results:
            activity_coeffs = results['activity_coefficients']
            if activity_coeffs:
                avg_activity = sum(activity_coeffs.values()) / len(activity_coeffs)
                lines.append(f"Average Activity Coeff:   {avg_activity:.3f}")
        
        return lines
        
    def format_performance(self, results):
        """Format performance metrics."""
        lines = []
        
        performance = results.get('performance', {})
        
        if performance:
            calculation_time = performance.get('calculation_time', 0)
            memory_usage = performance.get('memory_usage', 'N/A')
            convergence = performance.get('convergence', 'N/A')
            
            lines.append(f"Calculation Time:        {calculation_time:.3f} seconds")
            lines.append(f"Memory Usage:            {memory_usage}")
            lines.append(f"Convergence:             {convergence}")
            lines.append("")
        else:
            # Try to extract from other sources
            calculation_time = results.get('calculation_time', 0)
            if calculation_time:
                lines.append(f"Calculation Time:        {calculation_time:.3f} seconds")
                lines.append("")
            else:
                lines.append("Performance data not available")
                lines.append("")
        
        # Engine-specific information
        engine_info = results.get('engine_info', {})
        if engine_info:
            lines.append("Engine Information:")
            lines.append(f"  Engine Type:           {engine_info.get('type', 'N/A')}")
            lines.append(f"  Solver Used:           {engine_info.get('solver', 'N/A')}")
            lines.append(f"  Iterations:            {engine_info.get('iterations', 'N/A')}")
        else:
            # Try to extract engine info from other sources
            engine_type = results.get('engine', 'N/A')
            if engine_type != 'N/A':
                lines.append("Engine Information:")
                lines.append(f"  Engine Type:           {engine_type}")
        
        return "\n".join(lines)
        
    def clear_results(self):
        """Clear the summary display."""
        self.summary_text.clear() 