#!/usr/bin/env python3
"""
Replace base atom charges in MOL2 file with QM-calculated ESP charges
"""

import sys
import os

def read_esp_charges(esp_file):
    """Read ESP charges from file"""
    charges = []
    with open(esp_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                try:
                    charge = float(line)
                    charges.append(charge)
                except:
                    continue
    return charges

def read_base_atom_names(base_pdb):
    """Get list of base atom names from PDB"""
    base_atoms = []
    with open(base_pdb, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                atom_name = line[12:16].strip()
                base_atoms.append(atom_name)
    return base_atoms

def replace_charges_in_mol2(mol2_input, esp_charges, base_atom_names, mol2_output):
    """
    Replace charges for base atoms in MOL2 file
    Keep original charges for sugar-phosphate
    """
    
    # Read MOL2 file
    with open(mol2_input, 'r') as f:
        lines = f.readlines()
    
    # Find ATOM section
    atom_section_start = -1
    atom_section_end = -1
    
    for i, line in enumerate(lines):
        if '@<TRIPOS>ATOM' in line:
            atom_section_start = i + 1
        elif atom_section_start > 0 and '@<TRIPOS>' in line:
            atom_section_end = i
            break
    
    if atom_section_start < 0:
        print("Error: Could not find @<TRIPOS>ATOM section")
        return False
    
    if atom_section_end < 0:
        atom_section_end = len(lines)
    
    # Process atoms and replace charges
    charge_index = 0
    replaced_count = 0
    
    for i in range(atom_section_start, atom_section_end):
        if lines[i].strip():
            parts = lines[i].split()
            if len(parts) >= 9:
                atom_name = parts[1]
                
                # Check if this is a base atom
                if atom_name in base_atom_names and charge_index < len(esp_charges):
                    # Replace charge
                    old_charge = float(parts[8])
                    new_charge = esp_charges[charge_index]
                    
                    # Reconstruct line with new charge
                    parts[8] = f"{new_charge:.6f}"
                    lines[i] = "{:7s} {:<4s} {:>10s} {:>10s} {:>10s} {:<4s} {:>3s} {:<4s} {:>10s}\n".format(
                        parts[0], parts[1], parts[2], parts[3], parts[4], 
                        parts[5], parts[6], parts[7], parts[8]
                    )
                    
                    print(f"Replaced charge for {atom_name}: {old_charge:.6f} -> {new_charge:.6f}")
                    charge_index += 1
                    replaced_count += 1
    
    # Write output MOL2
    with open(mol2_output, 'w') as f:
        f.writelines(lines)
    
    print(f"Replaced {replaced_count} charges")
    
    # Calculate total charge
    total_charge = 0.0
    for i in range(atom_section_start, atom_section_end):
        if lines[i].strip():
            parts = lines[i].split()
            if len(parts) >= 9:
                total_charge += float(parts[8])
    
    print(f"Total charge: {total_charge:.6f}")
    
    return True

def main():
    if len(sys.argv) != 5:
        print("Usage: python replace_base_charges.py input.mol2 esp_charges.txt base.pdb output.mol2")
        sys.exit(1)
    
    mol2_input = sys.argv[1]
    esp_file = sys.argv[2]
    base_pdb = sys.argv[3]
    mol2_output = sys.argv[4]
    
    # Read ESP charges
    esp_charges = read_esp_charges(esp_file)
    print(f"Read {len(esp_charges)} ESP charges")
    
    # Read base atom names
    base_atom_names = read_base_atom_names(base_pdb)
    print(f"Found {len(base_atom_names)} base atoms")
    
    # Replace charges
    if replace_charges_in_mol2(mol2_input, esp_charges, base_atom_names, mol2_output):
        print(f"Final MOL2 saved to {mol2_output}")
    else:
        print("Error replacing charges")
        sys.exit(1)

if __name__ == "__main__":
    main()