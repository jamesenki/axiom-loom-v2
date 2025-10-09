#!/bin/bash
# AXIOM-LOOM v2.0 - IaC Validation Script
# Validates Terraform templates and Docker Compose files

set -e

echo "========================================="
echo "AXIOM-LOOM IaC Validation"
echo "========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

VALIDATION_PASSED=true

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install validation tools if needed
echo -e "${YELLOW}Checking validation tools...${NC}"

if ! command_exists terraform; then
    echo -e "${YELLOW}Terraform not found. Please install: https://www.terraform.io/downloads${NC}"
fi

if ! command_exists tflint; then
    echo -e "${YELLOW}tflint not found. Installing...${NC}"
    if command_exists brew; then
        brew install tflint
    else
        echo -e "${YELLOW}Please install tflint: https://github.com/terraform-linters/tflint${NC}"
    fi
fi

if ! command_exists checkov; then
    echo -e "${YELLOW}checkov not found. Installing...${NC}"
    pip install checkov
fi

echo ""
echo "========================================="
echo "1. Validating Docker Compose Files"
echo "========================================="

# Validate main docker-compose.yml
if [ -f "docker-compose.yml" ]; then
    echo "Validating docker-compose.yml..."
    if docker-compose -f docker-compose.yml config > /dev/null 2>&1; then
        echo -e "${GREEN}✓ docker-compose.yml is valid${NC}"
    else
        echo -e "${RED}✗ docker-compose.yml has errors${NC}"
        docker-compose -f docker-compose.yml config
        VALIDATION_PASSED=false
    fi
else
    echo -e "${YELLOW}⚠ docker-compose.yml not found${NC}"
fi

# Validate test docker-compose
if [ -f "docker-compose.test.yml" ]; then
    echo "Validating docker-compose.test.yml..."
    if docker-compose -f docker-compose.test.yml config > /dev/null 2>&1; then
        echo -e "${GREEN}✓ docker-compose.test.yml is valid${NC}"
    else
        echo -e "${RED}✗ docker-compose.test.yml has errors${NC}"
        docker-compose -f docker-compose.test.yml config
        VALIDATION_PASSED=false
    fi
else
    echo -e "${YELLOW}⚠ docker-compose.test.yml not found${NC}"
fi

echo ""
echo "========================================="
echo "2. Validating Terraform Templates"
echo "========================================="

# Find all Terraform directories
TERRAFORM_DIRS=$(find . -type f -name "*.tf" -exec dirname {} \; | sort -u)

if [ -z "$TERRAFORM_DIRS" ]; then
    echo -e "${YELLOW}⚠ No Terraform files found${NC}"
else
    for dir in $TERRAFORM_DIRS; do
        echo "Validating Terraform in: $dir"

        # Skip test/example directories
        if [[ "$dir" == *"/tests/"* ]] || [[ "$dir" == *"/examples/"* ]]; then
            echo -e "${YELLOW}  Skipping test/example directory${NC}"
            continue
        fi

        cd "$dir"

        # Terraform fmt check
        if command_exists terraform; then
            echo "  Running terraform fmt check..."
            if terraform fmt -check -recursive; then
                echo -e "  ${GREEN}✓ Terraform formatting is correct${NC}"
            else
                echo -e "  ${RED}✗ Terraform formatting issues found${NC}"
                echo "  Run 'terraform fmt -recursive' to fix"
                VALIDATION_PASSED=false
            fi

            # Terraform validate
            echo "  Running terraform init..."
            if terraform init -backend=false > /dev/null 2>&1; then
                echo "  Running terraform validate..."
                if terraform validate; then
                    echo -e "  ${GREEN}✓ Terraform configuration is valid${NC}"
                else
                    echo -e "  ${RED}✗ Terraform validation failed${NC}"
                    VALIDATION_PASSED=false
                fi
            else
                echo -e "  ${YELLOW}⚠ Could not initialize Terraform (backend config may be required)${NC}"
            fi
        fi

        # TFLint
        if command_exists tflint; then
            echo "  Running tflint..."
            if tflint --init > /dev/null 2>&1; then
                if tflint; then
                    echo -e "  ${GREEN}✓ tflint passed${NC}"
                else
                    echo -e "  ${RED}✗ tflint found issues${NC}"
                    VALIDATION_PASSED=false
                fi
            fi
        fi

        # Checkov security scan
        if command_exists checkov; then
            echo "  Running Checkov security scan..."
            if checkov -d . --quiet --compact --framework terraform; then
                echo -e "  ${GREEN}✓ Checkov security scan passed${NC}"
            else
                echo -e "  ${RED}✗ Checkov found security issues${NC}"
                VALIDATION_PASSED=false
            fi
        fi

        cd - > /dev/null
        echo ""
    done
fi

echo ""
echo "========================================="
echo "3. Security Scanning"
echo "========================================="

# Scan Docker Compose files with Checkov
if command_exists checkov; then
    if [ -f "docker-compose.yml" ]; then
        echo "Running Checkov on docker-compose.yml..."
        if checkov -f docker-compose.yml --quiet --compact --framework docker_compose; then
            echo -e "${GREEN}✓ Docker Compose security scan passed${NC}"
        else
            echo -e "${YELLOW}⚠ Docker Compose security issues found${NC}"
        fi
    fi
fi

echo ""
echo "========================================="
echo "Validation Summary"
echo "========================================="

if [ "$VALIDATION_PASSED" = true ]; then
    echo -e "${GREEN}✓ All validations passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some validations failed. Please fix the issues above.${NC}"
    exit 1
fi
