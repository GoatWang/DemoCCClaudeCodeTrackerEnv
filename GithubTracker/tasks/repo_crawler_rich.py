#!/usr/bin/env python3
"""
Rich GitHub Repository Crawler with AI Summary

Crawls GitHub repos, generates AI-powered summary, sends rich HTML email.

Usage:
    uv run tasks/repo_crawler_rich.py [--send-email] [--to EMAIL]
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Add lib directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))

from github_tracker import GitHubTracker

try:
    import anthropic
    from anthropic import Anthropic
except ImportError:
    print("ERROR: Anthropic SDK not installed. Run: uv add anthropic")
    sys.exit(1)


def load_repos_config() -> dict:
    """Load repository configuration from GithubTracker/config.json."""
    config_path = Path(__file__).parent.parent / "config.json"

    if not config_path.exists():
        print(f"ERROR: config.json not found at {config_path}")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_updates(tracker: GitHubTracker, repos_config: dict) -> list:
    """Fetch updates from all configured repositories."""
    print("Checking GitHub repositories for updates...")

    if "repositories" not in repos_config:
        raise ValueError("'repositories' key missing from config.json github_updates_report")

    repositories = repos_config["repositories"]
    if not repositories:
        return []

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

    return all_updates


def generate_ai_summary(all_updates: list, anthropic_client: Anthropic) -> str:
    """Use Claude to generate intelligent summary of updates."""
    if not all_updates:
        return "No updates found in tracked repositories."

    # Prepare update data for Claude
    update_data = []
    for update in all_updates:
        repo_data = {
            "repo": f"{update.owner}/{update.repo}",
            "releases": [
                {
                    "tag": r.tag,
                    "name": r.name,
                    "published_at": r.published_at,
                    "body": r.body[:500] if r.body else ""
                }
                for r in update.new_releases
            ],
            "commits": [
                {
                    "sha": c.sha[:7],
                    "message": c.message,
                    "author": c.author,
                    "date": c.date
                }
                for c in update.new_commits
            ]
        }
        update_data.append(repo_data)

    prompt = f"""You are analyzing GitHub repository updates for a developer.

Here are the updates from the last 24 hours:

{json.dumps(update_data, indent=2)}

**IMPORTANT INSTRUCTIONS:**
- ONLY summarize significant updates: new features, major releases, breaking changes, important announcements
- IGNORE minor bug fixes, small patches, documentation updates, version bumps (like v1.0.1 → v1.0.2)
- IGNORE commits that are just "fix typo", "update README", "bump version", etc.
- If there are no significant updates, just say "No significant updates today - only minor maintenance and bug fixes"

Please provide:
1. A brief executive summary (2-3 sentences) - ONLY if there are significant updates
2. Key new features or major releases worth attention
3. Any breaking changes or important architectural changes
4. Recommended actions (only if critical)

