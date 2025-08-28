#!/bin/bash

# Campus Jobs Board - Test Runner Script
# This script runs the complete test suite with coverage reporting

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$PROJECT_DIR/venv"
COVERAGE_DIR="$PROJECT_DIR/htmlcov"
COVERAGE_FILE="$PROJECT_DIR/coverage.xml"
TEST_RESULTS_DIR="$PROJECT_DIR/test-results"

# Functions
print_header() {
    echo -e "\n${BLUE}================================${NC}"
    echo -e "${BLUE}  Campus Jobs Board - Tests${NC}"
    echo -e "${BLUE}================================${NC}\n"
}

print_section() {
    echo -e "\n${YELLOW}=== $1 ===${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

check_venv() {
    if [[ ! -d "$VENV_DIR" ]]; then
        print_error "Virtual environment not found at $VENV_DIR"
        print_info "Please create a virtual environment first:"
        echo "python3 -m venv venv"
        echo "source venv/bin/activate"
        echo "pip install -r requirements.txt"
        exit 1
    fi
}

activate_venv() {
    print_info "Activating virtual environment..."
    source "$VENV_DIR/bin/activate"
    print_success "Virtual environment activated"
}

check_dependencies() {
    print_info "Checking dependencies..."
    
    if ! python -c "import django" 2>/dev/null; then
        print_error "Django not found. Installing dependencies..."
        pip install -r requirements.txt
    fi
    
    if ! python -c "import pytest" 2>/dev/null; then
        print_error "pytest not found. Installing dependencies..."
        pip install -r requirements.txt
    fi
    
    print_success "Dependencies checked"
}

setup_test_env() {
    print_info "Setting up test environment..."
    
    # Create test directories
    mkdir -p "$TEST_RESULTS_DIR"
    mkdir -p "$COVERAGE_DIR"
    
    # Set Django settings
    export DJANGO_SETTINGS_MODULE=campusjobs.settings.dev
    
    # Run migrations
    print_info "Running migrations..."
    python manage.py migrate --verbosity=0
    
    print_success "Test environment ready"
}

run_tests() {
    print_section "Running Test Suite"
    
    # Run tests with coverage
    print_info "Running tests with coverage..."
    
    if pytest \
        --cov=campusjobs \
        --cov=accounts \
        --cov=orgs \
        --cov=jobs \
        --cov=moderation \
        --cov=api \
        --cov-report=term-missing \
        --cov-report=html:htmlcov \
        --cov-report=xml:coverage.xml \
        --cov-fail-under=85 \
        --junitxml="$TEST_RESULTS_DIR/junit.xml" \
        --html="$TEST_RESULTS_DIR/report.html" \
        --self-contained-html \
        --verbose \
        --tb=short \
        --maxfail=10 \
        --durations=10; then
        
        print_success "All tests passed!"
    else
        print_error "Some tests failed. Check the output above."
        exit 1
    fi
}

run_security_tests() {
    print_section "Running Security Tests"
    
    print_info "Running authentication and security tests..."
    
    if pytest \
        -m "security or auth" \
        --cov=accounts \
        --cov-report=term-missing \
        --verbose; then
        
        print_success "Security tests passed!"
    else
        print_error "Security tests failed!"
        exit 1
    fi
}

run_api_tests() {
    print_section "Running API Tests"
    
    print_info "Running API endpoint tests..."
    
    if pytest \
        -m "api" \
        --cov=api \
        --cov-report=term-missing \
        --verbose; then
        
        print_success "API tests passed!"
    else
        print_error "API tests failed!"
        exit 1
    fi
}

run_moderation_tests() {
    print_section "Running Moderation Tests"
    
    print_info "Running moderation system tests..."
    
    if pytest \
        -m "moderation" \
        --cov=moderation \
        --cov-report=term-missing \
        --verbose; then
        
        print_success "Moderation tests passed!"
    else
        print_error "Moderation tests failed!"
        exit 1
    fi
}

generate_coverage_report() {
    print_section "Coverage Report"
    
    if [[ -f "$COVERAGE_FILE" ]]; then
        print_info "Coverage report generated:"
        echo "  HTML: $COVERAGE_DIR/index.html"
        echo "  XML: $COVERAGE_FILE"
        
        # Show coverage summary
        coverage report --show-missing
    else
        print_error "Coverage report not generated"
    fi
}

run_linting() {
    print_section "Code Quality Checks"
    
    print_info "Running code formatting check..."
    if black --check --diff .; then
        print_success "Code formatting is correct"
    else
        print_error "Code formatting issues found. Run 'black .' to fix."
    fi
    
    print_info "Running import sorting check..."
    if isort --check-only --diff .; then
        print_success "Import sorting is correct"
    else
        print_error "Import sorting issues found. Run 'isort .' to fix."
    fi
    
    print_info "Running linting..."
    if flake8 .; then
        print_success "No linting issues found"
    else
        print_error "Linting issues found"
    fi
}

cleanup() {
    print_info "Cleaning up..."
    
    # Remove test database
    if [[ -f "db.sqlite3" ]]; then
        rm db.sqlite3
    fi
    
    # Remove test media files
    if [[ -d "media" ]]; then
        rm -rf media
    fi
    
    print_success "Cleanup complete"
}

show_results() {
    print_section "Test Results Summary"
    
    if [[ -d "$COVERAGE_DIR" ]]; then
        print_info "Coverage reports available at:"
        echo "  $COVERAGE_DIR/index.html"
    fi
    
    if [[ -d "$TEST_RESULTS_DIR" ]]; then
        print_info "Test results available at:"
        echo "  $TEST_RESULTS_DIR/report.html"
        echo "  $TEST_RESULTS_DIR/junit.xml"
    fi
    
    print_success "Test run completed successfully!"
}

# Main execution
main() {
    print_header
    
    # Parse command line arguments
    RUN_SECURITY=false
    RUN_API=false
    RUN_MODERATION=false
    RUN_LINTING=false
    SKIP_CLEANUP=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --security)
                RUN_SECURITY=true
                shift
                ;;
            --api)
                RUN_API=true
                shift
                ;;
            --moderation)
                RUN_MODERATION=true
                shift
                ;;
            --linting)
                RUN_LINTING=true
                shift
                ;;
            --no-cleanup)
                SKIP_CLEANUP=true
                shift
                ;;
            --help)
                echo "Usage: $0 [OPTIONS]"
                echo "Options:"
                echo "  --security     Run security tests only"
                echo "  --api          Run API tests only"
                echo "  --moderation   Run moderation tests only"
                echo "  --linting      Run code quality checks"
                echo "  --no-cleanup   Skip cleanup after tests"
                echo "  --help         Show this help message"
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                exit 1
                ;;
        esac
    done
    
    # Check environment
    check_venv
    activate_venv
    check_dependencies
    
    # Setup test environment
    setup_test_env
    
    # Run tests based on options
    if [[ "$RUN_SECURITY" == true ]]; then
        run_security_tests
    elif [[ "$RUN_API" == true ]]; then
        run_api_tests
    elif [[ "$RUN_MODERATION" == true ]]; then
        run_moderation_tests
    else
        # Run full test suite
        run_tests
    fi
    
    # Run linting if requested
    if [[ "$RUN_LINTING" == true ]]; then
        run_linting
    fi
    
    # Generate coverage report
    generate_coverage_report
    
    # Cleanup unless skipped
    if [[ "$SKIP_CLEANUP" == false ]]; then
        cleanup
    fi
    
    # Show results
    show_results
}

# Run main function with all arguments
main "$@"
