#!/usr/bin/env python3
"""
Fix the complexation method to handle hydroxide complexes properly
"""

import sys
import os
sys.path.append('src')

# Read the current speciation_engine.py
with open('src/engines/speciation_engine.py', 'r') as f:
    content = f.read()

# Add the missing methods after _calculate_pKw
pkw_method = '''    def _calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        return 14.0 - 0.003 * (temperature_c - 25.0)'''

new_methods = '''    def _calculate_pKw(self, temperature_c: float) -> float:
        """Calculate pKw at given temperature."""
        return 14.0 - 0.003 * (temperature_c - 25.0)

    def _calculate_oh_conc(self, pH: float, temperature_c: float = 25.0) -> float:
        """Calculate OH- concentration from pH and temperature."""
        pKw = self._calculate_pKw(temperature_c)
        return 10**(-(pKw - pH))

    def _calculate_metal_hydroxide_speciation(self, metal_ion: str, total_metal: float, pH: float, temperature_c: float = 25.0):
        """Calculate metal hydroxide speciation (from original engine)."""
        # Simplified metal hydroxide speciation
        H = 10**(-pH)
        OH = self._calculate_oh_conc(pH, temperature_c)
        
        # Example for Fe(OH)2
        if metal_ion == 'Fe++':
            Ksp = 10**(-15.1)  # Fe(OH)2 solubility product
            Fe_OH2_conc = Ksp / (OH**2)
            
            if total_metal > Fe_OH2_conc:
                precipitated = total_metal - Fe_OH2_conc
                free_Fe = Fe_OH2_conc
            else:
                precipitated = 0
                free_Fe = total_metal
            
            return {
                'Fe++': free_Fe,
                'Fe(OH)2': precipitated,
                'total': total_metal
            }
        
        # Default case
        return {metal_ion: total_metal, 'total': total_metal}'''

# Replace the pKw method with the new methods
content = content.replace(pkw_method, new_methods)

# Now fix the complexation method
old_complexation = '''    def _calculate_complexation(self, free_concs: Dict[str, float], activity_coeffs: Dict[str, float], 
                              temperature_c: float) -> Dict[str, float]:
        """Calculate complexation using equilibrium constants (from original engine)."""
        complexes = self.db_manager.get_complex_data()
        complex_concentrations = {}
        
        # Create a working copy of free_concs with H2O for hydroxide complexes
        working_concs = free_concs.copy()
        
        # Add H2O concentration for hydroxide complexes (approximate)
        if 'OH-' in working_concs:
            # Assume H2O concentration is much higher than OH- for hydroxide complexes
            working_concs['H2O'] = 55.5  # Approximate molarity of water
        
        for complex_info in complexes:
            product = complex_info['product']
            reactants = complex_info['reactants']
            logK = complex_info['logK']
            
            if logK is None:
                continue
            
            # Apply temperature correction using Van't Hoff equation
            logK_temp = self._apply_vant_hoff_correction(logK, -50.0, temperature_c)
            
            # Calculate complex concentration using equilibrium constant
            K = 10**logK_temp
            numerator = K
            
            # Calculate complex concentration using equilibrium expression
            for reactant, stoichiometry in reactants.items():
                if reactant in working_concs:
                    # Use activity-corrected concentration
                    activity = working_concs[reactant] * activity_coeffs.get(reactant, 1.0)
                    numerator *= activity**stoichiometry
                else:
                    numerator = 0
                    break
            
            if numerator > 0:
                complex_concentrations[product] = numerator
        
        return complex_concentrations'''

new_complexation = '''    def _calculate_complexation(self, free_concs: Dict[str, float], activity_coeffs: Dict[str, float], 
                              temperature_c: float) -> Dict[str, float]:
        """Calculate complexation using equilibrium constants with proper hydroxide handling."""
        complexes = self.db_manager.get_complex_data()
        complex_concentrations = {}
        
        # Create a working copy of free_concs with H2O for hydroxide complexes
        working_concs = free_concs.copy()
        
        # Add H2O concentration for hydroxide complexes (approximate)
        if 'OH-' in working_concs:
            # Assume H2O concentration is much higher than OH- for hydroxide complexes
            working_concs['H2O'] = 55.5  # Approximate molarity of water
        
        for complex_info in complexes:
            product = complex_info['product']
            reactants = complex_info['reactants']
            logK = complex_info['logK']
            
            if logK is None:
                continue
            
            # Check if this is a hydroxide complex (contains H2O in reactants)
            is_hydroxide_complex = 'H2O' in reactants
            
            if is_hydroxide_complex:
                # Handle hydroxide complexes using metal hydroxide speciation
                metal_reactant = None
                for reactant in reactants:
                    if reactant not in ['H2O', 'OH-']:
                        metal_reactant = reactant
                        break
                
                if metal_reactant and metal_reactant in working_concs:
                    # Use the metal hydroxide speciation method
                    metal_total = working_concs[metal_reactant]
                    pH = -np.log10(working_concs.get('H+', 1e-7))
                    
                    hydroxide_result = self._calculate_metal_hydroxide_speciation(
                        metal_reactant, metal_total, pH, temperature_c
                    )
                    
                    # Extract the hydroxide complex concentration
                    if product in hydroxide_result:
                        complex_concentrations[product] = hydroxide_result[product]
                    else:
                        # If not found in result, calculate using equilibrium
                        # Add pKw to logK for hydroxide complexes
                        pKw = self._calculate_pKw(temperature_c)
                        logK_corrected = logK + pKw
                        
                        # Apply temperature correction
                        logK_temp = self._apply_vant_hoff_correction(logK_corrected, -50.0, temperature_c)
                        K = 10**logK_temp
                        
                        # Calculate complex concentration
                        numerator = K
                        for reactant, stoichiometry in reactants.items():
                            if reactant in working_concs:
                                activity = working_concs[reactant] * activity_coeffs.get(reactant, 1.0)
                                numerator *= activity**stoichiometry
                            else:
                                numerator = 0
                                break
                        
                        if numerator > 0:
                            complex_concentrations[product] = numerator
            else:
                # Regular complexation calculation
                # Apply temperature correction using Van't Hoff equation
                logK_temp = self._apply_vant_hoff_correction(logK, -50.0, temperature_c)
                
                # Calculate complex concentration using equilibrium constant
                K = 10**logK_temp
                numerator = K
                
                # Calculate complex concentration using equilibrium expression
                for reactant, stoichiometry in reactants.items():
                    if reactant in working_concs:
                        # Use activity-corrected concentration
                        activity = working_concs[reactant] * activity_coeffs.get(reactant, 1.0)
                        numerator *= activity**stoichiometry
                    else:
                        numerator = 0
                        break
                
                if numerator > 0:
                    complex_concentrations[product] = numerator
        
        return complex_concentrations'''

# Replace the complexation method
content = content.replace(old_complexation, new_complexation)

# Write the fixed content back
with open('src/engines/speciation_engine.py', 'w') as f:
    f.write(content)

print("Fixed complexation method with proper hydroxide handling!") 