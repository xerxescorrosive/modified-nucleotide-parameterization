#!/bin/bash

# Build AMBER library file using LEaP
# Usage: ./build_leap_library.sh BASE_NAME

if [ $# -ne 1 ]; then
    echo "Usage: $0 BASE_NAME"
    exit 1
fi

BASE_NAME=$1

# Check if required files exist
if [ ! -f "${BASE_NAME}_nucleotide.mol2" ]; then
    echo "Error: ${BASE_NAME}_nucleotide.mol2 not found"
    exit 1
fi

if [ ! -f "${BASE_NAME}.frcmod" ]; then
    echo "Error: ${BASE_NAME}.frcmod not found"
    exit 1
fi

echo "Building AMBER library for ${BASE_NAME}..."

# Create LEaP input script
cat > leap_build_${BASE_NAME}.in << EOF
# LEaP script to build library file for modified nucleotide ${BASE_NAME}

# Load standard force fields
source leaprc.DNA.OL15
source leaprc.gaff

# Load force field modifications
loadamberparams ${BASE_NAME}.frcmod

# Load the nucleotide structure
${BASE_NAME} = loadmol2 ${BASE_NAME}_nucleotide.mol2

# Check the structure
desc ${BASE_NAME}
check ${BASE_NAME}

# Save as library file
saveoff ${BASE_NAME} ${BASE_NAME}.lib

# Save a test prmtop to verify
saveamberparm ${BASE_NAME} ${BASE_NAME}_test.prmtop ${BASE_NAME}_test.inpcrd

quit
EOF

# Run LEaP
echo "Running LEaP..."
tleap -f leap_build_${BASE_NAME}.in > leap_build_${BASE_NAME}.log 2>&1

# Check if library was created
if [ -f "${BASE_NAME}.lib" ]; then
    echo "Success! Created ${BASE_NAME}.lib"
    echo ""
    echo "Library file statistics:"
    grep "!entry.${BASE_NAME}.unit.atoms" ${BASE_NAME}.lib | head -5
    echo ""
    echo "To use this library in your simulations, add to your LEaP script:"
    echo "  loadamberparams ${BASE_NAME}.frcmod"
    echo "  loadoff ${BASE_NAME}.lib"
else
    echo "Error: Failed to create ${BASE_NAME}.lib"
    echo "Check leap_build_${BASE_NAME}.log for errors"
    tail -20 leap_build_${BASE_NAME}.log
    exit 1
fi