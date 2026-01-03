# LeetCode Daily Reminder

Automated daily reminder that fetches the LeetCode daily problem, logs it to a JSONL file, and sends an email notification.

## Setup

1. Run the setup script:

   ```bash
   ./setup.sh
   ```

2. Edit `.env` with your Gmail credentials:

   ```bash
   nano .env
   ```

3. Get your Gmail App Password at <https://myaccount.google.com/apppasswords>

## Usage

**Manual run:**

```bash
python3 leetcode_daily_reminder.py
```

**Check scheduler status:**

```bash
launchctl list | grep leetcode
```

**View logs:**

```bash
cat logs/leetcode-reminder.log
```

**Disable scheduler:**

```bash
launchctl unload ~/Library/LaunchAgents/com.leetcode.daily-reminder.plist
```

## Schedule

Runs daily at 4pm local time (midnight UTC) when LeetCode's daily problem resets.

## Files

- `leetcode_daily_reminder.py` - Main script
- `leetcode_memory.jsonl` - Problem log (brain dump)
- `setup.sh` - Setup script (creates launchd plist)
- `.env` - Email credentials (gitignored)
- `logs/` - Scheduler logs
