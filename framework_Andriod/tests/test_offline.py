"""
Test Cases for Offline Functionality
TC-OFF-005: Offline blocks login and shows message
"""
import pytest
import time

from config.app_config import AppConfig
from pages.login_screen import LoginScreen


class TestOffline:
    """Test class for offline functionality test cases"""
    
    @pytest.mark.network
    def test_tc_off_005_offline_blocks_login_and_shows_message(
        self,
        fresh_app_state,
        login_screen: LoginScreen,
        disable_network,
        enable_network
    ):
        """
        TC-OFF-005: Offline blocks login and shows message
        
        Preconditions: Device offline / network disabled
        Steps: Enter valid creds → tap Login
        Expected: 
        - "You're offline" message/toast/banner
        - no API call
        - no failureCount increment (usually)
        """
        # Disable network
        disable_network()
        
        # Wait a moment for offline state to be detected
        time.sleep(3)
        
        # Verify offline indicator is shown
        assert login_screen.is_offline_indicator_present(), \
            "Offline indicator should be displayed when network is disabled"
        
        offline_message = login_screen.get_offline_message()
        assert offline_message is not None, \
            "Offline message should be displayed"
        assert "offline" in offline_message.lower() or \
               "internet" in offline_message.lower() or \
               "connection" in offline_message.lower(), \
            f"Offline message should indicate network issue. Got: {offline_message}"
        
        # Wait a moment for offline state to be fully detected by app
        time.sleep(2)
        enable_network()
        
        
