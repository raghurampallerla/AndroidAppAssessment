"""
Test Cases for Login Validation
TC-VAL-001: Check Button exists, Enabled and successful logged in
TC-VAL-002: Wrong credentials provided, then throw an error
"""
import pytest
import time

from config.app_config import AppConfig
from pages.login_screen import LoginScreen
from pages.success_screen import SuccessScreen


class TestLoginValidation:
    """Test class for login validation test cases"""
    
    @pytest.mark.smoke
    def test_tc_val_001_login_button_exists_enabled_successful_login(
        self, 
        login_screen: LoginScreen
    ):
        """
        TC-VAL-001: Check Button exists, Enabled and successful logged in
        
        Steps: Enter valid username + valid password
        Expected: 
        - login Button exists
        - Check its Enabled
        - successfully logged in
        """
        # Verify login button exists
        assert login_screen.is_login_button_present(), \
            "Login button should exist on the screen"

        
        # Enter valid credentials
        login_screen.enter_username(AppConfig.VALID_USERNAME)
        login_screen.enter_password(AppConfig.VALID_PASSWORD)
        time.sleep(2)
        
        # Click login button
        login_screen.click_login_button()
        
        # Wait for navigation to success screen
        time.sleep(3)
        
        # Verify successful login - check if we're on success screen
        success_screen = SuccessScreen(login_screen.driver)
        assert success_screen.is_success_message_displayed(), \
            "Should navigate to success screen after successful login"
        
        # Verify success message
        success_message = success_screen.get_success_message()
        assert success_message is not None, \
            "Success message should be displayed"
        assert "successful" in success_message.lower(), \
            f"Success message should indicate success. Got: {success_message}"
    
    @pytest.mark.smoke
    def test_tc_val_002_wrong_credentials_shows_error_message(
        self,
        login_screen: LoginScreen
    ):
        """
        TC-VAL-002: Wrong credentials provided, then throw an error
        
        Steps: Enter Invalid username + Invalid password
        Expected: Verify the error message is shown and present 
                  (means it should not go away) on the screen
        """
        # Enter invalid credentials
        login_screen.enter_username(AppConfig.INVALID_USERNAME)
        login_screen.enter_password(AppConfig.INVALID_PASSWORD)
        
        # Click login button
        login_screen.click_login_button()
        
        # Wait for error message to appear
        time.sleep(3)
        
        # Verify error message is shown
        assert login_screen.is_error_message_present(), \
            "Error message should be displayed for invalid credentials"
        
        # Get error message text
        error_message = login_screen.get_error_message()
        assert error_message is not None, \
            "Error message should have text content"
        assert len(error_message) > 0, \
            "Error message should not be empty"
        
        # Verify error message persists (doesn't go away)
        time.sleep(5)  # Wait 5 seconds
        assert login_screen.is_error_message_present(), \
            "Error message should persist on the screen and not disappear"
        
        # Verify error message text hasn't changed
        error_message_after_wait = login_screen.get_error_message()
        assert error_message_after_wait == error_message, \
            "Error message should remain the same and not change"
        
        # Verify we're still on login screen (not navigated away)
        assert login_screen.is_element_present(LoginScreen.LOGIN_TITLE), \
            "Should remain on login screen after failed login"
