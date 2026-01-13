#!/bin/bash

# =========================================
# Appium Test Runner
# =========================================

echo "========================================="
echo "Appium Test Runner"
echo "========================================="

# ---------------------------
# Check dependencies
# ---------------------------
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

if ! python3 -c "import pytest" &> /dev/null; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
fi

# ---------------------------
# Check Appium server
# ---------------------------
if ! curl -s http://localhost:4723/wd/hub/status > /dev/null; then
    echo "Warning: Appium server may not be running at http://localhost:4723"
    echo "Please start Appium server before running tests"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# ---------------------------
# Create reports directory
# ---------------------------
mkdir -p reports

# ---------------------------
# Parse command line arguments
# ---------------------------
case "$1" in
    --smoke)
        echo "Running smoke tests..."
        python3 -m pytest -m smoke -v
        ;;
    --all)
        echo "Running all tests..."
        python3 -m pytest -v
        ;;
    --parallel)
        echo "Running tests in parallel..."
        python3 -m pytest -n auto -v
        ;;
    --remember-only)
        echo "Running only Remember Me tests..."
        python3 -m pytest \
            tests/test_remember_me.py::TestRememberMe::test_tc_rm_006_remember_me_persists_credentials_across_app_restart \
            tests/test_remember_me.py::TestRememberMe::test_tc_rm_006_remember_me_persists_after_logout \
            -v
        ;;
    --help|-h)
        echo "Usage: ./run_tests.sh [option]"
        echo ""
        echo "Options:"
        echo "  --smoke           Run only smoke tests"
        echo "  --all             Run all tests (default)"
        echo "  --parallel        Run tests in parallel"
        echo "  --remember-only   Run only the Remember Me test cases"
        echo "  --help            Show this help message"
        exit 0
        ;;
    *)
        echo "Running all tests (default)..."
        python3 -m pytest -v
        ;;
esac

echo "========================================="
echo "Tests completed. Check reports/ directory for HTML report."
echo "========================================="

