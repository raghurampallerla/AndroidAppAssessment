"""
Test Cases for Navigation
TC-NAV-003: Successful login navigates to target screen
"""
import pytest
import time

from config.app_config import AppConfig
from pages.login_screen import LoginScreen
from pages.success_screen import SuccessScreen


class TestNavigation:
    """Test class for navigation test cases"""
    
    @pytest.mark.smoke
    def test_tc_nav_003_successful_login_navigates_to_target_screen(
        self,
        login_screen: LoginScreen
    ):
        """
        TC-NAV-003: Successful login navigates to target screen
        
        Preconditions: Valid credentials; service returns 200/OK
        Steps: Enter valid inputs → tap Login
        Expected: Navigation occurs to next page
        """
        # Verify we start on login screen
        assert login_screen.is_element_present(LoginScreen.LOGIN_TITLE), \
            "Should start on login screen"
        
        # Enter valid credentials
        login_screen.login(
            AppConfig.VALID_USERNAME,
            AppConfig.VALID_PASSWORD
        )
        
        # Wait for navigation
        time.sleep(3)
        
        # Verify navigation to success screen occurred
        success_screen = SuccessScreen(login_screen.driver)
        
        # Verify success screen elements are present
        assert success_screen.is_success_message_displayed(), \
            "Should navigate to success screen after login"
        
        assert success_screen.is_element_present(SuccessScreen.SUCCESS_ICON), \
            "Success icon should be present on success screen"
        
        assert success_screen.is_element_present(SuccessScreen.USERNAME_CARD), \
            "Username card should be present on success screen"
        
        assert success_screen.is_logout_button_present(), \
            "Logout button should be present on success screen"
        
        # Verify login screen is no longer visible
        assert not login_screen.is_element_present(
            LoginScreen.USERNAME_FIELD, 
            timeout=2
        ), "Login screen should no longer be visible"
        
        # Verify displayed username matches login username
        displayed_username = success_screen.get_displayed_username()
        assert displayed_username is not None, \
            "Username should be displayed on success screen"
        assert displayed_username == AppConfig.VALID_USERNAME, \
            f"Displayed username should match login username. Expected: {AppConfig.VALID_USERNAME}, Got: {displayed_username}"
