# CCClaudeCodeTrackerEnv

**Claude Code GitHub Updates Tracker with AI-Powered Summaries**

Automated system that tracks GitHub repositories (especially Claude Code), analyzes updates using AI, generates bilingual summaries (Chinese + English), and sends beautiful HTML email reports daily.

---

## 🌟 Features

- 🤖 **AI-Powered Analysis**: Automatically filters significant updates (new features, major releases) and ignores noise (bug fixes, docs updates)
- 🌐 **Bilingual Summaries**: Generates reports in both Traditional Chinese (繁體中文) and English
- 📧 **Rich HTML Emails**: Beautiful, responsive email reports with gradient backgrounds and highlighted sections
- ⏰ **Automated Scheduling**: Runs daily via macOS launchd at 11:00 AM
- 📊 **State Tracking**: Avoids duplicate notifications by tracking last seen releases and commits
- 🎨 **Local Preview**: Saves HTML reports locally for immediate viewing

---

## 📋 System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                Daily GitHub Tracking System                      │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   launchd    │─────>│ Claude Agent │─────>│ GitHub API   │
│  (11:00 AM)  │      │   Command    │      │   Fetcher    │
└──────────────┘      └──────────────┘      └──────────────┘
                             │                      │
                             v                      v
                      ┌─────────────────────────────────┐
                      │   AI Analysis & Filtering       │
                      │  (Focus on significant updates) │
                      └─────────────────────────────────┘
                             │
                ┌────────────┴────────────┐
                v                         v
         ┌─────────────┐          ┌─────────────┐
         │  Rich HTML  │          │   Mailgun   │
         │   Report    │─────────>│    Email    │
         └─────────────┘          └─────────────┘
                │
                v
         ┌─────────────┐
         │  Local File │
         │   Preview   │
         └─────────────┘
```

---

## 🚀 Quick Start

### 1. Prerequisites

- **macOS** (for launchd scheduling)
- **Claude Code CLI** installed (`claude` command available)
- **Python 3.10+** with `uv` package manager
- **GitHub Personal Access Token** (for API access)
- **Mailgun Account** (for sending emails)

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd CCClaudeCodeTrackerEnv

# Install dependencies
uv sync
```

### 3. Configuration

#### A. Main Configuration (`config.json`)

```bash
cp config.json.template config.json
# Edit config.json:
# - Update send_mail_script_path with your actual path
# - Set email_to to your email address
```

#### B. GitHub Tracker Configuration (`GithubTracker/config.json`)

```bash
cp GithubTracker/config.json.template GithubTracker/config.json
# Edit GithubTracker/config.json:
# - Add your GitHub personal access token
# - Configure repositories to track
```

**Get GitHub Token**: https://github.com/settings/tokens (need `repo` scope for private repos, or no scopes for public repos)

#### C. Email Configuration (`tool_scripts/send_mail/config.json`)

```bash
cp tool_scripts/send_mail/config.json.template tool_scripts/send_mail/config.json
# Edit tool_scripts/send_mail/config.json:
# - Add your Mailgun API key
# - Add your Mailgun domain
# - Set FROM_EMAIL
```

**Get Mailgun Credentials**: https://app.mailgun.com/ (free tier: 5,000 emails/month)

#### D. Environment Variables (Optional - for Telegram bot)

```bash
cp .env.template .env
# Edit .env if you want Telegram bot integration
```

### 4. Test Run

```bash
# Test the GitHub tracker (no email)
uv run GithubTracker/tasks/github_updates_check.py --days 1

# Test the full flow via Claude Command (recommended)
claude -p "/repo_updates_scheduler"

# View the generated report
open GithubTracker/data/latest_report.html
```

### 5. Setup Automated Scheduling (launchd)

```bash
# 1. Edit the plist template with your actual paths
cp plists/com.jeremy.task.claude-repo-updates.plist.template \
   plists/com.jeremy.task.claude-repo-updates.plist

# Edit plists/com.jeremy.task.claude-repo-updates.plist:
# - Update all paths (claude binary, working directory, etc.)
# - Add your GitHub token in EnvironmentVariables

# 2. Install the launchd job
cp plists/com.jeremy.task.claude-repo-updates.plist \
   ~/Library/LaunchAgents/

# 3. Load it
launchctl load ~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist

# 4. Test immediately (don't wait for 11 AM)
launchctl start com.jeremy.task.claude-repo-updates

# 5. Check status
launchctl list | grep jeremy
```

---

## 📖 Usage

### Manual Execution

