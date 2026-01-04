#!/bin/bash
# Setup script for LeetCode Daily Reminder
# Creates launchd plist with correct paths for current user

set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
PLIST_NAME="com.leetcode.daily-reminder.plist"
PLIST_PATH="$HOME/Library/LaunchAgents/$PLIST_NAME"

echo "Setting up LeetCode Daily Reminder..."
echo "App directory: $APP_DIR"

# Check for .env file
if [ ! -f "$APP_DIR/.env" ]; then
    if [ -f "$APP_DIR/.env.example" ]; then
        echo ""
        echo "No .env file found. Creating from template..."
        cp "$APP_DIR/.env.example" "$APP_DIR/.env"
        echo "Please edit .env with your Gmail credentials:"
        echo "  $APP_DIR/.env"
        echo ""
        echo "Get your Gmail App Password at:"
        echo "  https://myaccount.google.com/apppasswords"
        echo ""
    else
        echo "Error: No .env or .env.example found"
        exit 1
    fi
fi

# Create logs directory
mkdir -p "$APP_DIR/logs"

# Unload existing job if present
if launchctl list | grep -q "com.leetcode.daily-reminder"; then
    echo "Unloading existing launchd job..."
    launchctl unload "$PLIST_PATH" 2>/dev/null || true
fi

# Create plist
echo "Creating launchd plist..."
cat > "$PLIST_PATH" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.leetcode.daily-reminder</string>

    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>$APP_DIR/leetcode_daily_reminder.py</string>
    </array>

    <key>WorkingDirectory</key>
    <string>$APP_DIR</string>

    <!-- Run at 4pm local time (midnight UTC when daily resets) -->
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>16</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>

    <key>StandardOutPath</key>
    <string>$APP_DIR/logs/leetcode-reminder.log</string>

    <key>StandardErrorPath</key>
    <string>$APP_DIR/logs/leetcode-reminder.log</string>

    <!-- Also run at login/wake to catch missed runs -->
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
EOF

# Load the job
echo "Loading launchd job..."
launchctl load "$PLIST_PATH"

echo ""
echo "Setup complete!"
echo ""
echo "Schedule: Daily at 4pm local time + on login/wake (catches missed runs)"
echo "Plist: $PLIST_PATH"
echo ""
echo "Commands:"
echo "  python3 $APP_DIR/leetcode_daily_reminder.py  # Run manually"
echo "  launchctl list | grep leetcode                # Check status"
echo "  launchctl unload \"$PLIST_PATH\"               # Disable"
