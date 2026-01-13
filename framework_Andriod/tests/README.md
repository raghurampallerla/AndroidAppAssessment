# Appium Test Framework for Login App

A comprehensive pytest-based Appium framework for automating the Android Login Application.

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Test Structure](#test-structure)
- [Running Tests](#running-tests)
- [Test Cases](#test-cases)
- [Troubleshooting](#troubleshooting)

## Prerequisites

1. **Python 3.8+** installed on your system
2. **Android SDK** installed with `ANDROID_HOME` or `ANDROID_SDK_ROOT` environment variable set
3. **Appium Server** running (default: http://localhost:4723)
4. **Android Emulator or Physical Device** connected
5. **ADB** (Android Debug Bridge) installed and in PATH
6. **Android App APK** built and installed on device/emulator

## Installation

1. **Install Android SDK (if not already installed):**
   
   **Option A: Install via Android Studio (Recommended)**
   - Download and install [Android Studio](https://developer.android.com/studio)
   - Open Android Studio → SDK Manager
   - Install Android SDK Platform-Tools and Android SDK Build-Tools
   - SDK location is typically: `~/Android/Sdk` (Linux/Mac) or `C:\Users\<username>\AppData\Local\Android\Sdk` (Windows)
   
   **Option B: Install via Command Line Tools**
   - Download [Android SDK Command Line Tools](https://developer.android.com/studio#command-tools)
   - Extract and set up SDK

2. **Set Android SDK Environment Variables:**
   
   **Option 1: Use the setup script (Recommended):**
   ```bash
   cd tests
   chmod +x setup_android_sdk.sh
   ./setup_android_sdk.sh
   ```
   
   **Option 2: Manual setup (Linux/Mac):**
   ```bash
   # Add to ~/.bashrc or ~/.zshrc
   export ANDROID_HOME=$HOME/Android/Sdk
   export ANDROID_SDK_ROOT=$HOME/Android/Sdk
   export PATH=$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/tools
   
   # Reload shell configuration
   source ~/.bashrc  # or source ~/.zshrc
   ```
   
   **Windows (PowerShell):**
   ```powershell
   [System.Environment]::SetEnvironmentVariable('ANDROID_HOME', 'C:\Users\<username>\AppData\Local\Android\Sdk', 'User')
   [System.Environment]::SetEnvironmentVariable('ANDROID_SDK_ROOT', 'C:\Users\<username>\AppData\Local\Android\Sdk', 'User')
   ```
   
   **Verify installation:**
   ```bash
   echo $ANDROID_HOME  # Should show SDK path
   adb version         # Should show ADB version
   ```

3. **Install Python dependencies:**
   ```bash
   cd tests
   pip install -r requirements.txt
   ```

4. **Start Appium Server:**
   ```bash
   appium
   ```
   Or use Appium Desktop application.

5. **Verify device connection:**
   ```bash
   adb devices
   ```
   Should show your device/emulator.

6. **Install the app on device (if not already installed):**
   ```bash
   adb install <path-to-apk>
   ```

## Configuration

### Environment Variables

**Required:**
- `ANDROID_HOME` or `ANDROID_SDK_ROOT`: Path to Android SDK (see Installation section above)

**Optional:**
Create a `.env` file in the `tests` directory or set environment variables:

```bash
# Android SDK (REQUIRED - set in your shell profile)
export ANDROID_HOME=$HOME/Android/Sdk
export ANDROID_SDK_ROOT=$HOME/Android/Sdk

# Appium Server
APPIUM_SERVER_URL=http://localhost:4723

# Android Configuration
ANDROID_PLATFORM_VERSION=12.0
DEVICE_NAME=Android Emulator

# App Path (optional - if you want to install APK automatically)
APP_PATH=/path/to/your/app.apk
```

**Note:** The framework will attempt to auto-detect Android SDK if not set, but it's recommended to set `ANDROID_HOME` explicitly.

### App Configuration

Edit `config/app_config.py` to modify:
- App package name and activity
- Test credentials
- Timeouts
- Desired capabilities

## Test Structure

```
tests/
├── config/
│   └── app_config.py          # Appium configuration
├── pages/
│   ├── base_page.py           # Base page object class
│   ├── login_screen.py        # Login screen page object
│   └── success_screen.py      # Success screen page object
├── conftest.py                # Pytest fixtures
├── pytest.ini                 # Pytest configuration
├── requirements.txt           # Python dependencies
├── test_login_validation.py   # Validation tests (TC-VAL-001, TC-VAL-002)
├── test_navigation.py         # Navigation tests (TC-NAV-003)
├── test_lockout.py            # Lockout tests (TC-LOCK-004)
├── test_offline.py            # Offline tests (TC-OFF-005)
└── test_remember_me.py        # Remember me tests (TC-RM-006)
```

## Running Tests

### Run All Tests
```bash
cd tests
pytest
```

### Run Specific Test File
```bash
pytest test_login_validation.py
```

### Run Specific Test Case
```bash
pytest test_login_validation.py::TestLoginValidation::test_tc_val_001_login_button_exists_enabled_successful_login
```

### Run Tests by Marker
```bash
# Run only smoke tests
pytest -m smoke

# Run only security tests
pytest -m security

# Run multiple markers
pytest -m "smoke or regression"
```

### Run Tests in Parallel
```bash
pytest -n auto  # Uses all CPU cores
pytest -n 2     # Uses 2 workers
```

### Generate HTML Report
```bash
pytest --html=reports/report.html --self-contained-html
```

### Verbose Output
```bash
pytest -v
pytest -vv  # Even more verbose
```

## Test Cases

### TC-VAL-001: Login Button Exists, Enabled and Successful Login
- **File**: `test_login_validation.py`
- **Test**: `test_tc_val_001_login_button_exists_enabled_successful_login`
- **Description**: Verifies login button exists, is enabled, and successful login with valid credentials

### TC-VAL-002: Wrong Credentials Show Error Message
- **File**: `test_login_validation.py`
- **Test**: `test_tc_val_002_wrong_credentials_shows_error_message`
- **Description**: Verifies error message is displayed and persists when invalid credentials are entered

### TC-NAV-003: Successful Login Navigates to Target Screen
- **File**: `test_navigation.py`
- **Test**: `test_tc_nav_003_successful_login_navigates_to_target_screen`
- **Description**: Verifies navigation to success screen after successful login

### TC-LOCK-004: Lockout Triggers on 3rd Consecutive Failure
- **File**: `test_lockout.py`
- **Test**: `test_tc_lock_004_lockout_triggers_on_3rd_consecutive_failure`
- **Description**: Verifies account lockout after 3 failed login attempts

### TC-OFF-005: Offline Blocks Login and Shows Message
- **File**: `test_offline.py`
- **Test**: `test_tc_off_005_offline_blocks_login_and_shows_message`
- **Description**: Verifies offline message is shown and login is blocked when network is disabled

### TC-RM-006: Remember Me Persists Credentials Across App Restart
- **File**: `test_remember_me.py`
- **Test**: `test_tc_rm_006_remember_me_persists_credentials_across_app_restart`
- **Description**: Verifies credentials are auto-filled after app restart when remember me is checked

## Page Object Model

The framework uses Page Object Model (POM) pattern:

- **BasePage**: Base class with common element interaction methods
- **LoginScreen**: Methods for interacting with login screen elements
- **SuccessScreen**: Methods for interacting with success screen elements

All elements are identified using `testTag` attributes (as per the app's resource IDs).

## Resource IDs (Test Tags)

The app uses Jetpack Compose with test tags. Reference: `APPIUM_RESOURCE_IDS.md`

**Login Screen:**
- `login_title`
- `username_field`
- `password_field`
- `remember_me_checkbox`
- `login_button`
- `error_message`
- `lockout_message`
- `offline_indicator`

**Success Screen:**
- `success_message`
- `username_display`
- `logout_button`

## Troubleshooting

### Android SDK Not Found Error
**Error:** `Neither ANDROID_HOME nor ANDROID_SDK_ROOT environment variable was exported`

**Solution:**
1. Verify Android SDK is installed:
   ```bash
   ls $HOME/Android/Sdk  # or your SDK location
   ```

2. Set environment variables (see Installation section):
   ```bash
   export ANDROID_HOME=$HOME/Android/Sdk
   export ANDROID_SDK_ROOT=$HOME/Android/Sdk
   ```

3. Verify it's set:
   ```bash
   echo $ANDROID_HOME
   ```

4. If using a different shell session, make sure to add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.)

5. The framework will attempt to auto-detect SDK from common locations, but explicit configuration is recommended.

### Appium Connection Issues
- Verify Appium server is running: `curl http://localhost:4723/wd/hub/status`
- Check ADB connection: `adb devices`
- Verify device is online: `adb shell getprop sys.boot_completed`

### Element Not Found Errors
- Verify test tags are correctly set in the app
- Increase wait timeouts in `app_config.py`
- Check if app is in the correct state/screen

### App Installation Issues
- Ensure APK is built and signed
- Check if app is already installed: `adb shell pm list packages | grep loginapp`
- Uninstall previous version: `adb uninstall com.example.loginapp`

### Network/Offline Test Issues
- Some emulators may not properly simulate offline mode
- Use physical device or configure emulator network settings
- Verify `set_network_connection` is supported on your device

### Timeout Issues
- Increase timeouts in `app_config.py`
- Add explicit waits in test code
- Check device performance/CPU usage

## Best Practices

1. **Always use fixtures**: Use `fresh_app_state` fixture for tests that need clean state
2. **Wait for elements**: Don't assume elements are immediately available
3. **Clean up**: Tests should clean up after themselves (handled by fixtures)
4. **Isolated tests**: Each test should be independent and not rely on others
5. **Meaningful assertions**: Include clear error messages in assertions

## Reporting

Test reports are generated in `tests/reports/` directory:
- HTML report: `report.html`
- Console output with timestamps
- Failed test screenshots (if configured)

## Contributing

When adding new tests:
1. Follow existing naming conventions
2. Use appropriate markers (`@pytest.mark.smoke`, etc.)
3. Add docstrings explaining test purpose
4. Update this README if adding new test categories

## Support

For issues or questions:
1. Check logs in `tests/reports/`
2. Enable verbose logging: `pytest -vv`
3. Check Appium server logs
4. Review device logs: `adb logcat`
