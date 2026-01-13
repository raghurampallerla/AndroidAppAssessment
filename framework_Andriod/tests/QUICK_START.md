# Quick Start Guide

## Setup (One-time)

1. **Install Android SDK and set environment variables:**
   
   **Quick setup using helper script:**
   ```bash
   cd tests
   ./setup_android_sdk.sh
   ```
   
   **Or manually:**
   If you have Android Studio installed, SDK is typically at `~/Android/Sdk`:
   ```bash
   export ANDROID_HOME=$HOME/Android/Sdk
   export ANDROID_SDK_ROOT=$HOME/Android/Sdk
   export PATH=$PATH:$ANDROID_HOME/platform-tools
   
   # Add to ~/.bashrc or ~/.zshrc to make permanent
   echo 'export ANDROID_HOME=$HOME/Android/Sdk' >> ~/.bashrc
   echo 'export ANDROID_SDK_ROOT=$HOME/Android/Sdk' >> ~/.bashrc
   echo 'export PATH=$PATH:$ANDROID_HOME/platform-tools' >> ~/.bashrc
   source ~/.bashrc
   ```
   
   Verify:
   ```bash
   echo $ANDROID_HOME
   adb version
   ```

2. **Install dependencies:**
   ```bash
   cd tests
   pip install -r requirements.txt
   ```

3. **Start Appium Server:**
   ```bash
   appium
   ```

4. **Verify device is connected:**
   ```bash
   adb devices
   ```

## Running Tests

### Quick Commands

```bash
# Run all tests
pytest

# Run with HTML report
pytest --html=reports/report.html

# Run specific test file
pytest test_login_validation.py

# Run specific test
pytest test_login_validation.py::TestLoginValidation::test_tc_val_001_login_button_exists_enabled_successful_login

# Run by marker
pytest -m smoke          # Smoke tests only
pytest -m security       # Security tests only

# Run in parallel
pytest -n auto
```

### Using the Shell Script

```bash
chmod +x run_tests.sh
./run_tests.sh              # Run all tests
./run_tests.sh --smoke      # Run smoke tests
./run_tests.sh --parallel   # Run in parallel
```

## Test Cases Summary

| Test ID | Test Case | File | Marker |
|---------|-----------|------|--------|
| TC-VAL-001 | Login button exists, enabled, successful login | test_login_validation.py | smoke |
| TC-VAL-002 | Wrong credentials show error | test_login_validation.py | smoke |
| TC-NAV-003 | Successful login navigates | test_navigation.py | smoke |
| TC-LOCK-004 | Lockout on 3rd failure | test_lockout.py | security |
| TC-OFF-005 | Offline blocks login | test_offline.py | network |
| TC-RM-006 | Remember me persists | test_remember_me.py | feature |

## Common Issues

### Android SDK Not Found
**Error:** `Neither ANDROID_HOME nor ANDROID_SDK_ROOT environment variable was exported`

**Quick Fix:**
```bash
export ANDROID_HOME=$HOME/Android/Sdk
export ANDROID_SDK_ROOT=$HOME/Android/Sdk
```

If SDK is in a different location, update the path accordingly. See README.md for detailed setup instructions.

### Import Errors
- Make sure you're running pytest from the `tests/` directory
- Or use: `python -m pytest` from project root

### Appium Connection
- Check Appium server: `curl http://localhost:4723/wd/hub/status`
- Verify device: `adb devices`

### Element Not Found
- Check if test tags are correctly set in app
- Increase timeout in `config/app_config.py`
- Verify app is on correct screen

## Configuration

Edit `config/app_config.py` for:
- App package/activity
- Test credentials
- Timeouts
- Device settings
