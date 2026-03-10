# CCClaudeCodeTrackerEnv - Setup Checklist

## ✅ Project Files Included

### Core Documentation
- [x] `README.md` - Complete setup guide with examples
- [x] `CLAUDE.md` - Detailed system architecture documentation
- [x] `.gitignore` - Protection for sensitive files

### Source Code
- [x] `GithubTracker/lib/github_tracker.py` - GitHub API wrapper
- [x] `GithubTracker/tasks/github_updates_check.py` - Update checker
- [x] `GithubTracker/tasks/repo_crawler_rich.py` - HTML report generator
- [x] `tool_scripts/send_mail/send_mail.py` - Email sender (Mailgun)

### Configuration Templates (SAFE - no secrets)
- [x] `config.json.template` - Main config template
- [x] `GithubTracker/config.json.template` - GitHub tracker config template
- [x] `tool_scripts/send_mail/config.json.template` - Email config template
- [x] `.env.template` - Environment variables template
- [x] `plists/com.jeremy.task.claude-repo-updates.plist.template` - launchd config template

### Claude Code Integration
- [x] `.claude/commands/repo_updates_scheduler.md` - Main Claude command
- [x] `.claude/agents/core-review.md` - Code review agent
- [x] `.claude/CLAUDE.md` - Claude Code project config

### Dependencies
- [x] `pyproject.toml` - Python project metadata
- [x] `uv.lock` - Locked dependencies

---

## 🔒 Security Check

### ✅ Safe Files (No Sensitive Data)
All files in this demo repo contain:
- Template placeholders (e.g., `YOUR_TOKEN_HERE`, `ghp_xxx`)
- Example values (e.g., `sandbox...mailgun.org`)
- NO actual API keys, tokens, or credentials

### 🚫 Sensitive Files (Not Included)
The following files are **NOT** in this demo repo (protected by `.gitignore`):
- `config.json` (actual email config)
- `GithubTracker/config.json` (actual GitHub token)
- `tool_scripts/send_mail/config.json` (actual Mailgun credentials)
- `plists/*.plist` (actual launchd config with tokens)
- `.env` (actual environment variables)
- `GithubTracker/data/*` (runtime data)
- `prompts/*` (development notes)

---

## 📋 Setup Steps (After Cloning)

### 1. Install Dependencies
```bash
cd CCClaudeCodeTrackerEnv
uv sync
```

### 2. Create Configuration Files
```bash
# Main config
cp config.json.template config.json
# Edit: update paths and email

# GitHub tracker config
cp GithubTracker/config.json.template GithubTracker/config.json
# Edit: add GitHub token

# Email config
cp tool_scripts/send_mail/config.json.template tool_scripts/send_mail/config.json
# Edit: add Mailgun credentials

# (Optional) Telegram bot
cp .env.template .env
# Edit: add Telegram bot token
```

### 3. Test Run
```bash
# Test GitHub tracker
uv run GithubTracker/tasks/github_updates_check.py --days 1

# Test full flow via Claude
claude -p "/repo_updates_scheduler"

# View report
open GithubTracker/data/latest_report.html
```

### 4. Setup Scheduling
```bash
# Create plist with actual paths
cp plists/com.jeremy.task.claude-repo-updates.plist.template \
   plists/com.jeremy.task.claude-repo-updates.plist
# Edit: update all paths and tokens

# Install
cp plists/com.jeremy.task.claude-repo-updates.plist \
   ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist

# Test
launchctl start com.jeremy.task.claude-repo-updates
```

---

## 🎯 Key Features

1. **AI-Powered Filtering**
   - Focuses on significant updates only
   - Ignores minor bug fixes and docs updates

2. **Bilingual Summaries**
   - Traditional Chinese (繁體中文)
   - English

3. **Beautiful HTML Reports**
   - Gradient backgrounds
   - Highlighted summaries
   - Responsive design

4. **Automated Daily Execution**
   - Runs at 11:00 AM via launchd
   - Sends email via Mailgun
   - Saves local preview

5. **State Tracking**
   - Tracks last seen releases and commits
   - Avoids duplicate notifications

---

## 📊 Project Statistics

- **Total Files**: 18
- **Python Scripts**: 4
- **Configuration Templates**: 5
- **Documentation**: 4
- **Lines of Code**: ~1,500+
- **Dependencies**: 3 (requests, requests-toolbelt, python-dotenv)

---

## 🔗 External Services Required

1. **GitHub Personal Access Token**
   - Get from: https://github.com/settings/tokens
   - Scopes: `repo` (for private repos) or no scopes (for public repos)

2. **Mailgun Account**
   - Sign up: https://app.mailgun.com/
   - Free tier: 5,000 emails/month

3. **Claude Code CLI** (optional but recommended)
   - Install: https://claude.ai/download
   - Used for AI-powered orchestration

---

## 🚀 Ready to Deploy!

This repository is ready to be:
- ✅ Pushed to GitHub (all sensitive data protected)
- ✅ Shared publicly
- ✅ Cloned and set up by others
- ✅ Used as a template for similar projects

**Remember**: Never commit actual `config.json`, `.env`, or `.plist` files with real credentials!

---

## 📝 Quick Reference

### Useful Commands
```bash
# Test email sending
uv run tool_scripts/send_mail/send_mail.py --to your@email.com --subject "Test" --body "Hello"

# Check updates for past week
uv run GithubTracker/tasks/github_updates_check.py --days 7

# Run full flow immediately
claude -p "/repo_updates_scheduler"

# Check launchd status
launchctl list | grep jeremy

# View logs
tail -f /tmp/jeremy-task-claude-repo-updates.log
```

### File Locations
- **Logs**: `/tmp/jeremy-task-claude-repo-updates.log`
- **Reports**: `GithubTracker/data/latest_report.html`
- **State**: `GithubTracker/data/github_tracking_state.json`
- **launchd**: `~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist`

---

**Project Status**: ✅ Ready for Git & Public Sharing

No sensitive information included • All credentials are templates • Safe to push to public repo
