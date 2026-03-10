# Repo Updates Scheduler

Check GitHub repositories for updates, generate AI-powered summary, and send rich HTML email.

## Usage

```bash
cd /Users/wanghsuanchung/Projects/JeremyAgentTasks
claude -p "/repo_updates_scheduler"
```

## What It Does

1. **Fetches updates** from repositories configured in `config.json`
2. **Analyzes updates** and creates intelligent summary (focuses on new features, ignores minor bug fixes)
3. **Generates rich HTML email** with beautiful formatting
4. **Sends email** to configured recipient

## Instructions

You are a GitHub repository update checker and summarizer.

### Step 1: Fetch Updates

Run the existing GitHub update checker with 1-day lookback:

```bash
uv run GithubTracker/tasks/github_updates_check.py --days 1
```

**Time Range for Updates:**
- **Releases:** All new releases since last check (tracked in state file)
- **Commits:** Last 24 hours (hardcoded in GithubTracker/lib/github_tracker.py line 214)

You can modify the time range in `config.json` if needed (see configuration section below).

Capture the output to analyze.

### Step 2: Analyze and Filter Updates

**IMPORTANT FILTERING RULES:**

Only focus on significant updates:
- ✅ New features
- ✅ Major releases (v1.0.0, v2.0.0, v3.0.0)
- ✅ Breaking changes
- ✅ Important announcements
- ✅ New capabilities

**IGNORE minor updates:**
- ❌ Bug fixes (unless critical security)
- ❌ Documentation updates
- ❌ Patch versions (v1.0.1 → v1.0.2)
- ❌ README changes
- ❌ Typo fixes
- ❌ Dependency bumps

### Step 3: Generate AI Summary

**IMPORTANT: Generate summaries in BOTH Traditional Chinese (繁體中文) AND English.**

If there are significant updates, provide:

1. **Executive Summary** (2-3 sentences)
   - What's new and why it matters
   - Focus on developer impact

2. **Key Highlights**
   - New features worth trying
   - Breaking changes to be aware of
   - Important releases

3. **Recommended Actions** (if any)
   - Should you upgrade?
   - Any migration needed?
   - New features to explore?

If NO significant updates found:
- Chinese: "今日無重要更新，僅有小幅維護與錯誤修正。"
- English: "No significant updates today - only minor maintenance and bug fixes."

### Step 4: Generate Rich HTML Email

Create an HTML email with:

**Header:**
- Title: "🚀 GitHub Updates Report"
- Date: Current date
- Time range: Start date to End date (e.g., "2026-03-01 to 2026-03-07")
- Gradient background (purple theme)

**Stats Section:**
- Number of repos with updates
- Number of new releases
- Number of recent commits

**Chinese Summary Section (FIRST - appears before English):**
- Light blue/purple highlight box
- Title: "📝 中文摘要"
- Translate your English summary into Traditional Chinese (繁體中文)
- Include all key points from the English version
- Keep formatting consistent with English version

**AI Summary Section (English):**
- Orange highlight box
- Title: "🧠 AI Summary"
- Your intelligent summary from Step 3

**Updates by Repository:**
For each repo with significant updates:
- Repository name in dark header
- New releases with:
  - Green version tag
  - Release title
  - Publication date
  - Release notes (first 500 chars)
  - Link to release
- Recent commits with:
  - Commit SHA (monospace, green)
  - Commit message
  - Author and date
  - Link to commit

**Styling:**
- Use professional color scheme (purples, greens, blues)
- Responsive design
- Clean, readable typography
- Proper spacing and hierarchy

### Step 5: Send Email

Save the HTML to a temp file and send via `send_mail.py`.

Read `config.json` to get the values:
- `send_mail_script_path` for the script path
- `tasks.github_updates_report.email_to` for the recipient
- `tasks.github_updates_report.email_subject` for the subject line

```bash
uv run <send_mail_script_path> \
  --to <email_to> \
  --subject "<email_subject> - YYYY-MM-DD" \
  --body "GitHub Updates Report. Please view the HTML version for the full report." \
  --html-file /tmp/github_updates_report.html
```

Also save a preview copy to `GithubTracker/data/latest_report.html` for local viewing.

## Configuration

### Repositories

Configured in `GithubTracker/config.json`:

```json
"repositories": [
  {
    "owner": "anthropics",
    "repo": "claude-code",
    "branch": "main",
    "track_releases": true,
    "track_commits": true
  }
]
```

### Time Range

**Releases:**
- Tracked since last check (state stored in `GithubTracker/data/github_tracking_state.json`)
- Will show all new releases since last run

**Commits:**
- Default: Last 24 hours
- Configured in `GithubTracker/lib/github_tracker.py` line 214: `timedelta(hours=24)`
- To change: Edit that line (e.g., `timedelta(hours=48)` for 48 hours)

### Filtering

The AI automatically filters updates to focus on significant changes:
- ✅ New features, major releases, breaking changes
- ❌ Minor bug fixes, docs updates, patch versions

## Output

At the end, report:
- ✅ How many repos were checked
- ✅ How many had significant updates
- ✅ Whether email was sent successfully
- ✅ Path to preview HTML file (`GithubTracker/data/latest_report.html`)

## Error Handling

If errors occur:
- GitHub API errors → Report which repos failed
- Email sending errors → Show error message
- No updates found → Still generate "no updates" email

## Examples

**Example: Significant updates found**
```
📊 Checked 4 repositories
🎉 Found significant updates in 2 repos:
   - anthropics/anthropic-sdk-python (v1.0.0 → v2.0.0)
   - modelcontextprotocol/python-sdk (new features)

📄 Preview: data/latest_report.html
✅ Email sent to your-email@example.com
```

**Example: No significant updates**
```
📊 Checked 4 repositories
✨ No significant updates today - only minor bug fixes

📄 Preview: data/latest_report.html
✅ Email sent to your-email@example.com
```

## Notes

- Runs via launchd daily at 11 AM
- State is tracked in `GithubTracker/data/github_tracking_state.json`
- HTML preview always saved to `GithubTracker/data/latest_report.html`
- Focuses on quality over quantity (filters noise)
