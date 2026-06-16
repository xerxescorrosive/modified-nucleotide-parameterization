# Modified Nucleotide Parameterization Workflow

A robust, automated workflow for parameterizing modified nucleotides for AMBER molecular dynamics simulations. Based on the successful O6-methylguanine (OMG) parameterization methodology.

## Overview

This repository provides a complete workflow for parameterizing modified DNA/RNA nucleotides, combining quantum mechanical (QM) calculations for the modified base with standard AMBER parameters for the sugar-phosphate backbone.

## Features

- 🧬 Automated workflow for modified nucleotide parameterization
- ⚛️ QM calculations at HF/6-31G* level for ESP charges
- 🔧 GAFF atom type assignment via antechamber
- 📊 Automatic charge replacement for base atoms
- ✅ Built-in validation and reporting
- 📝 Comprehensive documentation and examples

## Prerequisites

### Required Software

1. **AmberTools** (version 20 or later)
   ```bash
   conda activate amb-env  # Or your AmberTools environment
   ```

2. **Gaussian** (09 or 16)
   - Required for QM calculations
   - Must have Pop=MK capability for ESP charges

3. **OpenBabel**
   ```bash
   conda install -c conda-forge openbabel
   ```

4. **3DNA fiber** (optional but recommended)
   - For generating template structures
   - Download from: http://x3dna.org/

### Python Requirements
- Python 3.6+
- NumPy
- Standard library modules (sys, os, subprocess)

## Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/modified-nucleotide-parameterization.git
cd modified-nucleotide-parameterization
```

### 2. Run the Workflow
```bash
./01_parameterize_modified_nucleotide.sh BASE_NAME BASE_TYPE
```

Example for O6-methylguanine:
```bash
./01_parameterize_modified_nucleotide.sh OMG G
```

Where:
- `BASE_NAME`: 3-letter code for your modified base (e.g., OMG, 8OG, 5MC)
- `BASE_TYPE`: Template base type (A, G, C, T, or U)

## Detailed Workflow

### Step 1: Template Generation
The workflow starts by generating a template nucleotide structure using either:
- 3DNA fiber tool (if available)
- Pre-stored template structures

### Step 2: Base Extraction
The base is extracted from the nucleotide, removing sugar and phosphate atoms.

### Step 3: Manual Modification
**Manual step**: Modify the base structure using molecular editing software:
- PyMOL
- VMD
- ChimeraX
- Any molecular editor

Add your modifications (methyl groups, halogens, etc.) and save as `BASE_modified.pdb`

### Step 4: QM Calculations
Two Gaussian calculations are performed:

1. **Geometry Optimization**
   ```
   #P opt hf/6-31g* geom=connectivity
   ```

2. **ESP Charge Calculation**
   ```
   #P hf/6-31g* SCF=Tight Pop=MK IOp(6/50=1,6/41=10,6/42=17)
   ```

### Step 5: Nucleotide Assembly
The modified base is combined with sugar-phosphate backbone:
- Modified base geometry from QM
- Standard sugar-phosphate from template
- Creates complete nucleotide XYZ file

### Step 6: Parameterization
1. Convert XYZ to MOL2 using antechamber
2. Assign GAFF atom types
3. Replace base charges with QM-calculated ESP charges
4. Generate force field modifications (frcmod)
5. Create AMBER library file

### Step 7: Validation
Automatic validation checks:
- File integrity
- Charge consistency
- Atom count verification
- Parameter completeness

## Directory Structure

```
modified-nucleotide-parameterization/
├── 01_parameterize_modified_nucleotide.sh  # Main workflow script
├── scripts/                                 # Helper scripts
│   ├── generate_template_nucleotide.py
│   ├── extract_base_from_nucleotide.py
│   ├── prepare_gaussian_inputs.py
│   ├── extract_esp_charges.py
│   ├── build_complete_nucleotide.py
│   ├── replace_base_charges.py
│   ├── validate_parameterization.py
│   └── create_summary_report.py
├── templates/                               # Template structures
│   ├── A_template.pdb
│   ├── G_template.pdb
│   ├── C_template.pdb
│   ├── T_template.pdb
│   └── U_template.pdb
├── examples/                                # Example parameterizations
│   └── OMG/                                # O6-methylguanine example
└── README.md                                # This file
```

## Manual Steps Required

### 1. Structure Modification
After base extraction, manually add your modifications using a molecular editor.

### 2. Connectivity Definition
Add bond connectivity to Gaussian input files. Format:
```
atom1 atom2 bond_order atom3 bond_order ...
```
Example:
```
1 2 1.0 5 1.5
2 3 1.5 10 1.0
```

### 3. Gaussian Execution
Run the QM calculations:
```bash
g09 BASE_opt.com
# Update ESP input with optimized geometry
g09 BASE_esp.com
```

## Output Files

After successful completion:

| File | Description |
|------|-------------|
| `BASE.lib` | AMBER library file |
| `BASE.frcmod` | Force field modifications |
| `BASE_final.mol2` | Complete nucleotide with charges |
| `BASE_summary.txt` | Parameterization summary report |

## Using the Parameters

In your LEaP script:
```bash
source leaprc.DNA.OL15
source leaprc.gaff
loadamberparams BASE.frcmod
loadoff BASE.lib

# Now use in sequences
dna = sequence {DT DG BASE DA}
```

## Validation Checks

The workflow includes automatic validation:
- ✅ File existence and integrity
- ✅ Total charge calculation
- ✅ Atom count consistency
- ✅ Force field parameter completeness

## Common Modifications

### Methylation
- O6-methylguanine (OMG)
- 5-methylcytosine (5MC)
- N6-methyladenine (6MA)

### Oxidation
- 8-oxoguanine (8OG)
- 5-hydroxymethylcytosine (5HMC)

### Halogenation
- 5-bromouracil (5BRU)
- 5-iodouracil (5IU)

## Troubleshooting

### Issue: Gaussian fails with connectivity error
**Solution**: Check that all atoms are properly connected and bond orders are reasonable.

### Issue: Antechamber fails
**Solution**: Verify the XYZ file has correct format and reasonable geometry.

### Issue: Charge imbalance
**Solution**: Check ESP calculation completed successfully and all base atoms are identified correctly.

### Issue: LEaP cannot load library
**Solution**: Verify MOL2 file has correct atom types and all required parameters are in frcmod.

## Best Practices

1. **Always visualize** structures before and after modification
2. **Check total charge** - typically -1 for nucleotides
3. **Compare with standard bases** for sanity checks
4. **Test with short sequences** before production runs
5. **Document modifications** clearly for reproducibility

## Citation

If you use this workflow, please cite:

1. The AMBER force field papers
2. Gaussian (for QM calculations)
3. This repository

## References

- Cornell et al. (1995) "A Second Generation Force Field for the Simulation of Proteins, Nucleic Acids, and Organic Molecules"
- Bayly et al. (1993) "A well-behaved electrostatic potential based method using charge restraints for deriving atomic charges"
- Wang et al. (2004) "Development and testing of a general amber force field"

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request with clear description

## Support

For issues or questions:
- Open an issue on GitHub
- Check existing documentation
- Review the examples directory

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Original O6-methylguanine parameterization methodology
- AmberTools developers
- 3DNA suite developers

---

**Version**: 2.0  
**Last Updated**: 2024  
**Maintainer**: Computational Chemistry Lab