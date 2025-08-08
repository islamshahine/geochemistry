#!/usr/bin/env python3
"""
Fix the complexation method to use fixed pH and handle invalid complexes
"""

import sys
import os
sys.path.append('src')

# Read the current speciation_engine.py
with open('src/engines/speciation_engine.py', 'r') as f:
    content = f.read()

# Find and replace the complexation method
old_complexation = '''    def _calculate_complexation(self, free_concs: Dict[str, float], activity_coeffs: Dict[str, float], 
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

new_complexation = '''    def _calculate_complexation(self, free_concs: Dict[str, float], activity_coeffs: Dict[str, float], 
                              temperature_c: float, pH: float = 7.0) -> Dict[str, float]:
        """Calculate complexation using equilibrium constants with mass balance enforcement and fixed pH."""
        complexes = self.db_manager.get_complex_data()
        complex_concentrations = {}
        
        # Create a working copy of free_concs with H2O for hydroxide complexes
        working_concs = free_concs.copy()
        
        # Add H2O concentration for hydroxide complexes (approximate)
        if 'OH-' in working_concs:
            # Assume H2O concentration is much higher than OH- for hydroxide complexes
            working_concs['H2O'] = 55.5  # Approximate molarity of water
        
        # Track available reactants for mass balance
        available_reactants = working_concs.copy()
        
        for complex_info in complexes:
            product = complex_info['product']
            reactants = complex_info['reactants']
            logK = complex_info['logK']
            
            # Skip invalid complexes
            if logK is None or '+' in product and '-' in product:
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
                    # Use the metal hydroxide speciation method with fixed pH
                    metal_total = working_concs[metal_reactant]
                    
                    hydroxide_result = self._calculate_metal_hydroxide_speciation(
                        metal_reactant, metal_total, pH, temperature_c
                    )
                    
                    # Extract the hydroxide complex concentration
                    if product in hydroxide_result:
                        complex_conc = hydroxide_result[product]
                        # Enforce mass balance
                        if complex_conc > available_reactants.get(metal_reactant, 0):
                            complex_conc = available_reactants.get(metal_reactant, 0)
                        complex_concentrations[product] = complex_conc
                        
                        # Update available reactants
                        if metal_reactant in available_reactants:
                            available_reactants[metal_reactant] -= complex_conc
                    else:
                        # If not found in result, calculate using equilibrium
                        # Add pKw to logK for hydroxide complexes
                        pKw = self._calculate_pKw(temperature_c)
                        logK_corrected = logK + pKw
                        
                        # Apply temperature correction
                        logK_temp = self._apply_vant_hoff_correction(logK_corrected, -50.0, temperature_c)
                        K = 10**logK_temp
                        
                        # Calculate complex concentration with mass balance
                        numerator = K
                        for reactant, stoichiometry in reactants.items():
                            if reactant in working_concs:
                                activity = working_concs[reactant] * activity_coeffs.get(reactant, 1.0)
                                numerator *= activity**stoichiometry
                            else:
                                numerator = 0
                                break
                        
                        if numerator > 0:
                            # Enforce mass balance
                            max_possible = min(available_reactants.get(reactant, 0) / stoichiometry 
                                             for reactant, stoichiometry in reactants.items() 
                                             if reactant in available_reactants)
                            complex_conc = min(numerator, max_possible)
                            complex_concentrations[product] = complex_conc
                            
                            # Update available reactants
                            for reactant, stoichiometry in reactants.items():
                                if reactant in available_reactants:
                                    available_reactants[reactant] -= stoichiometry * complex_conc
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
                    # Enforce mass balance
                    max_possible = min(available_reactants.get(reactant, 0) / stoichiometry 
                                     for reactant, stoichiometry in reactants.items() 
                                     if reactant in available_reactants)
                    complex_conc = min(numerator, max_possible)
                    complex_concentrations[product] = complex_conc
                    
                    # Update available reactants
                    for reactant, stoichiometry in reactants.items():
                        if reactant in available_reactants:
                            available_reactants[reactant] -= stoichiometry * complex_conc
        
        return complex_concentrations'''

# Replace the complexation method
content = content.replace(old_complexation, new_complexation)

# Write the fixed content back
with open('src/engines/speciation_engine.py', 'w') as f:
    f.write(content)

print("Fixed complexation method with fixed pH and mass balance enforcement!") 