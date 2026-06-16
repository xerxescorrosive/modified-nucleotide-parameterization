#!/usr/bin/env python3
"""
Generate template nucleotide structure using fiber or from stored templates
"""

import sys
import os
import subprocess

def generate_with_fiber(base_type, output_file):
    """Generate nucleotide structure using 3DNA fiber tool"""
    
    # Determine fiber command based on base type
    if base_type in ['G', 'C']:
        # Z-form for GC
        cmd = f"fiber -seq={base_type}{base_type} -single {output_file}"
    elif base_type in ['A', 'T']:
        # B-form for AT
        cmd = f"fiber -b -seq={base_type}{base_type} -single {output_file}"
    elif base_type == 'U':
        # RNA for U
        cmd = f"fiber -rna -seq={base_type}{base_type} -single {output_file}"
    else:
        raise ValueError(f"Unknown base type: {base_type}")
    
    # Run fiber command
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error running fiber: {result.stderr}")
            return False
        
        # Extract just the first nucleotide from the output
        extract_first_nucleotide(output_file, base_type)
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def extract_first_nucleotide(pdb_file, base_type):
    """Extract only the first nucleotide from fiber output"""
    
    lines = []
    with open(pdb_file, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                # Only keep residue 1
                res_num = int(line[22:26].strip())
                if res_num == 1:
                    lines.append(line)
            elif line.startswith('TER') or line.startswith('END'):
                break
    
    # Rewrite the file with just the first nucleotide
    with open(pdb_file, 'w') as f:
        f.write(f"REMARK   Template nucleotide for base {base_type}\n")
        f.write(f"REMARK   Generated using 3DNA fiber\n")
        for line in lines:
            f.write(line)
        f.write("TER\n")
        f.write("END\n")

def use_template_file(base_type, output_file):
    """Use pre-generated template file if fiber is not available"""
    
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    template_file = os.path.join(template_dir, f'{base_type}_template.pdb')
    
    if os.path.exists(template_file):
        with open(template_file, 'r') as f_in:
            with open(output_file, 'w') as f_out:
                f_out.write(f_in.read())
        return True
    else:
        print(f"Template file not found: {template_file}")
        return False

def main():
    if len(sys.argv) != 3:
        print("Usage: python generate_template_nucleotide.py BASE_TYPE output.pdb")
        print("  BASE_TYPE: A, G, C, T, or U")
        sys.exit(1)
    
    base_type = sys.argv[1].upper()
    output_file = sys.argv[2]
    
    if base_type not in ['A', 'G', 'C', 'T', 'U']:
        print(f"Error: Invalid base type {base_type}")
        sys.exit(1)
    
    # Try to use fiber first
    if os.system("which fiber > /dev/null 2>&1") == 0:
        print(f"Generating template nucleotide using fiber...")
        if generate_with_fiber(base_type, output_file):
            print(f"Template nucleotide saved to {output_file}")
        else:
            print("Failed to generate with fiber, trying template files...")
            if not use_template_file(base_type, output_file):
                print("Failed to generate template nucleotide")
                sys.exit(1)
    else:
        print("fiber not found, using template files...")
        if not use_template_file(base_type, output_file):
            print("Failed to generate template nucleotide")
            sys.exit(1)
    
    # Print statistics
    atom_count = 0
    with open(output_file, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                atom_count += 1
    
    print(f"Generated template with {atom_count} atoms")

if __name__ == "__main__":
    main()