#!/usr/bin/env python3
"""
GitHub Updates Check Task

Checks configured GitHub repositories for new releases and commits.
Generates a daily summary report.

Usage:
    python tasks/github_updates_check.py [--send-email]
    uv run tasks/github_updates_check.py --send-email --to your@email.com
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add lib directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from github_tracker import GitHubTracker


def load_repos_config() -> dict:
    """Load repository configuration from GithubTracker/config.json."""
    config_path = Path(__file__).parent.parent / "config.json"

    if not config_path.exists():
        print(f"ERROR: config.json not found at {config_path}")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_report(tracker: GitHubTracker, repos_config: dict, days: int = 1) -> str:
    """Generate GitHub updates report."""
    print("Checking GitHub repositories for updates...")

    if "repositories" not in repos_config:
        raise ValueError("'repositories' key missing from config.json github_updates_report")

    repositories = repos_config["repositories"]
    if not repositories:
        return "No repositories configured in config.json"

    all_updates = []
    errors = []

    for repo_config in repositories:
        owner = repo_config["owner"]
        repo = repo_config["repo"]
        branch = repo_config.get("branch", "main")
        track_releases = repo_config.get("track_releases", True)
        track_commits = repo_config.get("track_commits", True)

        print(f"  Checking {owner}/{repo}...")

        try:
            update = tracker.check_updates(
                owner=owner,
                repo=repo,
                branch=branch,
                track_releases=track_releases,
                track_commits=track_commits,
            )

            if update.has_updates:
                all_updates.append(update)

        except Exception as e:
            print(f"    ERROR checking {owner}/{repo}: {e}")
            errors.append(f"{owner}/{repo}: {e}")

    if errors and len(errors) == len(repositories):
        raise RuntimeError(f"All {len(errors)} repo checks failed: {'; '.join(errors)}")

    # Build report
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    time_range_str = f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"

    report = f"# GitHub Updates Report\n\n"
    report += f"**Generated:** {timestamp}\n\n"
    report += f"**Time Range:** {time_range_str}\n\n"

    if not all_updates:
        report += "## No New Updates\n\n"
        report += f"All tracked repositories are up to date.\n\n"
        report += f"**Checked period:** {time_range_str}\n\n"
        report += f"**Tracking {len(repositories)} repositories:**\n"
        for repo_config in repositories:
            report += f"- `{repo_config['owner']}/{repo_config['repo']}`\n"
        return report

    # Generate AI-powered summary of big changes
    summary_highlights = []
    for update in all_updates:
        for release in update.new_releases:
            # Check if it's a major/minor version (not just patch)
            if any(keyword in release.tag.lower() for keyword in ['v1.', 'v2.', 'v3.', 'v4.', 'v5.']) or \
               any(keyword in release.body.lower() for keyword in ['breaking', 'major', 'feature', 'new:']):
                summary_highlights.append(f"**{update.owner}/{update.repo}** - New release: {release.tag}")

    report += f"## 📊 Summary\n\n"
    total_releases = sum(len(u.new_releases) for u in all_updates)
    total_commits = sum(len(u.new_commits) for u in all_updates)
    report += f"- **{len(all_updates)}** repositories with updates\n"
    report += f"- **{total_releases}** new release(s)\n"
    report += f"- **{total_commits}** new commit(s)\n\n"

    if summary_highlights:
        report += f"### 🎯 Key Highlights\n\n"
        for highlight in summary_highlights:
            report += f"- {highlight}\n"
        report += "\n"

    report += "---\n\n"

    # Group updates by repository
    for update in all_updates:
        report += f"## {update.owner}/{update.repo}\n\n"

        # New releases
        if update.new_releases:
            report += "### 🎉 New Releases\n\n"
            for release in update.new_releases:
                report += f"#### [{release.tag}]({release.html_url})\n\n"
                if release.name != release.tag:
                    report += f"**{release.name}**\n\n"

                # Parse release date
                try:
                    pub_date = datetime.fromisoformat(release.published_at.replace("Z", "+00:00"))
                    report += f"*Published: {pub_date.strftime('%Y-%m-%d %H:%M UTC')}*\n\n"
                except (ValueError, TypeError) as e:
                    print(f"WARNING: Could not parse release date '{release.published_at}': {e}")
                    report += f"*Published: {release.published_at or 'Unknown'}*\n\n"

                # Include release notes (first 500 chars)
                if release.body:
                    body = release.body.strip()
                    if len(body) > 500:
                        body = body[:500] + "..."
                    report += f"{body}\n\n"
                else:
                    report += "*No release notes provided.*\n\n"

        # New commits
        if update.new_commits:
            report += f"### 📝 Recent Commits\n\n"
            for commit in update.new_commits:
                # Parse commit date
                try:
                    commit_date = datetime.fromisoformat(commit.date.replace("Z", "+00:00"))
                    date_str = commit_date.strftime("%Y-%m-%d %H:%M")
                except (ValueError, TypeError) as e:
                    print(f"WARNING: Could not parse commit date '{commit.date}': {e}")
                    date_str = commit.date or "Unknown"

                report += f"- [`{commit.sha}`]({commit.html_url}) - {commit.message}\n"
                report += f"  *by {commit.author} on {date_str}*\n\n"

        report += "---\n\n"

    return report


def markdown_to_html(markdown_text: str) -> str:
    """Convert simple Markdown to HTML for email."""
    import re

    html = markdown_text

    # Convert headers
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^#### (.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)

    # Convert bold
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)

    # Convert italic
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)

    # Convert inline code
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)

    # Convert links
    html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', html)

    # Convert lists
    html = re.sub(r'^- (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'(<li>.*</li>\n?)+', r'<ul>\g<0></ul>', html, flags=re.DOTALL)

    # Convert horizontal rules
    html = re.sub(r'^---$', r'<hr>', html, flags=re.MULTILINE)

    # Convert paragraphs (double newlines)
    html = re.sub(r'\n\n', '</p><p>', html)
    html = '<p>' + html + '</p>'

    # Clean up empty paragraphs
    html = re.sub(r'<p>\s*</p>', '', html)
    html = re.sub(r'<p>(<h[1-6]>)', r'\1', html)
    html = re.sub(r'(</h[1-6]>)</p>', r'\1', html)
    html = re.sub(r'<p>(<hr>)</p>', r'\1', html)
    html = re.sub(r'<p>(<ul>)', r'\1', html)
    html = re.sub(r'(</ul>)</p>', r'\1', html)

    # Wrap in HTML template with styling
    full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
        }}
        h3 {{
            color: #555;
            margin-top: 20px;
        }}
        h4 {{
            color: #666;
        }}
        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: monospace;
            font-size: 0.9em;
        }}
        ul {{
            padding-left: 20px;
        }}
        li {{
            margin: 5px 0;
        }}
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        hr {{
            border: none;
            border-top: 2px solid #e0e0e0;
            margin: 30px 0;
        }}
        strong {{
            color: #2c3e50;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
            text-align: center;
            color: #999;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        {html}
        <div class="footer">
            <p>Generated by JeremyAgentTasks</p>
        </div>
    </div>
</body>
</html>"""

    return full_html


