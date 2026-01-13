"""
Success Screen Page Object Model
"""
from appium import webdriver
from typing import Optional
import time

from pages.base_page import BasePage
from appium.webdriver.common.appiumby import AppiumBy


class SuccessScreen(BasePage):
    """Page Object Model for Success Screen (after login)"""
    
    # Test Tags (Resource IDs) - using tuple format for consistency
    SUCCESS_ICON = (AppiumBy.ACCESSIBILITY_ID, "success_icon")
    SUCCESS_MESSAGE = (AppiumBy.ACCESSIBILITY_ID, "success_message")
    USERNAME_CARD = (AppiumBy.ACCESSIBILITY_ID, "username_card")
    WELCOME_TEXT = (AppiumBy.ACCESSIBILITY_ID, "welcome_text")
    USERNAME_DISPLAY = (AppiumBy.ACCESSIBILITY_ID, "username_display")
    LOGOUT_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "logout_button")
    
    def __init__(self, driver: webdriver.Remote):
        super().__init__(driver)
        self._verify_on_success_screen()
    
    def _verify_on_success_screen(self):
        """Verify that we are on the success screen"""
        assert self.is_element_present(self.SUCCESS_MESSAGE), "Not on success screen"
    
    def is_success_message_displayed(self) -> bool:
        """Check if success message is displayed"""
        return self.is_element_present(self.SUCCESS_MESSAGE)
    
    def get_success_message(self) -> Optional[str]:
        """Get success message text"""
        return self.get_element_text(self.SUCCESS_MESSAGE)
    
    def get_displayed_username(self) -> Optional[str]:
        """Get the username displayed on success screen"""
        return self.get_element_text(self.USERNAME_DISPLAY)
    
    def click_logout(self):
        """Click the logout button"""
        self.click_element(self.LOGOUT_BUTTON)
        time.sleep(1)  # Wait for navigation
        return self
    
    def is_logout_button_present(self) -> bool:
        """Check if logout button exists"""
        return self.is_element_present(self.LOGOUT_BUTTON)
    
    def is_logout_button_enabled(self) -> bool:
        """Check if logout button is enabled"""
        return self.is_element_enabled(self.LOGOUT_BUTTON)