Focus ONLY on what would interest a developer tracking new capabilities and major changes."""

    print("Generating AI summary with Claude...")

    try:
        message = anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return message.content[0].text

    except anthropic.APIError as e:
        print(f"WARNING: AI summary failed: {e}")
        return "AI summary unavailable (see updates below)."


def generate_html_email(all_updates: list, ai_summary: str, repos_count: int) -> str:
    """Generate rich HTML email with updates."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Count totals
    total_releases = sum(len(u.new_releases) for u in all_updates)
    total_commits = sum(len(u.new_commits) for u in all_updates)

    html = f"""<!DOCTYPE html>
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
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            margin: 0 0 10px 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 0;
            opacity: 0.9;
        }}
        .stats {{
            display: flex;
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-box {{
            flex: 1;
            background: #f7fafc;
            border-left: 4px solid #667eea;
            padding: 15px;
            border-radius: 4px;
        }}
        .stat-box .number {{
            font-size: 32px;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-box .label {{
            color: #718096;
            font-size: 14px;
        }}
        .summary {{
            background: #fffaf0;
            border-left: 4px solid #ed8936;
            padding: 20px;
            margin-bottom: 30px;
            border-radius: 4px;
        }}
        .summary h2 {{
            margin-top: 0;
            color: #ed8936;
        }}
        .repo-section {{
            margin-bottom: 40px;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            overflow: hidden;
        }}
        .repo-header {{
            background: #2d3748;
            color: white;
            padding: 15px 20px;
            font-size: 20px;
            font-weight: bold;
        }}
        .repo-content {{
            padding: 20px;
        }}
        .release {{
            margin-bottom: 25px;
            padding-bottom: 25px;
            border-bottom: 1px solid #e2e8f0;
        }}
        .release:last-child {{
            border-bottom: none;
        }}
        .release-tag {{
            display: inline-block;
            background: #48bb78;
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 14px;
            font-weight: bold;
            margin-bottom: 8px;
        }}
        .release-title {{
            font-size: 18px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .release-date {{
            color: #718096;
            font-size: 14px;
            margin-bottom: 10px;
        }}
        .release-body {{
            background: #f7fafc;
            padding: 15px;
            border-radius: 4px;
            white-space: pre-wrap;
            font-size: 14px;
        }}
        .commits {{
            margin-top: 20px;
        }}
        .commit {{
            padding: 10px;
            margin-bottom: 8px;
            background: #f7fafc;
            border-left: 3px solid #4299e1;
            border-radius: 4px;
        }}
        .commit-sha {{
            font-family: monospace;
            background: #2d3748;
            color: #68d391;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 12px;
        }}
        .commit-message {{
            font-weight: bold;
            margin: 5px 0;
        }}
        .commit-meta {{
            color: #718096;
            font-size: 13px;
        }}
        .no-updates {{
            text-align: center;
            padding: 40px;
            color: #718096;
        }}
        a {{
            color: #667eea;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 GitHub Updates Report</h1>
        <p>Generated: {timestamp}</p>
    </div>

    <div class="stats">
        <div class="stat-box">
            <div class="number">{len(all_updates)}</div>
            <div class="label">Repos with Updates</div>
        </div>
        <div class="stat-box">
            <div class="number">{total_releases}</div>
            <div class="label">New Releases</div>
        </div>
        <div class="stat-box">
            <div class="number">{total_commits}</div>
            <div class="label">Recent Commits</div>
        </div>
    </div>
"""

    # AI Summary section
    if ai_summary:
        html += f"""
    <div class="summary">
        <h2>🤖 AI Summary</h2>
        <p style="white-space: pre-wrap;">{ai_summary}</p>
    </div>
"""

    # No updates message
    if not all_updates:
        html += f"""
    <div class="no-updates">
        <h2>✅ All Up to Date</h2>
        <p>No new updates in tracked repositories.</p>
        <p style="font-size: 14px; margin-top: 20px;">Tracking {repos_count} repositories</p>
    </div>
"""

    # Repository updates
    for update in all_updates:
        html += f"""
    <div class="repo-section">
        <div class="repo-header">
            📦 {update.owner}/{update.repo}
        </div>
        <div class="repo-content">
"""

        # Releases
        if update.new_releases:
            html += "<h3>🎉 New Releases</h3>"
            for release in update.new_releases:
                # Parse date
                try:
                    pub_date = datetime.fromisoformat(release.published_at.replace("Z", "+00:00"))
                    date_str = pub_date.strftime("%B %d, %Y at %H:%M UTC")
                except (ValueError, TypeError) as e:
                    print(f"WARNING: Could not parse release date '{release.published_at}': {e}")
                    date_str = release.published_at or "Unknown"

                html += f"""
            <div class="release">
                <a href="{release.html_url}"><span class="release-tag">{release.tag}</span></a>
"""

                if release.name and release.name != release.tag:
                    html += f"""
                <div class="release-title">{release.name}</div>
"""

                html += f"""
                <div class="release-date">Published: {date_str}</div>
"""

                if release.body:
                    body = release.body.strip()
                    if len(body) > 500:
                        body = body[:500] + "..."
                    html += f"""
                <div class="release-body">{body}</div>
"""

                html += "</div>"

        # Commits
        if update.new_commits:
            html += "<h3>📝 Recent Commits (Last 24h)</h3>"
            html += '<div class="commits">'

            for commit in update.new_commits:
                # Parse date
                try:
                    commit_date = datetime.fromisoformat(commit.date.replace("Z", "+00:00"))
                    date_str = commit_date.strftime("%b %d, %H:%M")
                except (ValueError, TypeError) as e:
                    print(f"WARNING: Could not parse commit date '{commit.date}': {e}")
                    date_str = commit.date or "Unknown"

                html += f"""
            <div class="commit">
                <a href="{commit.html_url}"><span class="commit-sha">{commit.sha[:7]}</span></a>
                <div class="commit-message">{commit.message}</div>
                <div class="commit-meta">by {commit.author} on {date_str}</div>
            </div>
"""

            html += "</div>"

        html += """
        </div>
    </div>
"""

    html += """
    <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #e2e8f0; text-align: center; color: #718096; font-size: 14px;">
        <p>Generated by JeremyAgentTasks</p>
    </div>
</body>
</html>
"""

    return html


