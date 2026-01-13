#!/bin/bash

# Android SDK Setup Script
# This script helps configure ANDROID_HOME and ANDROID_SDK_ROOT

echo "========================================="
echo "Android SDK Setup Helper"
echo "========================================="
echo ""

# Check if already set
if [ -n "$ANDROID_HOME" ] && [ -d "$ANDROID_HOME" ]; then
    echo "✓ ANDROID_HOME is already set: $ANDROID_HOME"
    exit 0
fi

if [ -n "$ANDROID_SDK_ROOT" ] && [ -d "$ANDROID_SDK_ROOT" ]; then
    echo "✓ ANDROID_SDK_ROOT is already set: $ANDROID_SDK_ROOT"
    exit 0
fi

# Try to find Android SDK
echo "Searching for Android SDK..."

# Check common locations
COMMON_PATHS=(
    "$HOME/Android/Sdk"
    "$HOME/Library/Android/sdk"
    "/opt/android-sdk"
    "/usr/local/android-sdk"
)

FOUND_SDK=""

for path in "${COMMON_PATHS[@]}"; do
    if [ -d "$path" ] && [ -d "$path/platform-tools" ]; then
        FOUND_SDK="$path"
        echo "✓ Found Android SDK at: $path"
        break
    fi
done

# Try to find from adb location
if [ -z "$FOUND_SDK" ]; then
    if command -v adb &> /dev/null; then
        ADB_PATH=$(which adb)
        ADB_DIR=$(dirname "$ADB_PATH")
        if [ "$(basename "$ADB_DIR")" == "platform-tools" ]; then
            FOUND_SDK=$(dirname "$ADB_DIR")
            echo "✓ Found Android SDK from adb location: $FOUND_SDK"
        fi
    fi
fi

if [ -n "$FOUND_SDK" ]; then
    echo ""
    echo "Android SDK found at: $FOUND_SDK"
    echo ""
    read -p "Do you want to set ANDROID_HOME and ANDROID_SDK_ROOT to this location? (y/n) " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Detect shell
        SHELL_RC=""
        if [ -n "$ZSH_VERSION" ]; then
            SHELL_RC="$HOME/.zshrc"
        elif [ -n "$BASH_VERSION" ]; then
            SHELL_RC="$HOME/.bashrc"
        fi
        
        if [ -n "$SHELL_RC" ]; then
            # Add to shell rc file
            if ! grep -q "ANDROID_HOME" "$SHELL_RC" 2>/dev/null; then
                echo "" >> "$SHELL_RC"
                echo "# Android SDK" >> "$SHELL_RC"
                echo "export ANDROID_HOME=$FOUND_SDK" >> "$SHELL_RC"
                echo "export ANDROID_SDK_ROOT=$FOUND_SDK" >> "$SHELL_RC"
                echo "export PATH=\$PATH:\$ANDROID_HOME/platform-tools:\$ANDROID_HOME/tools" >> "$SHELL_RC"
                echo "✓ Added to $SHELL_RC"
                echo ""
                echo "Please run: source $SHELL_RC"
                echo "Or restart your terminal."
            else
                echo "⚠ ANDROID_HOME already exists in $SHELL_RC"
                echo "Please manually update it to: $FOUND_SDK"
            fi
        else
            echo "⚠ Could not detect shell. Please manually add to your shell configuration:"
            echo ""
            echo "export ANDROID_HOME=$FOUND_SDK"
            echo "export ANDROID_SDK_ROOT=$FOUND_SDK"
            echo "export PATH=\$PATH:\$ANDROID_HOME/platform-tools:\$ANDROID_HOME/tools"
        fi
        
        # Set for current session
        export ANDROID_HOME="$FOUND_SDK"
        export ANDROID_SDK_ROOT="$FOUND_SDK"
        export PATH="$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/tools"
        echo ""
        echo "✓ Environment variables set for current session"
    fi
else
    echo "✗ Android SDK not found in common locations"
    echo ""
    echo "Please install Android SDK:"
    echo "1. Download Android Studio: https://developer.android.com/studio"
    echo "2. Or install command line tools"
    echo ""
    echo "Then set environment variables manually:"
    echo "export ANDROID_HOME=/path/to/android/sdk"
    echo "export ANDROID_SDK_ROOT=/path/to/android/sdk"
    echo "export PATH=\$PATH:\$ANDROID_HOME/platform-tools:\$ANDROID_HOME/tools"
    echo ""
    read -p "Enter Android SDK path manually (or press Enter to skip): " MANUAL_PATH
    
    if [ -n "$MANUAL_PATH" ] && [ -d "$MANUAL_PATH" ]; then
        export ANDROID_HOME="$MANUAL_PATH"
        export ANDROID_SDK_ROOT="$MANUAL_PATH"
        export PATH="$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/tools"
        echo "✓ Environment variables set for current session"
        echo "Remember to add to your shell configuration file (~/.bashrc or ~/.zshrc)"
    fi
fi

echo ""
echo "========================================="
echo "Verification:"
echo "========================================="
if [ -n "$ANDROID_HOME" ]; then
    echo "ANDROID_HOME: $ANDROID_HOME"
else
    echo "ANDROID_HOME: Not set"
fi

if [ -n "$ANDROID_SDK_ROOT" ]; then
    echo "ANDROID_SDK_ROOT: $ANDROID_SDK_ROOT"
else
    echo "ANDROID_SDK_ROOT: Not set"
fi

if command -v adb &> /dev/null; then
    echo "ADB: $(which adb) ($(adb version | head -n 1))"
else
    echo "ADB: Not found in PATH"
fi

echo "========================================="
