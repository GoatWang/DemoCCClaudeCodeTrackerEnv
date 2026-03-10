# JeremyAgentTasks

Automated task scheduler and execution framework for recurring system administration and reporting tasks.

## Project Structure

```
JeremyAgentTasks/
├── scheduler.py              # Main scheduler daemon
├── tasks/                    # Task scripts
│   └── server_security_check.py
├── prompts/                  # Development prompts and notes
├── config.json               # Task configuration
├── pyproject.toml           # Dependencies
└── README.md                # Documentation
```

## Quick Start

```bash
# Install dependencies
cd /Users/wanghsuanchung/Projects/JeremyAgentTasks
uv sync

# Test a task immediately
uv run tasks/server_security_check.py

# Test with email
uv run scheduler.py --run-now server_security_report

# Run scheduler (will execute tasks on schedule)
uv run scheduler.py
```

## Available Tasks

- **GitHub Updates Report** (`/repo_updates_scheduler`): Daily tracking of GitHub repository updates with AI-powered summaries
- **server_security_report**: Daily security audit of Mac Mini server (firewall, SSH, ports, FileVault)

## Adding New Tasks

See README.md for detailed instructions on creating new tasks.

---

## 每日 Claude Code 追蹤系統架構

### 系統概覽

```
┌─────────────────────────────────────────────────────────────────┐
│                     每日 GitHub 追蹤系統                          │
│                   Daily GitHub Tracking System                   │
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

### 系統組件

#### 1. **排程器 (Scheduler)** - `launchd`
- **檔案位置**: `~/Library/LaunchAgents/com.jeremy.task.claude-repo-updates.plist`
- **執行時間**: 每日上午 11:00
- **執行命令**: `claude -p /repo_updates_scheduler`
- **日誌位置**:
  - 標準輸出: `/tmp/jeremy-task-claude-repo-updates.log`
  - 錯誤輸出: `/tmp/jeremy-task-claude-repo-updates.error.log`

#### 2. **Claude Command** - `/repo_updates_scheduler`
- **檔案位置**: `.claude/commands/repo_updates_scheduler.md`
- **功能**: 協調整個追蹤流程的 AI agent
- **工作流程**:
  1. 讀取配置 (`config.json`, `GithubTracker/config.json`)
  2. 執行 GitHub 更新檢查
  3. AI 分析與篩選重要更新
  4. 生成雙語摘要（繁體中文 + English）
  5. 產生 HTML 報告
  6. 發送郵件

#### 3. **GitHub 追蹤器** - `GithubTracker/`
- **核心腳本**:
  - `tasks/github_updates_check.py`: 檢查 GitHub 更新
  - `tasks/repo_crawler_rich.py`: 產生豐富 HTML 報告
  - `lib/github_tracker.py`: GitHub API 包裝器
- **配置**: `GithubTracker/config.json`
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
      }
    ]
  }
  ```
- **狀態追蹤**: `GithubTracker/data/github_tracking_state.json`
  - 記錄每個 repo 的最後檢查時間
  - 記錄最後見到的 release tag 和 commit SHA
  - 避免重複通知

#### 4. **AI 分析與篩選**
- **篩選規則**:
  - ✅ **包含**: 新功能、重大版本、破壞性變更、重要公告
  - ❌ **排除**: Bug 修正、文檔更新、小版本號、依賴更新
- **摘要格式**:
  - 執行摘要（2-3 句話）
  - 關鍵亮點
  - 建議行動
- **雙語輸出**: 繁體中文（優先顯示）+ English

#### 5. **郵件發送** - `tool_scripts/send_mail/`
- **發送工具**: `send_mail.py` (使用 Mailgun API)
- **配置**: `tool_scripts/send_mail/config.json`
  ```json
  {
    "MAILGUN_API_KEY": "key-xxx",
    "MAILGUN_DOMAIN": "sandbox...mailgun.org",
    "FROM_EMAIL": "jeremy@sandbox...mailgun.org"
  }
  ```
- **郵件格式**: Rich HTML with:
  - 漸層背景標題（紫色主題）
  - 統計摘要區塊
  - 中文摘要區塊（淺藍/紫色高亮）
  - 英文摘要區塊（橘色高亮）
  - 各 repo 的詳細更新列表
  - 響應式設計

#### 6. **本地預覽**
- **輸出位置**: `GithubTracker/data/latest_report.html`
- **查看方式**: `open GithubTracker/data/latest_report.html`

### 資料流

```
1. launchd 觸發 (11:00 AM)
   ↓
2. Claude Command 啟動
   ↓
3. 讀取配置檔
   ├─ config.json (郵件配置)
   └─ GithubTracker/config.json (追蹤的 repos)
   ↓
4. GitHub API 請求
   ├─ 檢查新 releases (自上次檢查以來)
   └─ 檢查新 commits (過去 24 小時)
   ↓
5. 更新追蹤狀態
   └─ github_tracking_state.json
   ↓
6. AI 分析
   ├─ 篩選重要更新
   ├─ 生成中文摘要
   └─ 生成英文摘要
   ↓
7. HTML 報告生成
   ├─ 保存到 /tmp/github_updates_report.html
   └─ 保存到 GithubTracker/data/latest_report.html
   ↓
8. Mailgun API 發送郵件
   └─ 發送到 your-email@example.com
   ↓
9. 記錄執行日誌
   └─ /tmp/jeremy-task-claude-repo-updates.log
```

