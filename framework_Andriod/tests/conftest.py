"""
Pytest configuration and fixtures for Appium tests
"""
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from typing import Generator
import time
import sys

from config.app_config import AppConfig, ensure_android_sdk_configured


@pytest.fixture(scope="session")
def driver() -> Generator[webdriver.Remote, None, None]:
    """
    Main Appium driver fixture - creates and closes driver session
    """
    # Check Android SDK configuration before attempting to create driver
    try:
        ensure_android_sdk_configured()
    except EnvironmentError as e:
        print(str(e), file=sys.stderr)
        pytest.exit("Android SDK not configured. Please set ANDROID_HOME or ANDROID_SDK_ROOT.")
    
    options = UiAutomator2Options()
    
    # Set all capabilities
    caps = AppConfig.get_desired_capabilities()
    for key, value in caps.items():
        setattr(options, key.replace("-", "_"), value)
    
    # Create driver instance
    driver = webdriver.Remote(
        command_executor=AppConfig.APPIUM_SERVER_URL,
        options=options
    )
    
    # Set implicit wait
    driver.implicitly_wait(AppConfig.IMPLICIT_WAIT)
    
    yield driver
    
    # Cleanup
    try:
        driver.quit()
    except Exception:
        pass


@pytest.fixture(scope="function")
def reset_app(driver: webdriver.Remote) -> Generator[None, None, None]:
    """
    Reset app state before each test
    """
    try:
        # Terminate the app to reset state
        driver.terminate_app(AppConfig.APP_PACKAGE)
        time.sleep(1)
        
        # Activate the app (this will restart it)
        driver.activate_app(AppConfig.APP_PACKAGE)
        time.sleep(2)  # Wait for app to restart
    except Exception as e:
        print(f"Warning: Could not reset app: {e}")
    
    yield
    
    # Optional: Cleanup after test
    pass


@pytest.fixture(scope="function")
def fresh_app_state(driver: webdriver.Remote, reset_app) -> Generator[None, None, None]:
    """
    Ensures app is in fresh state - clears app data if needed
    Also ensures network is enabled (previous tests may have disabled it)
    """
    # CRITICAL: Ensure network is enabled before each test
    try:
        driver.set_network_connection(6)  # All network connections enabled
        time.sleep(1)  # Wait for network state to update
    except Exception as e:
        print(f"Warning: Could not enable network in fresh_app_state: {e}")
    
    try:
        # Terminate the app
        driver.terminate_app(AppConfig.APP_PACKAGE)
        time.sleep(1)
        
        # Activate the app (this will restart it fresh)
        driver.activate_app(AppConfig.APP_PACKAGE)
        time.sleep(2)
    except Exception as e:
        print(f"Warning: Could not reset app state: {e}")
    
    yield
    
    # Ensure network is enabled after test (in case it was disabled during test)
    try:
        driver.set_network_connection(6)
        time.sleep(1)
    except:
        pass


@pytest.fixture(scope="function")
def wait_for_element(driver: webdriver.Remote):
    """
    Helper fixture for explicit waits
    """
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from appium.webdriver.common.appiumby import AppiumBy
    
    def _wait(by: AppiumBy, value: str, timeout: int = AppConfig.EXPLICIT_WAIT):
        return WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
    
    return _wait


@pytest.fixture(scope="function")
def login_screen(driver: webdriver.Remote, fresh_app_state):
    """
    Fixture that returns LoginScreen page object
    """
    from pages.login_screen import LoginScreen
    return LoginScreen(driver)


@pytest.fixture(scope="function")
def enable_network(driver: webdriver.Remote):
    """
    Fixture to enable network (for offline tests)
    """
    def _enable():
        try:
            driver.set_network_connection(6)  # All network connections enabled
            time.sleep(2)
        except Exception as e:
            print(f"Warning: Could not enable network: {e}")
    
    return _enable


@pytest.fixture(scope="function")
def disable_network(driver: webdriver.Remote):
    """
    Fixture to disable network (for offline tests)
    """
    def _disable():
        try:
            driver.set_network_connection(1)  # Airplane mode - no connections
            time.sleep(2)
        except Exception as e:
            print(f"Warning: Could not disable network: {e}")
    
    yield _disable
    
    # Re-enable network after test
    try:
        driver.set_network_connection(6)
        time.sleep(2)
    except Exception as e:
        print(f"Warning: Could not re-enable network: {e}")
