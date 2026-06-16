#!/usr/bin/env python3
"""
Extract ESP charges from Gaussian log file
Based on Merz-Kollman ESP fitting output
"""

import sys
import re

def extract_esp_charges(log_file):
    """Extract ESP charges from Gaussian log file"""
    charges = []
    atom_symbols = []
    
    with open(log_file, 'r') as f:
        lines = f.readlines()
    
    # Find the ESP charges section
    esp_section = False
    for i, line in enumerate(lines):
        # Look for atom coordinates to get element symbols
        if "Standard orientation:" in line or "Input orientation:" in line:
            j = i + 5  # Skip header lines
            while j < len(lines) and "-----" not in lines[j]:
                parts = lines[j].split()
                if len(parts) >= 6:
                    atomic_num = int(parts[1])
                    # Convert atomic number to symbol
                    symbols = {1: 'H', 6: 'C', 7: 'N', 8: 'O', 9: 'F', 
                              15: 'P', 16: 'S', 17: 'Cl', 35: 'Br', 53: 'I'}
                    if atomic_num in symbols:
                        atom_symbols.append(symbols[atomic_num])
                j += 1
        
        # Look for ESP charges
        if "Charges from ESP fit, RMS=" in line:
            esp_section = True
            # Read charges from next lines
            j = i + 1
            charge_num = 1
            while j < len(lines):
                if "-------" in lines[j]:
                    break
                # Parse charge lines (format: "  1 N   charge")
                parts = lines[j].split()
                for k in range(0, len(parts), 3):
                    if k+2 < len(parts):
                        try:
                            atom_num = int(parts[k])
                            atom_name = parts[k+1]
                            charge = float(parts[k+2])
                            charges.append((atom_num, atom_name, charge))
                        except:
                            break
                j += 1
            if esp_section:
                break
    
    return charges

def write_charges_file(charges, output_file):
    """Write charges to file in simple format"""
    with open(output_file, 'w') as f:
        for atom_num, atom_name, charge in charges:
            f.write(f"{charge:.6f}\n")
    print(f"Wrote {len(charges)} charges to {output_file}")

def write_charges_detailed(charges, output_file):
    """Write charges with atom information"""
    detailed_file = output_file.replace('.txt', '_detailed.txt')
    with open(detailed_file, 'w') as f:
        f.write("# ESP charges from Gaussian calculation\n")
        f.write("# Atom  Element  Charge\n")
        for atom_num, atom_name, charge in charges:
            f.write(f"{atom_num:4d}  {atom_name:3s}  {charge:10.6f}\n")
    print(f"Wrote detailed charges to {detailed_file}")

def main():
    if len(sys.argv) != 3:
        print("Usage: python extract_esp_charges.py gaussian.log charges.txt")
        sys.exit(1)
    
    log_file = sys.argv[1]
    output_file = sys.argv[2]
    
    print(f"Extracting ESP charges from {log_file}...")
    charges = extract_esp_charges(log_file)
    
    if not charges:
        print("Error: No ESP charges found in log file")
        print("Make sure the Gaussian job used Pop=MK option")
        sys.exit(1)
    
    print(f"Found {len(charges)} ESP charges")
    
    # Write both simple and detailed formats
    write_charges_file(charges, output_file)
    write_charges_detailed(charges, output_file)
    
    # Print summary
    total_charge = sum(c[2] for c in charges)
    print(f"Total charge: {total_charge:.6f}")

if __name__ == "__main__":
    main()