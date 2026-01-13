import pytest
import time
from config.app_config import AppConfig
from pages.login_screen import LoginScreen
from pages.success_screen import SuccessScreen

@pytest.mark.smoke
def test_tc_rm_006_remember_me_persists_credentials_across_app_restart(driver):
    """
    Test that 'Remember Me' persists credentials across app restart
    """
    login_screen = LoginScreen(driver)

    # Fill in username and password
    login_screen.send_keys_to_element(login_screen.USERNAME_FIELD, AppConfig.VALID_USERNAME)
    login_screen.send_keys_to_element(login_screen.PASSWORD_FIELD, AppConfig.VALID_PASSWORD)

    # Hide keyboard if visible
    try:
        driver.hide_keyboard()
    except:
        pass

    # Click "Remember Me"
    if not login_screen.is_remember_me_checked():
        login_screen.click_element(login_screen.REMEMBER_ME_CHECKBOX)

    # Login
    login_screen.click_element(login_screen.LOGIN_BUTTON)

    # Restart the app
    driver.terminate_app(AppConfig.APP_PACKAGE)
    driver.activate_app(AppConfig.APP_PACKAGE)
    time.sleep(4)
    # Login
    login_screen.click_element(login_screen.LOGIN_BUTTON)
    time.sleep(5)
    success_screen = SuccessScreen(login_screen.driver)
    assert success_screen.is_success_message_displayed(), \
            "Should navigate to success screen after successful login"
    


@pytest.mark.smoke
def test_tc_rm_006_remember_me_persists_after_logout(driver):
    """
    Test that 'Remember Me' persists credentials after logout
    """
    login_screen = LoginScreen(driver)
    # Restart the app
    driver.terminate_app(AppConfig.APP_PACKAGE)
    driver.activate_app(AppConfig.APP_PACKAGE)
    time.sleep(3)
    # Fill in username and password
    login_screen.send_keys_to_element(login_screen.USERNAME_FIELD, AppConfig.VALID_USERNAME)
    login_screen.send_keys_to_element(login_screen.PASSWORD_FIELD, AppConfig.VALID_PASSWORD)

    # Hide keyboard if visible
    try:
        driver.hide_keyboard()
    except:
        pass

    # Click "Remember Me" if not already checked
    if not login_screen.is_remember_me_checked():
        login_screen.click_element(login_screen.REMEMBER_ME_CHECKBOX)

    # Login
    login_screen.click_element(login_screen.LOGIN_BUTTON)

    # Wait for success screen
    success_screen = SuccessScreen(login_screen.driver)
    time.sleep(2)

    # Perform logout
    success_screen.click_logout()
    
    # Login
    login_screen.click_element(login_screen.LOGIN_BUTTON)

    assert success_screen.is_success_message_displayed(), \
            "Should navigate to success screen after successful login"

