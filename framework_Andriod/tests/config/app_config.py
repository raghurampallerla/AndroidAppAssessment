"""
Appium Configuration for Android App Testing
"""
import os
import subprocess
from typing import Dict, Any, Optional


def find_android_sdk() -> Optional[str]:
    """
    Attempts to find Android SDK location automatically.
    Checks common locations and environment variables.
    """
    # First, check if already set
    android_home = os.getenv("ANDROID_HOME")
    android_sdk_root = os.getenv("ANDROID_SDK_ROOT")
    
    if android_home and os.path.exists(android_home):
        return android_home
    if android_sdk_root and os.path.exists(android_sdk_root):
        return android_sdk_root
    
    # Try to find from adb location
    try:
        adb_path = subprocess.check_output(["which", "adb"], stderr=subprocess.DEVNULL).decode().strip()
        if adb_path:
            # adb is typically in platform-tools, SDK is parent of that
            platform_tools = os.path.dirname(adb_path)
            if os.path.basename(platform_tools) == "platform-tools":
                sdk_path = os.path.dirname(platform_tools)
                if os.path.exists(sdk_path):
                    return sdk_path
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    # Check common installation locations
    common_paths = [
        os.path.expanduser("~/Android/Sdk"),
        os.path.expanduser("~/Library/Android/sdk"),  # macOS
        "/opt/android-sdk",
        "/usr/local/android-sdk",
        "C:\\Users\\{}\\AppData\\Local\\Android\\Sdk".format(os.getenv("USERNAME", "")),  # Windows
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    
    return None


def ensure_android_sdk_configured() -> None:
    """
    Ensures Android SDK is configured. Sets environment variable if found,
    otherwise raises a helpful error message.
    """
    android_sdk = find_android_sdk()
    
    if android_sdk:
        # Set the environment variable for this process
        os.environ["ANDROID_HOME"] = android_sdk
        os.environ["ANDROID_SDK_ROOT"] = android_sdk
        return
    
    # If not found, raise a helpful error
    error_msg = """
    ERROR: Android SDK not found!
    
    Appium requires ANDROID_HOME or ANDROID_SDK_ROOT to be set.
    
    Please do one of the following:
    
    1. Set environment variable (recommended):
       export ANDROID_HOME=/path/to/android/sdk
       export ANDROID_SDK_ROOT=/path/to/android/sdk
       
       Or add to your ~/.bashrc or ~/.zshrc:
       echo 'export ANDROID_HOME=$HOME/Android/Sdk' >> ~/.bashrc
       echo 'export ANDROID_SDK_ROOT=$HOME/Android/Sdk' >> ~/.bashrc
       source ~/.bashrc
    
    2. Install Android SDK if not installed:
       - Download Android Studio: https://developer.android.com/studio
       - Or install via command line tools
       - SDK is typically located at: ~/Android/Sdk
    
    3. Verify installation:
       - Check if adb is in PATH: which adb
       - Check SDK location: echo $ANDROID_HOME
    
    For more information, see:
    https://developer.android.com/studio/command-line/variables
    """
    raise EnvironmentError(error_msg)


class AppConfig:
    """Configuration class for Appium tests"""
    
    # Appium Server Configuration
    APPIUM_SERVER_URL = os.getenv("APPIUM_SERVER_URL", "http://localhost:4723")
    
    # Android App Configuration
    APP_PACKAGE = "com.example.loginapp"
    APP_ACTIVITY = "com.example.loginapp.MainActivity"
    APP_PATH = os.getenv("APP_PATH", "")  # Path to APK file if needed
    
    # Test Credentials
    VALID_USERNAME = "admin"
    VALID_PASSWORD = "password123"
    INVALID_USERNAME = "invalid_user"
    INVALID_PASSWORD = "wrongpass"
    
    # Timeouts (in seconds)
    IMPLICIT_WAIT = 10
    EXPLICIT_WAIT = 20
    
    # Test Data
    LOCKOUT_DURATION_SECONDS = 60  # 1 minute as per app code
    
    @classmethod
    def get_desired_capabilities(cls) -> Dict[str, Any]:
        """Get desired capabilities for Appium session"""
        # Ensure Android SDK is configured before creating capabilities
        ensure_android_sdk_configured()
        
        caps = {
            "platformName": "Android",
            "platformVersion": os.getenv("ANDROID_PLATFORM_VERSION", "12.0"),
            "deviceName": os.getenv("DEVICE_NAME", "Android Emulator"),
            "appPackage": cls.APP_PACKAGE,
            "appActivity": cls.APP_ACTIVITY,
            "automationName": "UiAutomator2",
            "noReset": False,  # Set to True if you want to preserve app state
            "fullReset": False,  # Set to True for clean install
            "newCommandTimeout": 300,
            "autoGrantPermissions": True,
            "uiautomator2ServerLaunchTimeout": 60000,
            "uiautomator2ServerInstallTimeout": 60000,
        }
        
        # Add app path if provided
        if cls.APP_PATH and os.path.exists(cls.APP_PATH):
            caps["app"] = cls.APP_PATH
        
        return caps
