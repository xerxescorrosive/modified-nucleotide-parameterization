#!/usr/bin/env python3
"""
Prepare Gaussian input files for modified base parameterization
Generates both optimization and ESP charge calculation inputs
"""

import sys
import os

def read_pdb(filename):
    """Read PDB file and extract atom information"""
    atoms = []
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith('ATOM') or line.startswith('HETATM'):
                atom_name = line[12:16].strip()
                x = float(line[30:38])
                y = float(line[38:46])
                z = float(line[46:54])
                element = line[76:78].strip()
                if not element:
                    # Guess element from atom name
                    element = atom_name[0]
                atoms.append((element, x, y, z))
    return atoms

def write_gaussian_opt(base_name, atoms):
    """Write Gaussian optimization input file"""
    filename = f"{base_name}_opt.com"
    with open(filename, 'w') as f:
        f.write(f"%chk={base_name}_opt.chk\n")
        f.write("#P opt hf/6-31g* geom=connectivity\n")
        f.write("\n")
        f.write(f"{base_name} geometry optimization\n")
        f.write("\n")
        f.write("0 1\n")
        for element, x, y, z in atoms:
            f.write(f" {element:2s}    {x:12.8f}  {y:12.8f}  {z:12.8f}\n")
        f.write("\n")
        
        # Write connectivity (will need manual adjustment)
        for i in range(1, len(atoms)+1):
            f.write(f" {i}\n")
        f.write("\n")
    
    print(f"Created {filename}")
    print("NOTE: You must manually add connectivity information to this file!")

def write_gaussian_esp(base_name, atoms):
    """Write Gaussian ESP charge calculation input file"""
    filename = f"{base_name}_esp.com"
    with open(filename, 'w') as f:
        f.write(f"%chk={base_name}_esp.chk\n")
        f.write("#P hf/6-31g* geom=connectivity SCF=Tight Pop=MK IOp(6/50=1,6/41=10,6/42=17)\n")
        f.write("\n")
        f.write(f"{base_name} ESP charge calculation\n")
        f.write("\n")
        f.write("0 1\n")
        for element, x, y, z in atoms:
            f.write(f" {element:2s}    {x:12.8f}  {y:12.8f}  {z:12.8f}\n")
        f.write("\n")
        
        # Write connectivity (will need manual adjustment)
        for i in range(1, len(atoms)+1):
            f.write(f" {i}\n")
        f.write("\n")
        f.write("filename.dat\n")
        f.write("\n")
    
    print(f"Created {filename}")
    print("NOTE: You must manually add connectivity information to this file!")
    print("      Use optimized geometry from {base_name}_opt.log for ESP calculation")

def main():
    if len(sys.argv) != 3:
        print("Usage: python prepare_gaussian.py input.pdb BASE_NAME")
        sys.exit(1)
    
    input_pdb = sys.argv[1]
    base_name = sys.argv[2]
    
    if not os.path.exists(input_pdb):
        print(f"Error: {input_pdb} not found")
        sys.exit(1)
    
    atoms = read_pdb(input_pdb)
    print(f"Read {len(atoms)} atoms from {input_pdb}")
    
    write_gaussian_opt(base_name, atoms)
    write_gaussian_esp(base_name, atoms)
    
    print("\nIMPORTANT STEPS:")
    print("1. Add connectivity information to both .com files")
    print("2. Run geometry optimization: g09 {}_opt.com".format(base_name))
    print("3. Extract optimized geometry from {}_opt.log".format(base_name))
    print("4. Update {}_esp.com with optimized geometry".format(base_name))
    print("5. Run ESP calculation: g09 {}_esp.com".format(base_name))

if __name__ == "__main__":
    main()