#!/usr/bin/env python3
"""
Prepare Gaussian input files for geometry optimization and ESP charge calculation
"""

import sys
import os

def read_xyz(xyz_file):
    """Read XYZ file"""
    atoms = []
    with open(xyz_file, 'r') as f:
        lines = f.readlines()
        
    # Skip first two lines (atom count and comment)
    for line in lines[2:]:
        parts = line.split()
        if len(parts) >= 4:
            element = parts[0]
            x = float(parts[1])
            y = float(parts[2])
            z = float(parts[3])
            atoms.append((element, x, y, z))
    
    return atoms

def write_gaussian_opt(base_name, atoms):
    """Write Gaussian optimization input"""
    
    output_file = f"{base_name}_opt.com"
    
    with open(output_file, 'w') as f:
        f.write(f"%chk={base_name}_opt.chk\n")
        f.write("#P opt hf/6-31g* geom=connectivity\n")
        f.write("\n")
        f.write(f"{base_name} geometry optimization\n")
        f.write("\n")
        f.write("0 1\n")  # Charge and multiplicity
        
        for element, x, y, z in atoms:
            f.write(f" {element:2s}   {x:12.8f}  {y:12.8f}  {z:12.8f}\n")
        f.write("\n")
        
        # Connectivity placeholder
        for i in range(1, len(atoms) + 1):
            f.write(f" {i}\n")
        f.write("\n")
    
    print(f"Created {output_file}")
    return output_file

def write_gaussian_esp(base_name, atoms):
    """Write Gaussian ESP charge calculation input"""
    
    output_file = f"{base_name}_esp.com"
    
    with open(output_file, 'w') as f:
        f.write(f"%chk={base_name}_esp.chk\n")
        f.write("#P hf/6-31g* geom=connectivity SCF=Tight Pop=MK IOp(6/50=1,6/41=10,6/42=17)\n")
        f.write("\n")
        f.write(f"{base_name} ESP charge calculation\n")
        f.write("\n")
        f.write("0 1\n")  # Charge and multiplicity
        
        for element, x, y, z in atoms:
            f.write(f" {element:2s}   {x:12.8f}  {y:12.8f}  {z:12.8f}\n")
        f.write("\n")
        
        # Connectivity placeholder
        for i in range(1, len(atoms) + 1):
            f.write(f" {i}\n")
        f.write("\n")
        f.write("filename.dat\n")
        f.write("\n")
    
    print(f"Created {output_file}")
    return output_file

def create_connectivity_helper(base_name, atoms):
    """Create a helper file with atom list for connectivity"""
    
    output_file = f"{base_name}_connectivity_helper.txt"
    
    with open(output_file, 'w') as f:
        f.write("ATOM CONNECTIVITY HELPER\n")
        f.write("========================\n")
        f.write("Use this to help determine connectivity for Gaussian input\n")
        f.write("Format: atom_number atom_bonded_to bond_order ...\n")
        f.write("Example: 1 2 1.0 5 1.5\n")
        f.write("\n")
        f.write("Atom List:\n")
        f.write("-----------\n")
        
        for i, (element, x, y, z) in enumerate(atoms, 1):
            f.write(f"{i:3d}  {element:2s}  ({x:8.3f}, {y:8.3f}, {z:8.3f})\n")
        
        f.write("\n")
        f.write("Common bond orders:\n")
        f.write("1.0 = single bond\n")
        f.write("1.5 = aromatic bond\n")
        f.write("2.0 = double bond\n")
        f.write("3.0 = triple bond\n")
    
    print(f"Created {output_file}")

def main():
    if len(sys.argv) != 3:
        print("Usage: python prepare_gaussian_inputs.py input.xyz BASE_NAME")
        sys.exit(1)
    
    xyz_file = sys.argv[1]
    base_name = sys.argv[2]
    
    if not os.path.exists(xyz_file):
        print(f"Error: {xyz_file} not found")
        sys.exit(1)
    
    # Read XYZ file
    atoms = read_xyz(xyz_file)
    print(f"Read {len(atoms)} atoms from {xyz_file}")
    
    # Create Gaussian input files
    write_gaussian_opt(base_name, atoms)
    write_gaussian_esp(base_name, atoms)
    create_connectivity_helper(base_name, atoms)
    
    print("\n" + "="*50)
    print("IMPORTANT: Manual steps required:")
    print("="*50)
    print("1. Add connectivity information to both .com files")
    print(f"   See {base_name}_connectivity_helper.txt for atom list")
    print("")
    print("2. Run geometry optimization:")
    print(f"   g09 {base_name}_opt.com")
    print("")
    print("3. Extract optimized geometry from log file")
    print(f"   Update coordinates in {base_name}_esp.com")
    print("")
    print("4. Run ESP calculation:")
    print(f"   g09 {base_name}_esp.com")
    print("="*50)

if __name__ == "__main__":
    main()