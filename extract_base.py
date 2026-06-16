#!/usr/bin/env python3
"""
Extract the base from a nucleotide PDB structure
Removes sugar and phosphate groups, keeping only the base
"""

import sys

def extract_base_from_pdb(input_pdb, output_pdb):
    """Extract base atoms from nucleotide PDB"""
    
    # Common base atom names for purines and pyrimidines
    # These are the atoms typically found in nucleobases
    base_atoms = {
        # Purine atoms (A, G)
        'N9', 'C8', 'N7', 'C5', 'C6', 'N6', 'N1', 'C2', 'N2', 'N3', 'C4', 'O6',
        'H8', 'H1', 'H2', 'H21', 'H22', 'H61', 'H62', 'H9',
        # Pyrimidine atoms (C, T, U)
        'N1', 'C2', 'O2', 'N3', 'C4', 'N4', 'O4', 'C5', 'C6', 'C7',
        'H3', 'H41', 'H42', 'H5', 'H6', 'H71', 'H72', 'H73',
        # Modified base common atoms
        'C10', 'C11', 'C12', 'O7', 'O8', 'N10', 'S1', 'CL1', 'BR1', 'I1',
        # Additional hydrogens and modifications
        'HN1', 'HN2', 'HN3', 'HN4', 'HN6', 'HN7', 'HN9',
        'H10', 'H11', 'H12', 'H13', 'H14', 'H15'
    }
    
    # Sugar and phosphate atoms to exclude
    exclude_atoms = {
        "C1'", "C2'", "C3'", "C4'", "C5'", "O2'", "O3'", "O4'", "O5'",
        "H1'", "H2'", "H2''", "H3'", "H4'", "H5'", "H5''", "HO2'", "HO3'",
        "P", "OP1", "OP2", "O1P", "O2P", "OP3", "O3P"
    }
    
    base_lines = []
    atom_count = 0
    
    with open(input_pdb, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                atom_name = line[12:16].strip()
                
                # Keep atom if it's not in exclude list
                # (this approach keeps modified atoms we might not know about)
                if atom_name not in exclude_atoms:
                    atom_count += 1
                    # Update atom serial number
                    new_line = line[:6] + f"{atom_count:5d}" + line[11:]
                    base_lines.append(new_line)
            elif line.startswith('TER') or line.startswith('END'):
                continue  # Skip these for now, add at the end
    
    # Write output PDB
    with open(output_pdb, 'w') as f:
        f.write("REMARK   Base extracted from nucleotide structure\n")
        for line in base_lines:
            f.write(line)
        f.write("END\n")
    
    print(f"Extracted {atom_count} base atoms from {input_pdb}")
    print(f"Saved to {output_pdb}")
    
    return atom_count

def main():
    if len(sys.argv) != 3:
        print("Usage: python extract_base.py input.pdb output.pdb")
        print("Example: python extract_base.py OMG_nucleotide.pdb OMG_base.pdb")
        sys.exit(1)
    
    input_pdb = sys.argv[1]
    output_pdb = sys.argv[2]
    
    try:
        extract_base_from_pdb(input_pdb, output_pdb)
    except FileNotFoundError:
        print(f"Error: Could not find file {input_pdb}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()