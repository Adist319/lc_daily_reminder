#!/bin/bash
# Uninstall script for LeetCode Daily Reminder
# Stops and removes the launchd scheduler

PLIST_NAME="com.leetcode.daily-reminder.plist"
PLIST_PATH="$HOME/Library/LaunchAgents/$PLIST_NAME"

echo "Uninstalling LeetCode Daily Reminder scheduler..."

# Check if job exists
if launchctl list | grep -q "com.leetcode.daily-reminder"; then
    echo "Stopping launchd job..."
    launchctl unload "$PLIST_PATH" 2>/dev/null
    echo "Stopped."
else
    echo "No running job found."
fi

# Remove plist file
if [ -f "$PLIST_PATH" ]; then
    echo "Removing plist file..."
    rm "$PLIST_PATH"
    echo "Removed: $PLIST_PATH"
else
    echo "No plist file found."
fi

echo ""
echo "Uninstall complete!"
echo ""
echo "Note: Your data files are preserved:"
echo "  - leetcode_memory.jsonl"
echo "  - .env"
echo "  - logs/"
echo ""
echo "To reinstall, run: ./setup.sh"
