#!/usr/bin/env python3
"""Fix indentation issues in the original engine file"""

import re

def fix_engine_indentation():
    # Read the original engine file
    with open('../github_benchmark/phreeqpy_engine/engine.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix specific indentation issues
    lines = content.split('\n')
    fixed_lines = []
    
    for line in lines:
        # Fix the specific eps = 1e-8 line
        if 'eps = 1e-8' in line and not line.startswith('            '):
            line = '            ' + line.lstrip()
        
        # Fix residuals.append(res) line
        if line.strip().startswith('residuals.append(res)') and not line.startswith('            '):
            line = '            ' + line.lstrip()
        
        # Fix return statement
        if line.strip().startswith('return np.array(residuals), jacobian') and not line.startswith('            '):
            line = '            ' + line.lstrip()
        
        # Fix debug print statement
        if line.strip().startswith('print(\'[NR DEBUG] Element mass balance residuals:\'') and not line.startswith('            '):
            line = '            ' + line.lstrip()
        
        fixed_lines.append(line)
    
    # Write the fixed content
    with open('../github_benchmark/phreeqpy_engine/engine_fixed.py', 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))
    
    print("✅ Successfully fixed indentation issues in original engine file")
    print("   - Fixed eps = 1e-8 indentation")
    print("   - Fixed residuals.append(res) indentation")
    print("   - Fixed return statement indentation")
    print("   - Fixed debug print indentation")
    print("   - Output saved to: ../github_benchmark/phreeqpy_engine/engine_fixed.py")

if __name__ == "__main__":
    fix_engine_indentation() 