### 時間範圍設定

- **Releases**: 自上次檢查以來的所有新 releases（由 state file 追蹤）
- **Commits**: 過去 24 小時（硬編碼於 `GithubTracker/lib/github_tracker.py` line 214）
  - 修改方式: 編輯 `timedelta(hours=24)` 為其他值

### 手動執行

```bash
# 方式 1: 透過 Claude Command (推薦)
cd /Users/wanghsuanchung/Projects/JeremyAgentTasks
claude -p "/repo_updates_scheduler"

# 方式 2: 透過 launchd 立即執行
launchctl start com.jeremy.task.claude-repo-updates

# 方式 3: 直接執行 Python 腳本（僅檢查，不發郵件）
uv run GithubTracker/tasks/github_updates_check.py --days 1

# 方式 4: 執行完整流程（包含郵件）
uv run GithubTracker/tasks/repo_crawler_rich.py --send-email --to your-email@example.com
```

### 查看日誌

```bash
# 查看執行日誌
tail -f /tmp/jeremy-task-claude-repo-updates.log

# 查看錯誤日誌
tail -f /tmp/jeremy-task-claude-repo-updates.error.log

# 查看 launchd 狀態
launchctl list | grep jeremy

# 查看追蹤狀態
cat GithubTracker/data/github_tracking_state.json

# 預覽最新報告
open GithubTracker/data/latest_report.html
```

### 添加新的追蹤 Repository

編輯 `GithubTracker/config.json`:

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

### 系統狀態

- ✅ **運行中**: `launchctl list | grep jeremy` 顯示 `0` (exit code)
- ✅ **最後成功執行**: 2026-03-10 11:02 (根據 log)
- ✅ **追蹤的 repos**: 1 個 (anthropics/claude-code)
- ✅ **最後 release**: v2.1.72
- ✅ **郵件發送**: 成功 (your-email@example.com)

---

# Project Guidelines

8. File naming convention: When creating ANY files in the `prompts/` folder (including .py, .md, .yaml, .json, etc.), use the naming convention `YYYYMMDD_ID_description.extension` where:
    - `YYYYMMDD` is the current date (e.g., 20250929)
    - `ID` is a sequential number starting from 0 for each day (0, 1, 2, ...)
    - `description` is a brief task description using underscores
    - `extension` is the appropriate file extension (.py, .md, .yaml, .json, etc.)
    - **Auto-determining the ID**: Before creating a file, scan the `prompts/` folder for files with today's date prefix using:
      ```bash
      ls prompts/ | grep "^YYYYMMDD" | cut -d'_' -f2 | sort -n | tail -1
      ```
      Then use (max_id + 1) as the new ID. If no files exist for today, start with 0.
    - Examples:
      - `prompts/20250929_0_grok4_comedy_search.py`
      - `prompts/20250926_0_rate_comedy_materials_plan.md`
      - `prompts/20250929_1_title_generation_template.yaml`

---

## Mac Mini Server Info

### Network

| Type | Address |
|---|---|
| Tailscale IP | `100.85.20.96` |
| Fixed (public) IP | `114.34.86.208` |
| Internal (LAN) IP | `192.168.0.188` |

### Services

| Service | Address | Internal Port |
|---|---|---|
| Website (Django) | `http://114.34.86.208:1111` | `8800` (Django dev server) |
| SSH | `114.34.86.208:222` | `222` |
| Screen Sharing | `100.85.20.96` or `192.168.0.188` | VNC |

### Web Server

- **Framework:** Django 5.1 (Python >= 3.10, managed by `uv`)
- **Project path:** `/Users/wanghsuanchung/Projects/CCStockWorkEnv/tool_scripts/web_server/`
- **Start:** `bash /Users/wanghsuanchung/Projects/CCStockWorkEnv/tool_scripts/web_server/start_server.sh`
- **Database:** SQLite3

### macOS Application Firewall

Enabled with the following apps allowed for incoming connections:

```bash
# Add rules BEFORE enabling firewall to avoid lockout
# --add <path>        = Register the binary with the firewall (put it on the list)
# --unblockapp <path> = Allow that binary to accept/listen for incoming connections
# --setglobalstate on = Turn the firewall on (do this LAST after all rules are added)

# SSH — allow sshd to listen on port 222 for incoming SSH connections
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /usr/sbin/sshd
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp /usr/sbin/sshd

# Screen Sharing — allow screensharingd to listen for incoming VNC connections
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /usr/libexec/screensharingd
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp /usr/libexec/screensharingd

# Django (Python venv) — allow Python to listen on port 8800 for website traffic (external: 1111 → internal: 8800)
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /Users/wanghsuanchung/Projects/CCStockWorkEnv/tool_scripts/web_server/.venv/bin/python3
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp /Users/wanghsuanchung/Projects/CCStockWorkEnv/tool_scripts/web_server/.venv/bin/python3

# Enable firewall LAST — only after all allow rules are in place
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --setglobalstate on

# Verify — list all registered apps and their allow/block status
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --listapps
```

**Note:** The firewall controls which apps can **listen** for incoming connections. It does not affect outgoing connections or local program execution via SSH. Always add allow rules before enabling the firewall to prevent lockout.
