from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class BasePage:
    def __init__(self, driver, timeout: int = 10):
        self.driver = driver
        self.timeout = timeout

    # ---------- Core find methods ----------

    def find(self, locator, timeout=None):
        wait_time = timeout or self.timeout
        return WebDriverWait(self.driver, wait_time).until(
            EC.presence_of_element_located(locator)
        )

    def finds(self, locator, timeout=None):
        wait_time = timeout or self.timeout
        return WebDriverWait(self.driver, wait_time).until(
            EC.presence_of_all_elements_located(locator)
        )

    # ---------- Actions ----------

    def click_element(self, locator):
        self.find(locator).click()

    def send_keys_to_element(self, locator, text, clear_first=True):
        """Send keys to an element, with special handling for Compose text fields"""
        from appium.webdriver.common.appiumby import AppiumBy
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        import time
        
        # Find the element by its locator (ensures we get the correct element)
        el = self.find(locator)
        
        # Get the content description to identify this field
        el_content_desc = el.get_attribute("content-desc")
        
        # Dismiss keyboard if it's open (to avoid focus issues)
        try:
            self.driver.hide_keyboard()
            time.sleep(0.4)
        except:
            pass
        
        # Scroll to element if needed
        try:
            el.location_once_scrolled_into_view
            time.sleep(0.2)
        except:
            pass
        
        # Click to focus the SPECIFIC field (very important!)
        el.click()
        time.sleep(1.2)  # Wait for field to receive focus and keyboard to appear
        
        # CRITICAL: Find the EditText that is currently FOCUSED (not just any EditText)
        input_field = None
        
        # Strategy 1: Find EditText that is currently focused
        try:
            all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
            for et in all_edit_texts:
                try:
                    # Check if this EditText is focused
                    focused = et.get_attribute("focused")
                    if focused == "true":
                        input_field = et
                        break
                except:
                    continue
        except:
            pass
        
        # Strategy 2: If no focused EditText found, try finding within clicked element
        if not input_field:
            try:
                # Try to find EditText as a child/descendant of the clicked element
                input_field = el.find_element(AppiumBy.XPATH, ".//*[@class='android.widget.EditText']")
            except:
                pass
        
        # Strategy 3: Match EditText by content description in parent hierarchy
        if not input_field and el_content_desc:
            try:
                all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                for et in all_edit_texts:
                    try:
                        # Walk up the parent chain to find matching content-desc
                        parent = et.find_element(AppiumBy.XPATH, "./..")
                        parent_desc = parent.get_attribute("content-desc")
                        if parent_desc == el_content_desc:
                            input_field = et
                            break
                    except:
                        continue
            except:
                pass
        
        # Use the found input field, or fall back to the original element
        target = input_field if input_field else el
        
        # Clear if needed
        if clear_first:
            try:
                target.clear()
                time.sleep(0.3)
            except:
                # Alternative clear method
                try:
                    target.click()
                    time.sleep(0.4)
                    # Select all text and delete
                    self.driver.press_keycode(113)  # Ctrl+A (select all)
                    time.sleep(0.3)
                    self.driver.press_keycode(67)   # Delete
                    time.sleep(0.3)
                except:
                    pass
        
        # Send keys to the specific target
        try:
            target.send_keys(text)
            time.sleep(0.5)  # Wait for text to be entered
            
            # If this is a password field, pressing Enter will dismiss keyboard
            # For other fields, Enter moves to next field
            # We'll handle keyboard dismissal at the page level for password fields
        except Exception as e:
            # If send_keys fails, try clicking the element again and retry
            try:
                el.click()
                time.sleep(1.0)
                # Find focused EditText again
                all_edit_texts = self.driver.find_elements(AppiumBy.CLASS_NAME, "android.widget.EditText")
                for et in all_edit_texts:
                    if et.get_attribute("focused") == "true":
                        et.clear()
                        et.send_keys(text)
                        break
            except Exception as e2:
                raise Exception(f"Could not send keys to element. Original error: {e}, Retry error: {e2}")

    def get_element_text(self, locator):
        """Get text from element, with special handling for nested text fields and Card elements"""
        from appium.webdriver.common.appiumby import AppiumBy
        
        el = self.find(locator)
        text = el.text
        
        # If no text found, try to get it from nested Text elements (common in Compose Cards)
        if not text or text.strip() == "":
            try:
                # Try to find Text elements within (for Card/Container elements)
                text_elements = el.find_elements(AppiumBy.XPATH, ".//*[@class='android.widget.TextView' or contains(@class, 'Text')]")
                if text_elements:
                    # Get text from the first Text element found
                    for text_elem in text_elements:
                        elem_text = text_elem.text or text_elem.get_attribute("text")
                        if elem_text and elem_text.strip():
                            text = elem_text
                            break
            except:
                pass
        
        # If still no text, try nested input field
        if not text or text.strip() == "":
            try:
                input_field = el.find_element(AppiumBy.CLASS_NAME, "android.widget.EditText")
                text = input_field.text or input_field.get_attribute("text")
            except:
                pass
        
        # Try get_attribute as fallback (but avoid content-desc for text content)
        if not text or text.strip() == "":
            text = el.get_attribute("text")
            # Don't use content-desc as it's just an identifier, not the actual text
        
        # If we still have no text, try getting all text from descendants
        if not text or text.strip() == "":
            try:
                # Get all text from all child elements
                all_texts = el.find_elements(AppiumBy.XPATH, ".//*[@text]")
                text_parts = []
                for t in all_texts:
                    t_text = t.get_attribute("text")
                    if t_text and t_text.strip():
                        text_parts.append(t_text.strip())
                if text_parts:
                    text = " ".join(text_parts)
            except:
                pass
        
        return text if text else None

    # ---------- State checks ----------

    def is_element_present(self, locator, timeout=5) -> bool:
        try:
            self.find(locator, timeout)
            return True
        except TimeoutException:
            return False

    def is_element_enabled(self, locator) -> bool:
        try:
            return self.find(locator).is_enabled()
        except TimeoutException:
            return False

    def is_element_visible(self, locator, timeout=5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def wait_for_element_to_disappear(self, locator, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            EC.invisibility_of_element_located(locator)
        )

    def find_element_by_test_tag(self, locator, timeout=None):
        """
        Find element by locator (for compatibility with existing code).
        Locator should be a tuple like (AppiumBy.ACCESSIBILITY_ID, "element_id")
        """
        return self.find(locator, timeout)
    
    def find_by_text(self, text: str, partial: bool = True):
        """Find element by text content"""
        from appium.webdriver.common.appiumby import AppiumBy
        try:
            if partial:
                xpath = f"//*[contains(@text, '{text}')]"
            else:
                xpath = f"//*[@text='{text}']"
            return self.driver.find_element(AppiumBy.XPATH, xpath)
        except:
            return None
    
    def hide_keyboard(self):
        """Hide the Android soft keyboard if it is open"""
        try:
            self.driver.hide_keyboard()
        except Exception as e:
            # Keyboard might already be hidden; ignore errors
            print(f"Keyboard not visible or could not hide: {e}")
        


















