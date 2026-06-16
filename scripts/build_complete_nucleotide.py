#!/usr/bin/env python3
"""
Build complete nucleotide XYZ by combining modified base with sugar-phosphate
"""

import sys
import numpy as np

def read_pdb_atoms(pdb_file):
    """Read atom coordinates from PDB file"""
    atoms = []
    with open(pdb_file, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                atom_name = line[12:16].strip()
                x = float(line[30:38])
                y = float(line[38:46])
                z = float(line[46:54])
                
                # Get element from atom name
                element = line[76:78].strip() if len(line) > 76 else ''
                if not element:
                    # Guess element from atom name
                    element = ''.join([c for c in atom_name if c.isalpha()])
                    element = element[0] if element else 'X'
                
                atoms.append({
                    'name': atom_name,
                    'element': element,
                    'coords': [x, y, z]
                })
    return atoms

def build_complete_nucleotide(modified_base_pdb, template_pdb, output_xyz):
    """
    Combine modified base with sugar-phosphate from template
    """
    
    # Read modified base
    base_atoms = read_pdb_atoms(modified_base_pdb)
    
    # Read template nucleotide
    template_atoms = read_pdb_atoms(template_pdb)
    
    # Sugar and phosphate atom names
    backbone_atoms = {
        "C1'", "C2'", "C3'", "C4'", "C5'",
        "O2'", "O3'", "O4'", "O5'",
        "H1'", "H2'", "H2''", "H3'", "H4'", "H5'", "H5''",
        "HO2'", "HO3'", "HO5'",
        "P", "OP1", "OP2", "O1P", "O2P", "OP3", "O3P",
        "HP"
    }
    
    # Get sugar-phosphate atoms from template
    sugar_phosphate = [atom for atom in template_atoms 
                       if atom['name'] in backbone_atoms]
    
    # Combine base + sugar-phosphate
    complete_nucleotide = base_atoms + sugar_phosphate
    
    # Write XYZ file
    with open(output_xyz, 'w') as f:
        # XYZ format: first line is number of atoms
        f.write(f"{len(complete_nucleotide)}\n")
        f.write("Complete nucleotide with modified base\n")
        
        for atom in complete_nucleotide:
            element = atom['element']
            x, y, z = atom['coords']
            f.write(f"{element:2s}  {x:12.6f}  {y:12.6f}  {z:12.6f}\n")
    
    print(f"Built complete nucleotide with {len(complete_nucleotide)} atoms")
    print(f"  - Base atoms: {len(base_atoms)}")
    print(f"  - Sugar-phosphate atoms: {len(sugar_phosphate)}")
    
    return len(complete_nucleotide)

def main():
    if len(sys.argv) != 4:
        print("Usage: python build_complete_nucleotide.py modified_base.pdb template.pdb output.xyz")
        sys.exit(1)
    
    modified_base_pdb = sys.argv[1]
    template_pdb = sys.argv[2]
    output_xyz = sys.argv[3]
    
    try:
        build_complete_nucleotide(modified_base_pdb, template_pdb, output_xyz)
        print(f"Complete nucleotide saved to {output_xyz}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()