def send_html_email(html_content: str, to_email: str, send_mail_script: str):
    """Send HTML email using send_mail.py."""
    import subprocess
    import tempfile

    # Write HTML to temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_content)
        temp_file = f.name

    try:
        # Call send_mail.py with HTML mode
        cmd = [
            "uv", "run",
            send_mail_script,
            "--to", to_email,
            "--subject", f"🚀 GitHub Updates Report - {datetime.now().strftime('%Y-%m-%d')}",
            "--file", temp_file,
            "--html",  # Enable HTML mode
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            print("✅ Rich HTML email sent successfully!")
            print(result.stdout)
        else:
            print("ERROR sending email:")
            print(result.stderr)
            sys.exit(1)
    finally:
        # Cleanup temp file
        Path(temp_file).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Rich GitHub Repository Crawler")
    parser.add_argument("--send-email", action="store_true", help="Send report via email")
    parser.add_argument("--to", help="Email recipient")
    parser.add_argument(
        "--send-mail-script",
        default="/Users/wanghsuanchung/Projects/JeremyAgentTasks/tool_scripts/send_mail/send_mail.py",
        help="Path to send_mail.py script",
    )

    args = parser.parse_args()

    # Load configuration
    repos_config = load_repos_config()

    # Get GitHub token
    github_token = repos_config.get("github_token") or os.environ.get("GITHUB_TOKEN")
    if not github_token:
        print("WARNING: No GitHub token found. API rate limit is 60 req/hr.")

    # Get Anthropic API key
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    if not anthropic_key:
        print("WARNING: ANTHROPIC_API_KEY not set. AI summary will be skipped.")
        anthropic_client = None
    else:
        anthropic_client = Anthropic(api_key=anthropic_key)

    # Initialize tracker
    state_file = Path(__file__).parent.parent / "data" / "github_tracking_state.json"
    tracker = GitHubTracker(state_file=state_file, github_token=github_token)

    # Fetch updates
    all_updates = fetch_updates(tracker, repos_config)

    # Generate AI summary
    ai_summary = ""
    if anthropic_client and all_updates:
        ai_summary = generate_ai_summary(all_updates, anthropic_client)

    # Generate rich HTML email
    repos_count = len(repos_config["repositories"])
    html_content = generate_html_email(all_updates, ai_summary, repos_count)

    # Save HTML to file for preview
    preview_file = Path(__file__).parent.parent / "data" / "latest_report.html"
    preview_file.parent.mkdir(exist_ok=True)
    with open(preview_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"\n📄 Preview saved to: {preview_file}")

    # Send email if requested
    if args.send_email:
        if not args.to:
            print("ERROR: --to email address required when using --send-email")
            sys.exit(1)

        send_html_email(html_content, args.to, args.send_mail_script)
    else:
        print("\n💡 To send email, run with: --send-email --to your@email.com")


if __name__ == "__main__":
    main()