def send_email_report(report: str, to_email: str, send_mail_script: str):
    """Send report via email using send_mail.py."""
    import subprocess
    import tempfile

    # Convert Markdown to HTML
    html_content = markdown_to_html(report)

    # Write HTML to temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8") as f_html:
        f_html.write(html_content)
        html_file = f_html.name

    # Write plain text fallback
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f_text:
        f_text.write(report)
        text_file = f_text.name

    try:
        # Call send_mail.py with both text and HTML
        cmd = [
            "uv", "run",
            send_mail_script,
            "--to", to_email,
            "--subject", f"📊 GitHub Updates Report - {datetime.now().strftime('%Y-%m-%d')}",
            "--file", text_file,  # Plain text fallback
            "--html-file", html_file,  # HTML version
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            print("Email sent successfully!")
            print(result.stdout)
        else:
            print("ERROR sending email:")
            print(result.stderr)
            sys.exit(1)
    finally:
        # Cleanup temp files
        Path(html_file).unlink(missing_ok=True)
        Path(text_file).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="GitHub Updates Check Task")
    parser.add_argument("--send-email", action="store_true", help="Send report via email")
    parser.add_argument("--to", help="Email recipient")
    parser.add_argument(
        "--send-mail-script",
        default="/Users/wanghsuanchung/Projects/JeremyAgentTasks/tool_scripts/send_mail/send_mail.py",
        help="Path to send_mail.py script",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=1,
        help="Number of days to look back for commits (default: 1)",
    )

    args = parser.parse_args()

    # Load configuration
    repos_config = load_repos_config()

    # Get GitHub token from config or environment
    github_token = repos_config.get("github_token") or os.environ.get("GITHUB_TOKEN")
    if not github_token:
        print("WARNING: No GitHub token found. API rate limit is 60 req/hr.")

    # Initialize tracker with custom time range
    state_file = Path(__file__).parent.parent / "data" / "github_tracking_state.json"
    tracker = GitHubTracker(state_file=state_file, github_token=github_token, days=args.days)

    # Generate report
    report = generate_report(tracker, repos_config, days=args.days)

    # Print to console
    print("\n" + "=" * 80)
    print(report)
    print("=" * 80 + "\n")

    # Send email if requested
    if args.send_email:
        if not args.to:
            print("ERROR: --to email address required when using --send-email")
            sys.exit(1)

        send_email_report(report, args.to, args.send_mail_script)


if __name__ == "__main__":
    main()