```bash
# Method 1: Via Claude Command (recommended)
cd /path/to/CCClaudeCodeTrackerEnv
claude -p "/repo_updates_scheduler"

# Method 2: Via launchd
launchctl start com.jeremy.task.claude-repo-updates

# Method 3: Python script only (no email)
uv run GithubTracker/tasks/github_updates_check.py --days 1

# Method 4: Full flow with email
uv run GithubTracker/tasks/repo_crawler_rich.py \
  --send-email \
  --to your@email.com
```

### View Logs

```bash
# Execution logs
tail -f /tmp/jeremy-task-claude-repo-updates.log

# Error logs
tail -f /tmp/jeremy-task-claude-repo-updates.error.log

# Check launchd status
launchctl list | grep jeremy

# View tracking state (last seen releases/commits)
cat GithubTracker/data/github_tracking_state.json

# Preview latest report
open GithubTracker/data/latest_report.html
```

### Add More Repositories

Edit `GithubTracker/config.json`:

```json
{
  "github_token": "ghp_xxx",
  "repositories": [
    {
      "owner": "anthropics",
      "repo": "claude-code",
      "branch": "main",
      "track_releases": true,
      "track_commits": true
    },
    {
      "owner": "your-org",
      "repo": "your-repo",
      "branch": "main",
      "track_releases": true,
      "track_commits": false
    }
  ]
}
```

---

## 🎯 How It Works

### 1. Data Collection
- Checks GitHub API for new releases (since last check)
- Fetches recent commits (last 24 hours by default)
- Updates state file to avoid duplicate notifications

### 2. AI Analysis & Filtering
**Focuses on significant updates:**
- ✅ New features
- ✅ Major releases (v1.0.0, v2.0.0)
- ✅ Breaking changes
- ✅ Important announcements

**Ignores minor updates:**
- ❌ Bug fixes (unless critical)
- ❌ Documentation updates
- ❌ Patch versions (v1.0.1 → v1.0.2)
- ❌ Dependency bumps

### 3. Bilingual Summary Generation
- **Chinese Summary**: Traditional Chinese (繁體中文) with key highlights
- **English Summary**: Detailed analysis with recommended actions
- Both summaries include:
  - Executive summary (2-3 sentences)
  - Key highlights
  - Recommended actions (if any)

### 4. HTML Report Generation
Beautiful, responsive email with:
- 🎨 Gradient header (purple theme)
- 📊 Statistics summary (repos checked, releases, commits)
- 🇹🇼 Chinese summary (light blue/purple highlight)
- 🇬🇧 English summary (orange highlight)
- 📝 Detailed updates per repository
- 🔗 Direct links to releases and commits

### 5. Email Delivery
- Sends via Mailgun API
- Saves local preview to `GithubTracker/data/latest_report.html`
- Logs execution results

---

## 📁 Project Structure

```
CCClaudeCodeTrackerEnv/
├── .claude/
│   ├── commands/
│   │   └── repo_updates_scheduler.md    # Main Claude command
│   └── CLAUDE.md                         # Claude Code config
├── GithubTracker/
│   ├── lib/
│   │   └── github_tracker.py            # GitHub API wrapper
│   ├── tasks/
│   │   ├── github_updates_check.py      # Check for updates
│   │   └── repo_crawler_rich.py         # Generate HTML report
│   ├── data/                            # Output directory
│   │   ├── latest_report.html           # Latest report preview
│   │   └── github_tracking_state.json   # State tracking
│   └── config.json                      # Repos to track (SENSITIVE)
├── tool_scripts/
│   └── send_mail/
│       ├── send_mail.py                 # Mailgun email sender
│       └── config.json                  # Mailgun config (SENSITIVE)
├── plists/
│   └── com.jeremy.task.claude-repo-updates.plist  # launchd config
├── config.json                          # Main config (SENSITIVE)
├── .env                                 # Environment vars (SENSITIVE)
├── .gitignore                           # Protects sensitive files
├── pyproject.toml                       # Python dependencies
├── uv.lock                              # Locked dependencies
├── CLAUDE.md                            # System architecture docs
└── README.md                            # This file
```

---

## 🔒 Security Notes

**Never commit these files to git:**
- ❌ `config.json` (contains email config)
- ❌ `GithubTracker/config.json` (contains GitHub token)
- ❌ `tool_scripts/send_mail/config.json` (contains Mailgun API key)
- ❌ `plists/*.plist` (may contain tokens)
- ❌ `.env` (contains Telegram bot token)
- ❌ `GithubTracker/data/*` (runtime data)

