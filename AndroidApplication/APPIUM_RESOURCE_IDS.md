# Appium Resource IDs for Android App Automation

This document lists all the resource IDs (test tags) available in the project for Appium automation.

## Note on Jetpack Compose
This app uses Jetpack Compose, which uses `testTag` modifiers instead of traditional Android resource IDs. In Appium, you can access these elements using the `testTag` attribute.

## Login Screen Resource IDs

### UI Elements
- **`login_title`** - The "Login" title text at the top of the screen
- **`username_field`** - Username input field (OutlinedTextField)
- **`password_field`** - Password input field (OutlinedTextField)
- **`remember_me_checkbox`** - Remember me checkbox
- **`remember_me_label`** - "Remember me" text label
- **`login_button`** - Login button

### Status/Message Elements
- **`offline_indicator`** - Card showing "No internet connection" message (visible when offline)
- **`lockout_message`** - Card showing lockout message (visible when account is locked)
- **`error_message`** - Card showing error messages (visible when there's an error)
- **`failure_count`** - Text showing failed login attempts count (e.g., "Failed attempts: 2/3")

## Success Screen Resource IDs

### UI Elements
- **`success_icon`** - The checkmark (✓) icon
- **`success_message`** - "Login successful" text
- **`username_card`** - Card container displaying the username
- **`welcome_text`** - "Welcome," text inside the username card
- **`username_display`** - The actual username text displayed
- **`logout_button`** - Logout button

## Appium Usage Examples

### Finding Elements by Test Tag

#### Java
```java
// Find username field
WebElement usernameField = driver.findElement(By.xpath("//*[@testTag='username_field']"));

// Find password field
WebElement passwordField = driver.findElement(By.xpath("//*[@testTag='password_field']"));

// Find login button
WebElement loginButton = driver.findElement(By.xpath("//*[@testTag='login_button']"));
```

#### Python
```python
# Find username field
username_field = driver.find_element(By.XPATH, "//*[@testTag='username_field']")

# Find password field
password_field = driver.find_element(By.XPATH, "//*[@testTag='password_field']")

# Find login button
login_button = driver.find_element(By.XPATH, "//*[@testTag='login_button']")
```

#### JavaScript/Node.js
```javascript
// Find username field
const usernameField = await driver.$("//*[@testTag='username_field']");

// Find password field
const passwordField = await driver.$("//*[@testTag='password_field']");

// Find login button
const loginButton = await driver.$("//*[@testTag='login_button']");
```

### Complete Login Flow Example (Python)
```python
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy

# Wait for and find elements
username_field = driver.find_element(AppiumBy.XPATH, "//*[@testTag='username_field']")
password_field = driver.find_element(AppiumBy.XPATH, "//*[@testTag='password_field']")
login_button = driver.find_element(AppiumBy.XPATH, "//*[@testTag='login_button']")

# Enter credentials
username_field.send_keys("testuser")
password_field.send_keys("testpassword")

# Click login
login_button.click()

# Wait for success screen
success_message = driver.find_element(AppiumBy.XPATH, "//*[@testTag='success_message']")
assert success_message.is_displayed()
```

## Important Notes

1. **Test Tags vs Resource IDs**: In Jetpack Compose, `testTag` is used instead of `android:id`. Appium can access these via XPath using `@testTag` attribute.

2. **Dynamic Elements**: Some elements like `error_message`, `offline_indicator`, and `lockout_message` are only visible under certain conditions. Make sure to handle their absence in your tests.

3. **Wait Strategies**: Use appropriate wait strategies (explicit waits) to ensure elements are present before interacting with them.

4. **Element State**: Some elements may be disabled (`enabled = false`) under certain conditions:
   - Login button is disabled when loading, locked out, or offline
   - Username and password fields are disabled when loading or locked out

## All Resource IDs Summary

### Login Screen (9 elements)
1. `login_title`
2. `username_field`
3. `password_field`
4. `remember_me_checkbox`
5. `remember_me_label`
6. `login_button`
7. `offline_indicator` (conditional)
8. `lockout_message` (conditional)
9. `error_message` (conditional)
10. `failure_count` (conditional)

### Success Screen (6 elements)
1. `success_icon`
2. `success_message`
3. `username_card`
4. `welcome_text`
5. `username_display`
6. `logout_button`

**Total: 15 resource IDs (test tags)**
