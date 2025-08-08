#!/usr/bin/env python3
"""
Script to fix indentation issues in the reference engine
"""

import re

def fix_indentation(input_file, output_file):
    """Fix indentation issues in the engine file."""
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix specific indentation issues
    lines = content.split('\n')
    fixed_lines = []
    
    for i, line in enumerate(lines):
        # Fix the specific indentation issue around line 847
        if 'eps = 1e-8' in line and i > 840:
            # Ensure proper indentation
            if not line.startswith('        '):
                line = '        ' + line.lstrip()
        
        # Fix other common indentation issues
        if line.strip().startswith('for cidx, c in enumerate(complexes):'):
            # This should be properly indented
            if not line.startswith('                '):
                line = '                ' + line.lstrip()
        
        if line.strip().startswith('prod = c[\'product\']'):
            if not line.startswith('                    '):
                line = '                    ' + line.lstrip()
        
        if line.strip().startswith('stoich = get_element_stoich(prod)'):
            if not line.startswith('                    '):
                line = '                    ' + line.lstrip()
        
        if line.strip().startswith('n_elem = stoich.get(elem, 0)'):
            if not line.startswith('                        '):
                line = '                        ' + line.lstrip()
        
        if line.strip().startswith('if n_elem > 0:'):
            if not line.startswith('                        '):
                line = '                        ' + line.lstrip()
        
        if line.strip().startswith('total_elem += complex_concs[cidx] * n_elem'):
            if not line.startswith('                            '):
                line = '                            ' + line.lstrip()
        
        if line.strip().startswith('res = element_input[elem] - total_elem'):
            if not line.startswith('                    '):
                line = '                    ' + line.lstrip()
        
        if line.strip().startswith('residuals.append(res)'):
            if not line.startswith('            '):
                line = '            ' + line.lstrip()
        
        # Fix the commented out Newton-Raphson section
        if line.strip().startswith('# for it in range(max_iter):'):
            if not line.startswith('        '):
                line = '        ' + line.lstrip()
        
        # Fix the debug print section
        if line.strip().startswith('print(\'[NR DEBUG] Element mass balance residuals:\''):
            if not line.startswith('            '):
                line = '            ' + line.lstrip()
        
        # Fix the return statement
        if line.strip().startswith('return np.array(residuals), jacobian'):
            if not line.startswith('            '):
                line = '            ' + line.lstrip()
        
        fixed_lines.append(line)
    
    # Write the fixed content
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
    print(f"Fixed indentation issues in {input_file} -> {output_file}")

if __name__ == "__main__":
    input_file = "../github_benchmark/phreeqpy_engine/engine.py"
    output_file = "refactored_engine/clean_reference_engine.py"
    
    try:
        fix_indentation(input_file, output_file)
        print("Indentation fixes completed successfully!")
    except Exception as e:
        print(f"Error fixing indentation: {e}") 