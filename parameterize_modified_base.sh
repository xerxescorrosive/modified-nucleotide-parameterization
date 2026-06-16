#!/bin/bash

# Main workflow script for parameterizing modified nucleotides
# Based on O6-methylguanine parameterization workflow
# Author: Generated from analysis of OMG parameterization

# Usage: ./parameterize_modified_base.sh BASE_NAME SEQUENCE
# Example: ./parameterize_modified_base.sh OMG G
# Example: ./parameterize_modified_base.sh 8OXG G

set -e  # Exit on error

# Check arguments
if [ $# -ne 2 ]; then
    echo "Usage: $0 BASE_NAME SEQUENCE"
    echo "  BASE_NAME: 3-letter code for your modified base (e.g., OMG)"
    echo "  SEQUENCE: Single letter base type (A, G, C, T, or U)"
    exit 1
fi

BASE_NAME=$1
SEQUENCE=$2
WORKDIR=$(pwd)

echo "==============================================="
echo "Modified Nucleotide Parameterization Workflow"
echo "Base: $BASE_NAME"
echo "Sequence: $SEQUENCE"
echo "==============================================="

# Step 1: Activate AmberTools environment
echo "Step 1: Activating AmberTools environment..."
source ~/anaconda3/etc/profile.d/conda.sh
conda activate amb-env

# Step 2: Generate initial nucleotide structure
echo "Step 2: Generating initial nucleotide structure with fiber..."
if [ "$SEQUENCE" == "G" ] || [ "$SEQUENCE" == "C" ]; then
    fiber -seq=${SEQUENCE}${SEQUENCE} -single ${BASE_NAME}_initial.pdb
elif [ "$SEQUENCE" == "A" ] || [ "$SEQUENCE" == "T" ]; then
    fiber -b -seq=${SEQUENCE}${SEQUENCE} -single ${BASE_NAME}_initial.pdb
elif [ "$SEQUENCE" == "U" ]; then
    fiber -rna -seq=${SEQUENCE}${SEQUENCE} -single ${BASE_NAME}_initial.pdb
else
    echo "Error: Unknown sequence type $SEQUENCE"
    exit 1
fi

echo "Initial structure generated: ${BASE_NAME}_initial.pdb"
echo "IMPORTANT: Manually modify ${BASE_NAME}_initial.pdb to add your modifications"
echo "Press Enter when you have finished modifying the structure..."
read

# Step 3: Extract base for Gaussian optimization
echo "Step 3: Extracting base from nucleotide..."
python extract_base.py ${BASE_NAME}_initial.pdb ${BASE_NAME}_base.pdb

# Step 4: Prepare Gaussian input files
echo "Step 4: Preparing Gaussian input files..."
python prepare_gaussian.py ${BASE_NAME}_base.pdb ${BASE_NAME}

echo "Generated Gaussian input files:"
echo "  - ${BASE_NAME}_opt.com (geometry optimization)"
echo "  - ${BASE_NAME}_esp.com (ESP charge calculation)"

# Step 5: Run Gaussian calculations
echo "Step 5: Running Gaussian calculations..."
echo "Please run the following Gaussian jobs:"
echo "  1. g09 ${BASE_NAME}_opt.com"
echo "  2. g09 ${BASE_NAME}_esp.com"
echo "Press Enter when Gaussian jobs are complete..."
read

# Check if Gaussian output exists
if [ ! -f "${BASE_NAME}_esp.log" ]; then
    echo "Error: ${BASE_NAME}_esp.log not found. Please run Gaussian calculations first."
    exit 1
fi

# Step 6: Extract ESP charges
echo "Step 6: Extracting ESP charges from Gaussian output..."
python extract_esp_charges.py ${BASE_NAME}_esp.log ${BASE_NAME}_charges.txt

# Step 7: Run antechamber
echo "Step 7: Running antechamber to generate mol2 with GAFF types..."
antechamber -fi gout -i ${BASE_NAME}_esp.log -fo mol2 -o ${BASE_NAME}_gaff.mol2 -c resp -at gaff -nc 0

# Step 8: Generate frcmod file
echo "Step 8: Generating force field modification file..."
parmchk2 -i ${BASE_NAME}_gaff.mol2 -f mol2 -o ${BASE_NAME}.frcmod

# Step 9: Create complete nucleotide mol2
echo "Step 9: Creating complete nucleotide structure..."
python build_nucleotide.py ${BASE_NAME}_gaff.mol2 ${BASE_NAME}_initial.pdb ${BASE_NAME}_nucleotide.mol2

# Step 10: Build library file in LEaP
echo "Step 10: Building AMBER library file..."
./build_leap_library.sh ${BASE_NAME}

echo "==============================================="
echo "Parameterization Complete!"
echo "Generated files:"
echo "  - ${BASE_NAME}.lib    : AMBER library file"
echo "  - ${BASE_NAME}.frcmod : Force field parameters"
echo "  - ${BASE_NAME}_nucleotide.mol2 : Complete nucleotide structure"
echo "==============================================="
echo ""
echo "To use in AMBER simulations, add to your LEaP script:"
echo "  loadamberparams ${BASE_NAME}.frcmod"
echo "  loadoff ${BASE_NAME}.lib"
echo "==============================================="