**Safe to commit:**
- ✅ All `.template` files
- ✅ Source code (`.py`, `.md` files)
- ✅ `.gitignore`
- ✅ Documentation

The `.gitignore` file is already configured to protect sensitive files.

---

## ⚙️ Configuration Options

### Time Range for Commits

Default: Last 24 hours

To change, edit `GithubTracker/lib/github_tracker.py` line 214:

```python
# Change from 24 hours to 48 hours
since_time = datetime.now(timezone.utc) - timedelta(hours=48)
```

### Schedule Time

Default: 11:00 AM daily

To change, edit `plists/com.jeremy.task.claude-repo-updates.plist`:

```xml
<key>StartCalendarInterval</key>
<dict>
    <key>Hour</key>
    <integer>14</integer>  <!-- Change to 2 PM -->
    <key>Minute</key>
    <integer>30</integer>  <!-- At 30 minutes past -->
</dict>
```

Then reload:

```bash
launchctl unload ~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist
launchctl load ~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist
```

---

## 🐛 Troubleshooting

### Email not sending

1. **Check Mailgun config:**
   ```bash
   cat tool_scripts/send_mail/config.json
   ```

2. **Test send_mail.py directly:**
   ```bash
   uv run tool_scripts/send_mail/send_mail.py \
     --to your@email.com \
     --subject "Test" \
     --body "Hello"
   ```

3. **Check Mailgun dashboard** for failed deliveries

### Task not running via launchd

1. **Check if loaded:**
   ```bash
   launchctl list | grep jeremy
   ```

2. **Check logs:**
   ```bash
   tail -f /tmp/jeremy-task-claude-repo-updates.log
   tail -f /tmp/jeremy-task-claude-repo-updates.error.log
   ```

3. **Test manually:**
   ```bash
   launchctl start com.jeremy.task.claude-repo-updates
   ```

4. **Reload if plist changed:**
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist
   launchctl load ~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist
   ```

### GitHub API rate limit

- **Unauthenticated**: 60 requests/hour
- **Authenticated**: 5,000 requests/hour
- **Solution**: Make sure your GitHub token is configured

Check rate limit:

```bash
curl -H "Authorization: token YOUR_TOKEN" \
  https://api.github.com/rate_limit
```

### No updates found

This is normal! The system:
- ✅ Only shows **significant** updates (filters out noise)
- ✅ Tracks state to avoid duplicates
- ✅ Still sends an email saying "no significant updates"

To see all updates (including minor ones), run:

```bash
uv run GithubTracker/tasks/github_updates_check.py --days 7
```

---

## 📝 Example Output

### Email Report (When Updates Found)

```
🚀 GitHub Updates Report
2026-03-09 to 2026-03-10

📊 Summary
• Repositories checked: 1
• New releases: 1
• Recent commits: 3

📝 中文摘要
Claude Code 發布了 v2.1.72 版本，新增 /plan 指令的
description 參數、/copy 指令的 write-to-file 功能，
以及 ExitWorktree 工具。同時簡化了 effort levels
並大幅降低 token 成本（12 倍）。

🧠 AI Summary
Claude Code v2.1.72 introduces several developer-friendly
improvements including description arguments for /plan,
write-to-file capability in /copy, and the new ExitWorktree
tool. Notable performance improvements include 12x token
cost reduction.

Key Highlights:
• New /plan description argument for better context
• /copy can now write directly to files
• Simplified effort levels (3 → 2)
• 12x reduction in token costs

Recommended Actions:
✅ Update to v2.1.72 to benefit from cost savings
✅ Try the new /plan description feature
```

### Console Output

```
📊 Checked 1 repository
🎉 Found significant updates in 1 repo: anthropics/claude-code (v2.1.72)
📄 Preview: GithubTracker/data/latest_report.html
✅ Email sent to your@email.com
```

---

## 🤝 Contributing

Feel free to:
- Add more repositories to track
- Customize the HTML email template
- Adjust AI filtering rules
- Add more notification channels (Slack, Discord, etc.)

---

## 📄 License

This project is open source. Use it however you like!

---

## 🙏 Acknowledgments

- **Claude Code** by Anthropic - The amazing AI coding assistant
- **Mailgun** - Reliable email delivery service
- **GitHub API** - For providing repository data

---

## 📧 Support

For issues or questions, check:
- `CLAUDE.md` - Detailed system architecture
- Log files in `/tmp/jeremy-task-claude-repo-updates.log`
- GitHub API documentation: https://docs.github.com/en/rest

---

**Made with ❤️ and 🤖 Claude Code**
