#!/usr/bin/env python3
"""
Create a summary report of the parameterization
"""

import sys
import os
import datetime

def get_file_info(filename):
    """Get file information"""
    if os.path.exists(filename):
        size = os.path.getsize(filename)
        mtime = os.path.getmtime(filename)
        date = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
        return f"Present ({size} bytes, modified {date})"
    else:
        return "Not found"

def read_charge_info(mol2_file):
    """Read charge information from MOL2"""
    charges = []
    atoms = []
    
    if not os.path.exists(mol2_file):
        return atoms, charges
    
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
                    atom_name = parts[1]
                    atom_type = parts[5]
                    charge = float(parts[8])
                    atoms.append(atom_name)
                    charges.append(charge)
    
    return atoms, charges

def create_summary(base_name):
    """Create summary report"""
    
    print("="*70)
    print(f"PARAMETERIZATION SUMMARY FOR {base_name}")
    print("="*70)
    print(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("")
    
    # File status
    print("FILE STATUS")
    print("-"*70)
    print(f"Library file ({base_name}.lib): {get_file_info(f'{base_name}.lib')}")
    print(f"Force field ({base_name}.frcmod): {get_file_info(f'{base_name}.frcmod')}")
    print(f"Final MOL2 ({base_name}_final.mol2): {get_file_info(f'{base_name}_final.mol2')}")
    print(f"ESP charges ({base_name}_esp_charges.txt): {get_file_info(f'{base_name}_esp_charges.txt')}")
    print(f"Gaussian opt ({base_name}_opt.log): {get_file_info(f'{base_name}_opt.log')}")
    print(f"Gaussian ESP ({base_name}_esp.log): {get_file_info(f'{base_name}_esp.log')}")
    print("")
    
    # Charge analysis
    print("CHARGE ANALYSIS")
    print("-"*70)
    
    atoms, charges = read_charge_info(f"{base_name}_final.mol2")
    if atoms:
        total_charge = sum(charges)
        print(f"Total atoms: {len(atoms)}")
        print(f"Total charge: {total_charge:.6f}")
        print("")
        
        # Find most positive and negative charges
        if charges:
            max_charge_idx = charges.index(max(charges))
            min_charge_idx = charges.index(min(charges))
            
            print(f"Most positive: {atoms[max_charge_idx]} = {charges[max_charge_idx]:.6f}")
            print(f"Most negative: {atoms[min_charge_idx]} = {charges[min_charge_idx]:.6f}")
            print("")
        
        # Separate base and backbone charges
        backbone_atoms = {"C1'", "C2'", "C3'", "C4'", "C5'", "O2'", "O3'", "O4'", "O5'",
                         "H1'", "H2'", "H2''", "H3'", "H4'", "H5'", "H5''",
                         "P", "OP1", "OP2", "O1P", "O2P"}
        
        base_charge = 0
        backbone_charge = 0
        base_count = 0
        backbone_count = 0
        
        for atom, charge in zip(atoms, charges):
            if atom in backbone_atoms:
                backbone_charge += charge
                backbone_count += 1
            else:
                base_charge += charge
                base_count += 1
        
        print(f"Base atoms: {base_count}, charge = {base_charge:.6f}")
        print(f"Backbone atoms: {backbone_count}, charge = {backbone_charge:.6f}")
    else:
        print("Could not read charge information")
    
    print("")
    
    # Usage instructions
    print("USAGE IN AMBER/LEAP")
    print("-"*70)
    print("Add to your LEaP script:")
    print(f"  source leaprc.DNA.OL15")
    print(f"  source leaprc.gaff")
    print(f"  loadamberparams {base_name}.frcmod")
    print(f"  loadoff {base_name}.lib")
    print("")
    print(f"Then use '{base_name}' as the residue name in your sequences:")
    print(f"  dna = sequence {{DT DG {base_name} DA}}")
    print("")
    
    # Method summary
    print("METHODOLOGY")
    print("-"*70)
    print("1. Template nucleotide generated from standard base")
    print("2. Base extracted and manually modified")
    print("3. QM optimization: HF/6-31G*")
    print("4. ESP charges: HF/6-31G* Pop=MK IOp(6/50=1,6/41=10,6/42=17)")
    print("5. Complete nucleotide assembled (base + sugar-phosphate)")
    print("6. GAFF atom types assigned via antechamber")
    print("7. Base charges replaced with ESP values")
    print("8. Force field parameters generated with parmchk2")
    print("9. AMBER library created with tleap")
    print("")
    
    print("="*70)
    print("END OF SUMMARY")
    print("="*70)

def main():
    if len(sys.argv) != 2:
        print("Usage: python create_summary_report.py BASE_NAME")
        sys.exit(1)
    
    base_name = sys.argv[1]
    create_summary(base_name)

if __name__ == "__main__":
    main()