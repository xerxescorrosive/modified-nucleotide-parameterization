#!/usr/bin/env python3
"""
Extract base atoms from nucleotide PDB file
Removes sugar and phosphate groups
"""

import sys

def extract_base(input_pdb, output_pdb):
    """Extract only base atoms from nucleotide"""
    
    # Atoms to exclude (sugar and phosphate)
    exclude_atoms = {
        "C1'", "C2'", "C3'", "C4'", "C5'",
        "O2'", "O3'", "O4'", "O5'",
        "H1'", "H2'", "H2''", "H3'", "H4'", "H5'", "H5''",
        "HO2'", "HO3'", "HO5'",
        "P", "OP1", "OP2", "O1P", "O2P", "OP3", "O3P",
        "HP"
    }
    
    base_atoms = []
    
    with open(input_pdb, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                atom_name = line[12:16].strip()
                
                # Keep atom if it's not in the exclude list
                if atom_name not in exclude_atoms:
                    base_atoms.append(line)
    
    # Write output PDB with renumbered atoms
    with open(output_pdb, 'w') as f:
        f.write("REMARK   Base atoms extracted from nucleotide\n")
        f.write("REMARK   Ready for chemical modification\n")
        
        for i, line in enumerate(base_atoms, 1):
            # Update atom serial number
            new_line = line[:6] + f"{i:5d}" + line[11:]
            f.write(new_line)
        
        f.write("TER\n")
        f.write("END\n")
    
    print(f"Extracted {len(base_atoms)} base atoms")
    return len(base_atoms)

def main():
    if len(sys.argv) != 3:
        print("Usage: python extract_base_from_nucleotide.py input.pdb output.pdb")
        sys.exit(1)
    
    input_pdb = sys.argv[1]
    output_pdb = sys.argv[2]
    
    try:
        extract_base(input_pdb, output_pdb)
        print(f"Base atoms saved to {output_pdb}")
    except FileNotFoundError:
        print(f"Error: File not found: {input_pdb}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()