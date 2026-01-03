#!/usr/bin/env python3
"""
LeetCode Daily Reminder
Fetches the daily problem, logs it to memory, and sends an email notification.
"""

import json
import smtplib
import urllib.request
from datetime import datetime, timezone
from email.mime.text import MIMEText
from pathlib import Path

# Configuration
APP_DIR = Path(__file__).parent
MEMORY_FILE = APP_DIR / "leetcode_memory.jsonl"
ENV_FILE = APP_DIR / ".env"

LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"
GRAPHQL_QUERY = """
query questionOfToday {
    activeDailyCodingChallengeQuestion {
        date
        link
        question {
            questionId
            questionFrontendId
            title
            difficulty
            topicTags {
                name
                slug
            }
        }
    }
}
"""


def load_env():
    """Load environment variables from .env file."""
    if not ENV_FILE.exists():
        raise FileNotFoundError(f".env file not found at {ENV_FILE}")

    env_vars = {}
    with open(ENV_FILE) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip().strip('"').strip("'")
    return env_vars


def fetch_daily_problem():
    """Fetch today's LeetCode daily problem via GraphQL API."""
    data = json.dumps({"query": GRAPHQL_QUERY}).encode("utf-8")
    req = urllib.request.Request(
        LEETCODE_GRAPHQL_URL,
        data=data,
        headers={"Content-Type": "application/json"},
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    daily = result["data"]["activeDailyCodingChallengeQuestion"]
    question = daily["question"]

    return {
        "date": daily["date"],
        "link": daily["link"],
        "leetcode_id": question["questionFrontendId"],
        "title": question["title"],
        "difficulty": question["difficulty"],
        "topics": [tag["name"] for tag in question["topicTags"]],
    }


def is_already_logged(date: str) -> bool:
    """Check if an entry for the given date already exists."""
    if not MEMORY_FILE.exists():
        return False

    with open(MEMORY_FILE) as f:
        for line in f:
            if line.strip():
                entry = json.loads(line)
                if entry.get("date") == date:
                    return True
    return False


def log_to_memory(problem: dict):
    """Append the problem to leetcode_memory.jsonl."""
    entry = {
        "date": problem["date"],
        "leetcode_id": problem["leetcode_id"],
        "title": problem["title"],
        "difficulty": problem["difficulty"],
        "topics": problem["topics"],
        "status": None,
        "time_spent_min": None,
        "confidence_level": None,
        "note": None,
        "skip_reason": None,
    }

    with open(MEMORY_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")

    return entry


def send_email(problem: dict, env: dict):
    """Send email notification via Gmail SMTP."""
    email_from = env.get("LEETCODE_EMAIL_FROM")
    email_to = env.get("LEETCODE_EMAIL_TO")
    app_password = env.get("LEETCODE_EMAIL_APP_PASSWORD")

    if not all([email_from, email_to, app_password]):
        raise ValueError("Missing email configuration in .env file")

    topics_str = ", ".join(problem["topics"]) if problem["topics"] else "None"
    link = f"https://leetcode.com{problem['link']}"

    subject = f"LeetCode Daily: {problem['title']} ({problem['difficulty']})"
    body = f"""Today's LeetCode Daily Challenge:

Problem: {problem['title']}
Difficulty: {problem['difficulty']}
Topics: {topics_str}
Link: {link}

Entry logged to leetcode_memory.jsonl
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = email_from
    msg["To"] = email_to

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(email_from, app_password)
        server.sendmail(email_from, [email_to], msg.as_string())


def main():
    """Main entry point."""
    print(f"[{datetime.now(timezone.utc).isoformat()}] Starting LeetCode daily reminder...")

    # Load environment
    try:
        env = load_env()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return 1

    # Fetch daily problem
    try:
        problem = fetch_daily_problem()
        print(f"Fetched daily problem: {problem['title']} ({problem['difficulty']})")
    except Exception as e:
        print(f"Error fetching daily problem: {e}")
        return 1

    # Check if already logged
    if is_already_logged(problem["date"]):
        print(f"Entry for {problem['date']} already exists. Skipping.")
        return 0

    # Log to memory
    try:
        log_to_memory(problem)
        print(f"Logged entry for {problem['date']} to {MEMORY_FILE}")
    except Exception as e:
        print(f"Error logging to memory: {e}")
        return 1

    # Send email
    try:
        send_email(problem, env)
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error sending email: {e}")
        return 1

    print("Done!")
    return 0


if __name__ == "__main__":
    exit(main())
