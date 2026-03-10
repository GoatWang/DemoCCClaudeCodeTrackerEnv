#!/usr/bin/env python3
"""
Send emails via Mailgun API.

Usage:
    cd /Users/wanghsuanchung/Projects/JeremyAgentTasks/tool_scripts/send_mail
    uv run send_mail.py --subject "Test" --body "Hello"  # Uses to_emails from config.json
    uv run send_mail.py --subject "Report" --file report.txt
    uv run send_mail.py --to override@example.com --subject "Test" --body "Hello"  # Override recipient
"""

import argparse
import json
import sys
from pathlib import Path

import requests


def load_config() -> dict:
    """Load configuration from config.json."""
    config_path = Path(__file__).parent / "config.json"
    if not config_path.exists():
        print(f"ERROR: config.json not found at {config_path}")
        print("Copy config.json.template to config.json and fill in your credentials.")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def send_email(
    api_key: str,
    domain: str,
    from_email: str,
    to_email: str,
    subject: str,
    body: str,
    html: str = None,
) -> dict:
    """Send an email via Mailgun API."""
    url = f"https://api.mailgun.net/v3/{domain}/messages"

    data = {
        "from": from_email,
        "to": to_email,
        "subject": subject,
        "text": body,
    }

    if html:
        data["html"] = html

    try:
        response = requests.post(
            url,
            auth=("api", api_key),
            data=data,
            timeout=30,
        )
    except requests.RequestException as e:
        return {"success": False, "status_code": None, "error": str(e)}

    if response.status_code == 200:
        try:
            resp_data = response.json()
        except ValueError:
            resp_data = {"raw": response.text}
        return {"success": True, "response": resp_data}
    else:
        return {
            "success": False,
            "status_code": response.status_code,
            "error": response.text,
        }


def main():
    parser = argparse.ArgumentParser(description="Send email via Mailgun API")
    parser.add_argument("--to", required=True, help="Recipient email address")
    parser.add_argument("--subject", required=True, help="Email subject")
    parser.add_argument("--body", help="Email body text")
    parser.add_argument("--file", help="Read email body from file")
    parser.add_argument("--html", help="HTML body (optional)")
    parser.add_argument("--html-file", help="Read HTML body from file")
    parser.add_argument("--from", dest="from_email", help="Override sender email")

    args = parser.parse_args()

    # Load config
    config = load_config()
    for key in ("MAILGUN_API_KEY", "MAILGUN_DOMAIN", "FROM_EMAIL"):
        if key not in config:
            print(f"ERROR: Missing required config key '{key}' in config.json")
            sys.exit(1)

    # Determine recipients
    to_emails = [args.to]

    # Determine email body
    body = ""
    if args.body:
        body = args.body
    elif args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            print(f"ERROR: File not found: {args.file}")
            sys.exit(1)
        with open(file_path, "r", encoding="utf-8") as f:
            body = f.read()
    else:
        print("ERROR: Either --body or --file must be provided")
        sys.exit(1)

    # Determine HTML body (optional)
    html = None
    if args.html:
        html = args.html
    elif args.html_file:
        html_path = Path(args.html_file)
        if html_path.exists():
            with open(html_path, "r", encoding="utf-8") as f:
                html = f.read()
        else:
            print(f"ERROR: HTML file not found: {args.html_file}")
            sys.exit(1)

    # Determine sender
    from_email = args.from_email or config["FROM_EMAIL"]

    # Send email to all recipients
    print(f"Subject: {args.subject}")
    print(f"From: {from_email}")
    print(f"Body length: {len(body)} chars")
    print(f"Recipients: {len(to_emails)}")
    print()

    success_count = 0
    for to_email in to_emails:
        print(f"Sending to: {to_email}...")

        result = send_email(
            api_key=config["MAILGUN_API_KEY"],
            domain=config["MAILGUN_DOMAIN"],
            from_email=from_email,
            to_email=to_email,
            subject=args.subject,
            body=body,
            html=html,
        )

        if result["success"]:
            msg_id = result['response'].get('id')
            if msg_id:
                print(f"  Sent! Message ID: {msg_id}")
            else:
                print("  Sent! WARNING: No message ID in response")
            success_count += 1
        else:
            print(f"  ERROR: {result.get('status_code')} - {result.get('error')}")

    print()
    print(f"Done: {success_count}/{len(to_emails)} emails sent successfully")

    if success_count < len(to_emails):
        sys.exit(1)


if __name__ == "__main__":
    main()
