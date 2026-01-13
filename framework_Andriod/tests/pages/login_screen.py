"""
Login Screen Page Object Model
"""
from appium import webdriver
from typing import Optional
import time

from pages.base_page import BasePage
from config.app_config import AppConfig
from selenium.webdriver.common.by import By
from appium.webdriver.common.appiumby import AppiumBy



class LoginScreen(BasePage):
    """Page Object Model for Login Screen"""
    
    # Test Tags (Resource IDs)
    LOGIN_TITLE = (AppiumBy.ACCESSIBILITY_ID, "login_title")
    USERNAME_FIELD = (AppiumBy.ACCESSIBILITY_ID, "username_field")
    PASSWORD_FIELD = (AppiumBy.ACCESSIBILITY_ID, "password_field")

    REMEMBER_ME_CHECKBOX = (AppiumBy.ACCESSIBILITY_ID, "remember_me_checkbox")
    REMEMBER_ME_LABEL = (AppiumBy.ACCESSIBILITY_ID, "remember_me_label")

    LOGIN_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "login_button")

    OFFLINE_INDICATOR = (AppiumBy.ACCESSIBILITY_ID, "offline_indicator")
    LOCKOUT_MESSAGE = (AppiumBy.ACCESSIBILITY_ID, "lockout_message")
    ERROR_MESSAGE = (AppiumBy.ACCESSIBILITY_ID, "error_message")
    FAILURE_COUNT = (AppiumBy.ACCESSIBILITY_ID, "failure_count")
    
    def __init__(self, driver: webdriver.Remote):
        super().__init__(driver)
        self._navigate_to_login_screen()
        self._verify_on_login_screen()
    
    def _navigate_to_login_screen(self):
        """Navigate to login screen if not already there"""
        from appium.webdriver.common.appiumby import AppiumBy
        
        # Wait a bit for app to load
        time.sleep(2)
        
        # First, check if we're already on login screen (with longer timeout for initial load)
        if self.is_element_present(self.LOGIN_TITLE, timeout=5):
            return  # Already on login screen
        
        # Check if we're on success screen (user might be logged in with remember me)
        success_message_locator = (AppiumBy.ACCESSIBILITY_ID, "success_message")
        logout_button_locator = (AppiumBy.ACCESSIBILITY_ID, "logout_button")
        
        if self.is_element_present(success_message_locator, timeout=3):
            # We're on success screen, need to logout to get to login screen
            try:
                if self.is_element_present(logout_button_locator, timeout=2):
                    self.click_element(logout_button_locator)
                    time.sleep(2)  # Wait for navigation back to login
            except Exception as e:
                print(f"Warning: Could not logout from success screen: {e}")
        
        # Wait for login screen to appear (with retries)
        max_attempts = 1
        for attempt in range(max_attempts):
            if self.is_element_present(self.LOGIN_TITLE, timeout=2):
                return
            time.sleep(0.5)
        
        # If still not found, try checking for login button as alternative
        if self.is_element_present(self.LOGIN_BUTTON, timeout=3):
            return  # Login button present, likely on login screen
    
    def _verify_on_login_screen(self):
        """Verify that we are on the login screen"""
        # Use longer timeout for verification
        assert self.is_element_present(self.LOGIN_TITLE, timeout=10), \
            "Not on login screen - login_title element not found"
    
    def enter_username(self, username: str):
        """Enter username in the username field"""
        import time
        from appium.webdriver.common.appiumby import AppiumBy
        
        # Dismiss keyboard first to start fresh
        try:
            self.driver.hide_keyboard()
            time.sleep(0.3)
        except:
            pass
        
        # Find and click username field
        username_element = self.find(self.USERNAME_FIELD)
        username_element.click()
        time.sleep(1.2)  # Wait for field to focus
        
        # Find the FOCUSED EditText (should be username field's input)
        input_field = None
        try:
            all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            for et in all_edit_texts:
                if et.get_attribute("focused") == "true":
                    input_field = et
                    break
        except:
            pass
        
        # Use focused EditText or fallback to element
        target = input_field if input_field else username_element
        
        # Clear and enter text - with retry logic
        try:
            target.clear()
            time.sleep(0.2)
        except:
            # Alternative clear - select all and delete
            try:
                target.click()
                time.sleep(0.3)
                self.driver.press_keycode(113)  # Ctrl+A
                time.sleep(0.2)
                self.driver.press_keycode(67)   # Delete
            except:
                pass
        
        # Send keys with retry
        try:
            target.send_keys(username)
            time.sleep(0.5)
        except Exception as e:
            # If send_keys fails, try again
            try:
                username_element.click()
                time.sleep(0.5)
                # Find focused EditText again
                all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                for et in all_edit_texts:
                    if et.get_attribute("focused") == "true":
                        et.clear()
                        et.send_keys(username)
                        break
            except Exception as e2:
                print(f"Warning: Could not enter username: {e}, {e2}")
        
        # Press Enter/Next to move focus (this may not dismiss keyboard yet)
        try:
            self.driver.press_keycode(66)  # Enter key (also works as "Next" for form fields)
            time.sleep(0.3)
        except:
            pass
        
        return self
    
    def enter_password(self, password: str):
        """Enter password in the password field - CRITICAL: ensure focus is on password field, not username"""
        import time
        from appium.webdriver.common.appiumby import AppiumBy
        
        # CRITICAL: Dismiss keyboard and wait to ensure username field loses focus
        try:
            self.driver.hide_keyboard()
            time.sleep(0.5)  # Important: wait for focus to be released
        except:
            pass
        
        # Find password field
        password_element = self.find(self.PASSWORD_FIELD)
        
        # Scroll password field into view
        try:
            password_element.location_once_scrolled_into_view
            time.sleep(0.3)
        except:
            pass
        
        # Click password field to focus it
        password_element.click()
        time.sleep(1.5)  # IMPORTANT: Wait longer for focus to switch from username to password
        
        # CRITICAL: Find the EditText that is NOW FOCUSED (should be password field)
        input_field = None
        try:
            all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            focused_count = 0
            for et in all_edit_texts:
                try:
                    if et.get_attribute("focused") == "true":
                        focused_count += 1
                        input_field = et
                        # Verify this is the password field by checking parent
                        try:
                            parent = et.find_element(AppiumBy.XPATH, "./..")
                            parent_desc = parent.get_attribute("content-desc")
                            if parent_desc and "password" in parent_desc.lower():
                                break  # Found the correct password field
                        except:
                            pass
                except:
                    continue
            
            # If multiple or no focused fields, we need to be more specific
            if focused_count != 1:
                # Try to match by content description hierarchy
                password_desc = password_element.get_attribute("content-desc")
                if password_desc:
                    for et in all_edit_texts:
                        try:
                            parent = et.find_element(AppiumBy.XPATH, "./..")
                            if parent.get_attribute("content-desc") == password_desc:
                                input_field = et
                                break
                        except:
                            continue
        except:
            pass
        
        # Use the found input field or fallback to password element
        target = input_field if input_field else password_element
        
        # Clear any existing text
        try:
            target.clear()
            time.sleep(0.3)
        except:
            pass
        
        # Send keys to password field - with retry logic
        try:
            target.send_keys(password)
            time.sleep(0.5)
        except Exception as e:
            # If send_keys fails, retry
            try:
                password_element.click()
                time.sleep(1.0)
                all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                for et in all_edit_texts:
                    if et.get_attribute("focused") == "true":
                        et.clear()
                        et.send_keys(password)
                        break
            except Exception as e2:
                print(f"Warning: Could not enter password: {e}, {e2}")
        
        # CRITICAL: Press Enter to dismiss keyboard after password field is filled
        try:
            self.driver.press_keycode(66)  # Enter key - dismisses keyboard on password field
            time.sleep(0.5)  # Wait for keyboard to dismiss
        except:
            pass
        
        # Also try hiding keyboard explicitly as fallback
        try:
            self.driver.hide_keyboard()
            time.sleep(0.3)
        except:
            pass
        
        # VERIFICATION: Check that password didn't go into username field
        username_text = self.get_username_text()
        if username_text and password in username_text:
            # ERROR: Password was entered in username field!
            # This shouldn't happen, but if it does, clear username and retry
            print(f"WARNING: Password was entered in username field! Username contains: {username_text}")
            # Clear username field
            username_element = self.find(self.USERNAME_FIELD)
            username_element.click()
            time.sleep(0.5)
            try:
                all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                for et in all_edit_texts:
                    if et.get_attribute("focused") == "true":
                        et.clear()
                        break
            except:
                pass
            time.sleep(0.5)
            
            # Retry password entry with extra care
            password_element.click()
            time.sleep(2.0)  # Wait even longer
            all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            for et in all_edit_texts:
                if et.get_attribute("focused") == "true":
                    et.clear()
                    et.send_keys(password)
                    break
        
        return self
    
    def click_login_button(self):
        """Click the login button"""
        self.click_element(self.LOGIN_BUTTON)
        time.sleep(1)  # Wait for action to process
        return self
    
    def login(self, username: str, password: str):
        """Complete login flow"""
        import time
        self.enter_username(username)
        self.enter_password(password)
        
        # Ensure keyboard is dismissed before clicking login button
        try:
            self.driver.hide_keyboard()
            time.sleep(0.5)
        except:
            pass
        
        # Wait a moment to ensure UI is ready
        time.sleep(0.5)
        
        self.click_login_button()
        return self

    def is_login_button_enabled(self) -> bool:
        """Check if login button is enabled (Compose-safe)"""
        try:
            button = self.find(self.LOGIN_BUTTON, timeout=5)
            # Accessibility attribute reflects enabled state in Compose
            enabled_attr = button.get_attribute("enabled")
            # Some buttons may also expose clickable
            clickable_attr = button.get_attribute("clickable")
            return (enabled_attr == "true") and (clickable_attr == "true")
        except Exception as e:
            print(f"Warning: Could not determine login button state: {e}")
            return False

    def is_login_button_present(self) -> bool:
        """Check if login button exists"""
        return self.is_element_present(self.LOGIN_BUTTON)
    
    def get_error_message(self) -> Optional[str]:
        """Get error message text if present"""
        if self.is_element_present(self.ERROR_MESSAGE):
            try:
                from appium.webdriver.common.appiumby import AppiumBy
                element = self.find(self.ERROR_MESSAGE)
                # Try to get text from Text child elements (Compose Card contains Text)
                text_elements = element.find_elements(AppiumBy.XPATH, ".//*[@class='android.widget.TextView']")
                if text_elements:
                    for text_elem in text_elements:
                        text = text_elem.text or text_elem.get_attribute("text")
                        if text and text.strip() and text != "error_message":  # Avoid content-desc
                            return text
                # Fallback to get_element_text
                text = self.get_element_text(self.ERROR_MESSAGE)
                if text and text != "error_message":  # Ensure it's not the content-desc
                    return text
                return None
            except:
                return self.get_element_text(self.ERROR_MESSAGE)
        return None
    
    def is_error_message_present(self) -> bool:
        """Check if error message is displayed"""
        return self.is_element_present(self.ERROR_MESSAGE)
    
    def get_lockout_message(self) -> Optional[str]:
        """Get lockout message text if present"""
        if self.is_element_present(self.LOCKOUT_MESSAGE):
            try:
                from appium.webdriver.common.appiumby import AppiumBy
                element = self.find(self.LOCKOUT_MESSAGE)
                # Try to get text from Text child elements (Compose Card contains Text)
                text_elements = element.find_elements(AppiumBy.XPATH, ".//*[@class='android.widget.TextView']")
                if text_elements:
                    for text_elem in text_elements:
                        text = text_elem.text or text_elem.get_attribute("text")
                        if text and text.strip() and text != "lockout_message":  # Avoid content-desc
                            return text
                # Fallback to get_element_text
                text = self.get_element_text(self.LOCKOUT_MESSAGE)
                if text and text != "lockout_message":  # Ensure it's not the content-desc
                    return text
                return None
            except:
                return self.get_element_text(self.LOCKOUT_MESSAGE)
        return None
    
    def is_locked_out(self) -> bool:
        """Check if account is locked out"""
        return self.is_element_present(self.LOCKOUT_MESSAGE)
    
    def is_offline_indicator_present(self) -> bool:
        """Check if offline indicator is displayed"""
        return self.is_element_present(self.OFFLINE_INDICATOR)
    
    def get_offline_message(self) -> Optional[str]:
        """Get offline message text"""
        if self.is_offline_indicator_present():
            try:
                from appium.webdriver.common.appiumby import AppiumBy
                element = self.find(self.OFFLINE_INDICATOR)
                # Try to get text from Text child elements (Compose Card contains Text)
                text_elements = element.find_elements(AppiumBy.XPATH, ".//*[@class='android.widget.TextView']")
                if text_elements:
                    for text_elem in text_elements:
                        text = text_elem.text or text_elem.get_attribute("text")
                        if text and text.strip() and text != "offline_indicator":  # Avoid content-desc
                            return text
                # Fallback
                text = self.get_element_text(self.OFFLINE_INDICATOR)
                if text and text != "offline_indicator":
                    return text
                return None
            except:
                return self.get_element_text(self.OFFLINE_INDICATOR)
        return None
    
    def check_remember_me(self):
        """Check the remember me checkbox"""
        import time
        try:
            checkbox = self.find(self.REMEMBER_ME_CHECKBOX, timeout=10)
            
            # Check current state
            current_checked = self.is_remember_me_checked()
            
            # If already checked, return early
            if current_checked:
                return self
            
            # Click the checkbox to toggle it
            checkbox.click()
            time.sleep(0.8)  # Wait for state to update
            
            # Verify it's now checked
            if not self.is_remember_me_checked():
                # If still not checked, try clicking again
                checkbox.click()
                time.sleep(0.8)
                
                # If still not checked, try alternative method
                if not self.is_remember_me_checked():
                    # Try clicking on the label text as fallback
                    try:
                        label = self.find(self.REMEMBER_ME_LABEL, timeout=5)
                        label.click()
                        time.sleep(0.8)
                    except:
                        pass
            
            # Final verification
            if not self.is_remember_me_checked():
                print(f"Warning: Remember me checkbox may not have been checked. State: {checkbox.get_attribute('checked')}")
        except Exception as e:
            print(f"Warning: Could not check remember me checkbox: {e}")
            # Fallback: try clicking by text "Remember me"
            try:
                remember_me_text = self.find_by_text("Remember me")
                if remember_me_text:
                    remember_me_text.click()
                    time.sleep(0.8)
            except:
                pass
        return self
    
    def uncheck_remember_me(self):
        """Uncheck the remember me checkbox"""
        try:
            checkbox = self.find(self.REMEMBER_ME_CHECKBOX)
            if checkbox.is_selected():
                self.click_element(self.REMEMBER_ME_CHECKBOX)
        except:
            pass
        return self
    
    def is_remember_me_checked(self, timeout: int = 10) -> bool:
        """Check if the 'Remember Me' checkbox is checked"""
        try:
            checkbox = self.find(self.REMEMBER_ME_CHECKBOX, timeout=10)
            
            # Try multiple ways to check state (Compose may expose it differently)
            # Method 1: Check the checked attribute
            checked_attr = checkbox.get_attribute("checked")
            if checked_attr == "true" or checked_attr == True:
                return True
            
            # Method 2: Use is_selected() method
            try:
                if checkbox.is_selected():
                    return True
            except:
                pass
            
            # Method 3: Check if content-desc indicates checked state
            try:
                desc = checkbox.get_attribute("content-desc")
                if desc and ("checked" in desc.lower() or "selected" in desc.lower()):
                    return True
            except:
                pass
            
            # Method 4: Check parent or related elements
            try:
                from appium.webdriver.common.appiumby import AppiumBy
                # Sometimes the state is on a parent container
                parent = checkbox.find_element(AppiumBy.XPATH, "./..")
                parent_checked = parent.get_attribute("checked")
                if parent_checked == "true":
                    return True
            except:
                pass
            
            return False
        except Exception as e:
            print(f"Warning: Could not determine 'Remember Me' state: {e}")
            return False

    
    def get_failure_count_text(self) -> Optional[str]:
        """Get failure count text if present"""
        if self.is_element_present(self.FAILURE_COUNT):
            return self.get_element_text(self.FAILURE_COUNT)
        return None
    
    def wait_for_lockout_timer(self, timeout: int = 65):
        """Wait for lockout timer to expire"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            if not self.is_locked_out():
                return True
            time.sleep(1)
        return False
    
    def get_username_text(self) -> Optional[str]:
        """Get current username field value"""
        try:
            element = self.find(self.USERNAME_FIELD)
            # Compose fields often expose `text` attribute
            text = element.get_attribute("text") or element.get_attribute("value")
            if text is not None:
                return text
            # fallback
            return element.text
        except Exception as e:
            print(f"Warning: Could not get username: {e}")
            return None

    def get_password_text(self) -> Optional[str]:
        """Get current password field value (may be masked)"""
        try:
            element = self.find(self.PASSWORD_FIELD)
            text = element.get_attribute("text") or element.get_attribute("value")
            if text is not None:
                return text
            return element.text
        except Exception as e:
            print(f"Warning: Could not get password: {e}")
            return None

    
    def wait_for_username_to_be_filled(self, timeout: int = 10) -> Optional[str]:
        """Wait until the username field is non-empty and return its value"""
        from selenium.webdriver.support.ui import WebDriverWait
        from appium.webdriver.common.appiumby import AppiumBy

        try:
            wait = WebDriverWait(self.driver, timeout)
            element = self.find(self.USERNAME_FIELD)

            input_field = element.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")

            def text_is_non_empty(driver):
                text = input_field.get_attribute("text") or input_field.text
                return text if text and text.strip() != "" else False

            return wait.until(text_is_non_empty)
        except:
            return None

