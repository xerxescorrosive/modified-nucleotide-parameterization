#!/usr/bin/env python3
"""
Validate the parameterization by checking files and charge consistency
"""

import sys
import os

def check_file_exists(filename):
    """Check if file exists and report size"""
    if os.path.exists(filename):
        size = os.path.getsize(filename)
        print(f"  ✓ {filename} ({size} bytes)")
        return True
    else:
        print(f"  ✗ {filename} (NOT FOUND)")
        return False

def check_mol2_charge(mol2_file):
    """Calculate total charge from MOL2 file"""
    total_charge = 0.0
    atom_count = 0
    
    with open(mol2_file, 'r') as f:
        in_atom_section = False
        for line in f:
            if '@<TRIPOS>ATOM' in line:
                in_atom_section = True
                continue
            elif '@<TRIPOS>' in line and in_atom_section:
                break
            elif in_atom_section and line.strip():
                parts = line.split()
                if len(parts) >= 9:
                    charge = float(parts[8])
                    total_charge += charge
                    atom_count += 1
    
    return total_charge, atom_count

def check_library_file(lib_file):
    """Check library file contents"""
    atom_count = 0
    charge_sum = 0.0
    
    with open(lib_file, 'r') as f:
        for line in f:
            if 'dbl chg' in line:
                # This is an atom entry line
                parts = line.split()
                if len(parts) >= 9:
                    try:
                        charge = float(parts[8])
                        charge_sum += charge
                        atom_count += 1
                    except:
                        pass
    
    return atom_count, charge_sum

def validate_parameterization(base_name):
    """Validate all aspects of the parameterization"""
    
    print("\n" + "="*60)
    print("PARAMETERIZATION VALIDATION")
    print("="*60)
    
    all_good = True
    
    # Check required files
    print("\n1. Checking required files:")
    print("-" * 30)
    
    files_to_check = [
        f"{base_name}.lib",
        f"{base_name}.frcmod",
        f"{base_name}_final.mol2",
        f"{base_name}_esp_charges.txt"
    ]
    
    for file in files_to_check:
        if not check_file_exists(file):
            all_good = False
    
    # Check charge consistency
    print("\n2. Checking charge consistency:")
    print("-" * 30)
    
    if os.path.exists(f"{base_name}_final.mol2"):
        total_charge, atom_count = check_mol2_charge(f"{base_name}_final.mol2")
        print(f"  MOL2 file: {atom_count} atoms, total charge = {total_charge:.6f}")
        
        # For nucleotides, charge should be close to -1
        if abs(total_charge - (-1.0)) < 0.01:
            print(f"  ✓ Charge is correct for nucleotide (-1)")
        elif abs(total_charge) < 0.01:
            print(f"  ⚠ Charge is neutral (0) - check if this is intended")
        else:
            print(f"  ⚠ Unusual total charge: {total_charge:.6f}")
    
    # Check library file
    print("\n3. Checking library file:")
    print("-" * 30)
    
    if os.path.exists(f"{base_name}.lib"):
        lib_atoms, lib_charge = check_library_file(f"{base_name}.lib")
        print(f"  Library file: {lib_atoms} atoms, total charge = {lib_charge:.6f}")
        
        # Check atom counts match
        if os.path.exists(f"{base_name}_final.mol2"):
            if lib_atoms == atom_count:
                print(f"  ✓ Atom count matches MOL2 file")
            else:
                print(f"  ✗ Atom count mismatch! LIB:{lib_atoms} vs MOL2:{atom_count}")
                all_good = False
    
    # Check frcmod file
    print("\n4. Checking force field parameters:")
    print("-" * 30)
    
    if os.path.exists(f"{base_name}.frcmod"):
        with open(f"{base_name}.frcmod", 'r') as f:
            content = f.read()
            
        # Count parameter types
        mass_count = content.count('same as')
        print(f"  Force field uses {mass_count} GAFF-equivalent parameters")
        
        if 'ATTN' in content or 'WARNING' in content:
            print(f"  ⚠ Warnings found in frcmod file - review manually")
    
    # Final verdict
    print("\n" + "="*60)
    if all_good:
        print("✓ VALIDATION PASSED")
    else:
        print("⚠ VALIDATION FAILED - Review issues above")
    print("="*60)
    
    return all_good

def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_parameterization.py BASE_NAME")
        sys.exit(1)
    
    base_name = sys.argv[1]
    
    if validate_parameterization(base_name):
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()