"""
Test Cases for Account Lockout
TC-LOCK-004: Lockout triggers on 3rd consecutive failure
"""
import pytest
import time

from config.app_config import AppConfig
from pages.login_screen import LoginScreen


class TestLockout:
    """Test class for lockout test cases"""
    
    @pytest.mark.security
    def test_tc_lock_004_lockout_triggers_on_3rd_consecutive_failure(
        self,
        fresh_app_state,
        login_screen: LoginScreen
    ):
        """
        TC-LOCK-004: Lockout triggers on 3rd consecutive failure
        
        Preconditions: failureCount = 2 (after 2 previous failures)
        Steps: Attempt login with wrong creds again
        Expected: 
        - failureCount becomes 3
        - account/UI locked
        - lockout message shown
        - login action disabled
        """
        # First two failed attempts to reach failureCount = 2
        login_screen.enter_username(AppConfig.INVALID_USERNAME)
        login_screen.enter_password(AppConfig.INVALID_PASSWORD)
        for attempt in range(1, 3):  
            time.sleep(2)  # Wait for error message
            login_screen.click_login_button()
            
            # Verify error message for first 2 attempts
            assert login_screen.is_error_message_present(), \
                f"Error message should appear on attempt {attempt}"
            
            # Check failure count if displayed
            failure_count_text = login_screen.get_failure_count_text()
            if failure_count_text:
                assert str(attempt) in failure_count_text, \
                    f"Failure count should show attempt {attempt}"
        
        
        login_screen.click_login_button()
        time.sleep(3)  # Wait for lockout
        
        # Verify lockout is triggered
        assert login_screen.is_locked_out(), \
            "Account should be locked after 3 failed attempts"
        
        # Verify lockout message is shown
        lockout_message = login_screen.get_lockout_message()
        assert lockout_message is not None, \
            "Lockout message should be displayed"
        assert "locked" in lockout_message.lower(), \
            f"Lockout message should indicate account is locked. Got: {lockout_message}"
        
        # Verify failure count is 3 (if displayed)
        failure_count_text = login_screen.get_failure_count_text()
        if failure_count_text:
            assert "3" in failure_count_text, \
                f"Failure count should show 3. Got: {failure_count_text}"
        
        # Verify login button is disabled
        assert not login_screen.is_login_button_enabled(), \
            "Login button should be disabled when account is locked"
        time.sleep(50)
     
        
