#!/bin/bash

################################################################################
# Modified Nucleotide Parameterization Workflow
# Based on O6-methylguanine parameterization methodology
# Author: Computational Chemistry Lab
# Version: 2.0
################################################################################

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check arguments
if [ $# -ne 2 ]; then
    echo "Usage: $0 BASE_NAME BASE_TYPE"
    echo ""
    echo "  BASE_NAME: 3-letter code for your modified base (e.g., OMG, 8OG, 5MC)"
    echo "  BASE_TYPE: Template base type (A, G, C, T, or U)"
    echo ""
    echo "Example: $0 OMG G"
    echo "         (for O6-methylguanine based on guanine)"
    exit 1
fi

BASE_NAME=$1
BASE_TYPE=$2
WORKDIR=$(pwd)

# Validate base type
if [[ ! "$BASE_TYPE" =~ ^[AGCTU]$ ]]; then
    print_error "Invalid base type: $BASE_TYPE. Must be A, G, C, T, or U"
    exit 1
fi

print_info "==============================================="
print_info "Modified Nucleotide Parameterization Workflow"
print_info "Modified Base: $BASE_NAME"
print_info "Template Base: $BASE_TYPE"
print_info "Working Directory: $WORKDIR"
print_info "==============================================="

# Create working directory for this parameterization
mkdir -p ${BASE_NAME}_parameterization
cd ${BASE_NAME}_parameterization

# Step 1: Activate AmberTools environment
print_info "Step 1: Checking AmberTools environment..."
if ! command -v antechamber &> /dev/null; then
    print_warning "Antechamber not found. Attempting to activate amb-env..."
    source ~/anaconda3/etc/profile.d/conda.sh
    conda activate amb-env
fi

if ! command -v antechamber &> /dev/null; then
    print_error "Antechamber still not found. Please ensure AmberTools is installed."
    exit 1
fi
print_success "AmberTools environment ready"

# Step 2: Generate template nucleotide structure
print_info "Step 2: Generating template nucleotide structure..."
python ../scripts/generate_template_nucleotide.py $BASE_TYPE ${BASE_NAME}_template.pdb
print_success "Template structure generated: ${BASE_NAME}_template.pdb"

# Step 3: Extract base for modification
print_info "Step 3: Extracting base from template..."
python ../scripts/extract_base_from_nucleotide.py ${BASE_NAME}_template.pdb ${BASE_NAME}_base.pdb
print_success "Base extracted: ${BASE_NAME}_base.pdb"

echo ""
print_warning "MANUAL STEP REQUIRED:"
print_warning "Please modify ${BASE_NAME}_base.pdb to add your chemical modifications"
print_warning "Use PyMOL, VMD, or any molecular editor"
print_warning "Save the modified structure as: ${BASE_NAME}_base_modified.pdb"
echo ""
read -p "Press Enter when you have finished modifying the base structure..."

# Verify modified file exists
if [ ! -f "${BASE_NAME}_base_modified.pdb" ]; then
    print_error "Modified base file not found: ${BASE_NAME}_base_modified.pdb"
    exit 1
fi

# Step 4: Convert to XYZ for Gaussian
print_info "Step 4: Converting modified base to XYZ format..."
obabel ${BASE_NAME}_base_modified.pdb -O ${BASE_NAME}_base.xyz
print_success "XYZ file created: ${BASE_NAME}_base.xyz"

# Step 5: Prepare Gaussian input files
print_info "Step 5: Preparing Gaussian input files..."
python ../scripts/prepare_gaussian_inputs.py ${BASE_NAME}_base.xyz ${BASE_NAME}
print_success "Gaussian input files created:"
print_success "  - ${BASE_NAME}_opt.com (geometry optimization)"
print_success "  - ${BASE_NAME}_esp.com (ESP charge calculation)"

echo ""
print_warning "MANUAL STEPS REQUIRED:"
print_warning "1. Add connectivity information to both Gaussian input files"
print_warning "2. Run Gaussian calculations:"
print_warning "   a) g09 ${BASE_NAME}_opt.com"
print_warning "   b) Update ${BASE_NAME}_esp.com with optimized geometry"
print_warning "   c) g09 ${BASE_NAME}_esp.com"
echo ""
read -p "Press Enter when Gaussian calculations are complete..."

# Verify Gaussian output exists
if [ ! -f "${BASE_NAME}_esp.log" ]; then
    print_error "${BASE_NAME}_esp.log not found. Please complete Gaussian calculations."
    exit 1
fi

# Step 6: Extract ESP charges
print_info "Step 6: Extracting ESP charges from Gaussian output..."
python ../scripts/extract_esp_charges.py ${BASE_NAME}_esp.log ${BASE_NAME}_esp_charges.txt
print_success "ESP charges extracted: ${BASE_NAME}_esp_charges.txt"

# Step 7: Create complete nucleotide with modified base
print_info "Step 7: Building complete nucleotide structure..."
python ../scripts/build_complete_nucleotide.py \
    ${BASE_NAME}_base_modified.pdb \
    ${BASE_NAME}_template.pdb \
    ${BASE_NAME}_nucleotide.xyz
print_success "Complete nucleotide XYZ created: ${BASE_NAME}_nucleotide.xyz"

# Step 8: Convert to MOL2 and assign GAFF types
print_info "Step 8: Converting to MOL2 and assigning GAFF atom types..."
antechamber -i ${BASE_NAME}_nucleotide.xyz -fi xyz \
            -o ${BASE_NAME}_nucleotide_gaff.mol2 -fo mol2 \
            -at gaff -nc -1 -c bcc

# Step 9: Replace base charges with ESP charges
print_info "Step 9: Replacing base charges with QM-calculated ESP charges..."
python ../scripts/replace_base_charges.py \
    ${BASE_NAME}_nucleotide_gaff.mol2 \
    ${BASE_NAME}_esp_charges.txt \
    ${BASE_NAME}_base_modified.pdb \
    ${BASE_NAME}_final.mol2
print_success "Final MOL2 with correct charges: ${BASE_NAME}_final.mol2"

# Step 10: Generate force field parameters
print_info "Step 10: Generating force field modification file..."
parmchk2 -i ${BASE_NAME}_final.mol2 -f mol2 -o ${BASE_NAME}.frcmod
print_success "Force field parameters generated: ${BASE_NAME}.frcmod"

# Step 11: Create AMBER library file
print_info "Step 11: Creating AMBER library file..."
cat > leap_build.in << EOF
# Load force fields
source leaprc.DNA.OL15
source leaprc.gaff

# Load parameters
loadamberparams ${BASE_NAME}.frcmod

# Load modified nucleotide
${BASE_NAME} = loadmol2 ${BASE_NAME}_final.mol2

# Check structure
check ${BASE_NAME}
desc ${BASE_NAME}

# Save library
saveoff ${BASE_NAME} ${BASE_NAME}.lib

# Create test files
saveamberparm ${BASE_NAME} ${BASE_NAME}_test.prmtop ${BASE_NAME}_test.inpcrd

quit
EOF

tleap -f leap_build.in > leap_build.log 2>&1

if [ -f "${BASE_NAME}.lib" ]; then
    print_success "AMBER library created: ${BASE_NAME}.lib"
else
    print_error "Failed to create library. Check leap_build.log"
    exit 1
fi

# Step 12: Validation
print_info "Step 12: Validating parameterization..."
python ../scripts/validate_parameterization.py ${BASE_NAME}

# Create summary report
print_info "Creating summary report..."
python ../scripts/create_summary_report.py ${BASE_NAME} > ${BASE_NAME}_summary.txt

print_success "==============================================="
print_success "Parameterization Complete!"
print_success "==============================================="
echo ""
echo "Generated files:"
echo "  - ${BASE_NAME}.lib       : AMBER library file"
echo "  - ${BASE_NAME}.frcmod    : Force field parameters"
echo "  - ${BASE_NAME}_final.mol2: Complete nucleotide with charges"
echo "  - ${BASE_NAME}_summary.txt: Parameterization summary"
echo ""
echo "To use in AMBER simulations:"
echo "  loadamberparams ${BASE_NAME}.frcmod"
echo "  loadoff ${BASE_NAME}.lib"
echo ""
echo "Files have been saved in: ${WORKDIR}/${BASE_NAME}_parameterization/"
echo "==============================================="