<div align="center">

<img src="docs/images/hero-en.png" alt="Smart Saver 4.0 — Save your Claude Code quota without losing quality" width="100%">

**English** · [Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [繁體中文](docs/README.zh-TW.md)

![Version](https://img.shields.io/badge/version-4.0-66e3c3?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-D97757?style=for-the-badge)
![Local](https://img.shields.io/badge/data-100%25%20local-102b3e?style=for-the-badge)
![Platforms](https://img.shields.io/badge/Windows%20·%20Linux%20·%20WSL-supported-0b1e2c?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)

### See your limits live. Spend tokens on purpose. Keep the quality where it matters.

</div>

---

## Table of contents

1. [What is Smart Saver?](#-what-is-smart-saver)
2. [Features](#-features)
3. [How it works](#-how-it-works)
4. [Installation](#-installation)
5. [Daily use](#-daily-use)
6. [Terminal monitor](#-terminal-monitor)
7. [Web panel](#-web-panel)
8. [Measure the savings yourself](#-measure-the-savings-yourself)
9. [Version backups and recovery](#-version-backups-and-recovery)
10. [Configuration](#-configuration)
11. [Privacy and honest limits](#-privacy-and-honest-limits)
12. [Troubleshooting and uninstall](#-troubleshooting-and-uninstall)
13. [FAQ](#-faq)

---

## 💡 What is Smart Saver?

**Smart Saver** is a skill + hook set for **Claude Code** that watches your **5‑hour session** and **7‑day weekly** limits in real time and gently adjusts how Claude works so the quota lasts longer — without cutting corners on critical tasks.

- 📊 A **status bar** shows quota, context and today's budget on every turn.
- 🤖 An **auto mode** moves through `normal → eco → intensive → reserve` as usage rises.
- 🛡️ **Quality guard**: prompts about auth, payments, migrations, security or production disable all trimming.
- 🖥️ A **terminal monitor** and a **private web panel** with history, exports and recovery.
- 🔒 **Everything stays on your machine.** No telemetry, no external servers.

> The interface of the tool itself (status bar, terminal and panel) is in Spanish. This guide explains every screen.

---

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 📈 | **Live limits bar** | `5h 38% · 7d 57% · Ctx 24%` with colour bars, minutes to reset and a 24 h budget |
| ⚙️ | **Auto mode** | Escalates saving by usage, pace (`!ritmo`) and a linear exhaustion forecast |
| 🛡️ | **Quality guard** | Detects sensitive tasks by keywords and asks Claude for full verification instead |
| 🗜️ | **Bash compression** | Collapses identical consecutive stdout lines (`[x40] line`) when it saves >256 chars and has no error markers |
| 🔁 | **Re-read & loop warnings** | SHA‑256 of files up to 2 MB warns when Claude re-reads unchanged content or repeats tool calls |
| ⏸️ | **Resume after interruptions** | `/saver save` notes + `/saver resume` action history; detects work cut off without a `Stop` event |
| 🗂️ | **Local versions (opt-in)** | Snapshots of edited files before/after `Edit`/`Write`, SHA‑256 verified extraction |
| 🔐 | **Encrypted export** | AES‑GCM archive of the saved versions to keep off-machine |
| 📤 | **Exports** | CSV, Excel and printable PDF from the web panel |
| 🧪 | **A/B benchmark** | Compare `turbo` vs `auto` on the same task with tokens, seconds and pass/fail |

---

## 🔄 How it works

<img src="docs/images/flow-en.png" alt="How Smart Saver works" width="100%">

```mermaid
flowchart LR
    A[Claude Code] -- status line JSON --> B(saver.py status)
    B --> C[(local.db<br/>SQLite)]
    A -->|"hooks: UserPromptSubmit<br/>PreToolUse · PostToolUse · Stop"| D(saver.py hook)
    D --> C
    C --> E{Level}
    E -->|"normal / eco / intensive / reserve"| F[Short guidance injected<br/>into Claude's context]
    E -->|"critical task"| G[Full verification,<br/>no trimming]
    C --> H["/saver · Terminal · Web panel"]
```

<img src="docs/images/modes-en.png" alt="Auto mode levels" width="100%">

| Mode | When to use it |
|---|---|
| `auto` *(default)* | Lets Smart Saver choose the level from your quota and pace |
| `eco` | Always short answers and lean exploration |
| `turbo` | Suspends output optimisations and repetition warnings — for critical work |
| `off` | Pauses logging and the bar in this directory |

---

## 📦 Installation

**Requirements:** Python 3.10+, Claude Code. On Windows: the `py` launcher and Git Bash as Claude Code's shell. WSL has its own installation.

### Windows

1. Download this repository (**Code → Download ZIP**) or the release ZIP, and **extract everything**.
2. Close Claude Code.
3. Double‑click **`SmartSaver/Instalar.cmd`**. No administrator rights needed.
4. Restart Claude Code, check `/hooks`, and run **`Diagnostico.cmd`** — every line should say `OK`.

### Linux / WSL / macOS

```bash
git clone https://github.com/jorgevb27/claude-smart-saver.git
cd claude-smart-saver/SmartSaver
python3 install.py
python3 doctor.py      # health check
```

> **Already have a custom status line?** The installer stops to protect it. To replace it (a backup is kept): `py -3 install.py --replace-bar`.
> **Upgrading from 1.0–3.0?** Run the old package's `Desinstalar.cmd` first; your history is kept.

**Optional** (Excel export and encryption):

```bash
python3 -m pip install -r SmartSaver/opcionales.txt
```

Settings live in `~/.claude` (or `CLAUDE_CONFIG_DIR`); the app is copied to `~/.claude/smart-saver/`.

---

## 🚀 Daily use

After installing you will see this under the prompt on every turn:

```text
5h 38% ███░░░░░░  7d 57% █████░░░░  Ctx 24% ██░░░░░░░
Saver · eco · 135 min · 24h ≤10.8 pp
```

`5h` session usage · `7d` weekly usage · `Ctx` context window · current level · minutes to session reset · **budget**: weekly percentage points you can spend in the next 24 h keeping a 10‑point reserve.

### `/saver` commands

| Command | Action |
|---|---|
| `/saver` or `/saver report` | Full report: limits, resets, models, tokens, daily activity |
| `/saver dashboard` | Terminal dashboard rendered inside the chat |
| `/saver auto` · `eco` · `turbo` · `off` | Change mode **for the current directory** |
| `/saver save "note"` | Save a checkpoint note (letters, numbers, spaces) |
| `/saver resume` | Show your last note and recent actions after a crash or power cut |
| `/saver panel` | Generate a static HTML report |

> 💡 `/saver` commands go through Claude and use a little quota. To check for free, run the script directly:
> ```powershell
> $s = "$HOME\.claude\smart-saver\saver.py"; py -3 $s report
> ```
> ```bash
> python3 ~/.claude/smart-saver/saver.py report
> ```

---

## 🖥️ Terminal monitor

Double‑click **`Terminal.cmd`**, choose your project folder, and get a live monitor (refreshes every 2 s, needs ≥ 58×29).
On Linux: `python3 ~/.claude/smart-saver/saver.py tui` from the project folder.

<div align="center"><img src="docs/images/terminal.png" alt="Terminal monitor" width="640"></div>

| Key | View |
|---|---|
| `1` | Summary — limits and daily tokens |
| `2` | History and benchmarks |
| `3` | Settings — `M` cycles mode, `J/K` move, `Space` toggles |
| `4` | Versions — `E` extracts a verified copy |
| `5` | Help · `Q` quit |

---

## 🌐 Web panel

Double‑click **`Panel.cmd`** and pick the folder where you start Claude Code. Linux/WSL: `python3 ~/.claude/smart-saver/saver.py web`.
The server listens **only on `127.0.0.1:8787`** behind a random secret URL (`SAVER_PORT` to change the port, `Ctrl+C` to stop). Don't share that URL.

| Summary | Settings |
|---|---|
| <img src="docs/images/panel-resumen.png" alt="Summary"> | <img src="docs/images/panel-config.png" alt="Settings"> |

| Usage history & exports | Mode comparison | Recover versions |
|---|---|---|
| <img src="docs/images/panel-consumo.png" alt="Usage"> | <img src="docs/images/panel-comparar.png" alt="Compare"> | <img src="docs/images/panel-recuperar.png" alt="Recover"> |

Tabs: **Resumen** (summary) · **Consumo** (usage, CSV/Excel/PDF) · **Comparar** (benchmarks) · **Recuperar** (recovery) · **Auditoría** (activity log) · **Configuración** (per-project switches). Desktop notifications at ≥ 90 % need browser permission and the panel open.

---

## 🧪 Measure the savings yourself

Smart Saver doesn't promise a magic number — it lets you **measure**:

```powershell
py -3 $s turbo          # 1. baseline mode, new session, wait for first bar update
py -3 $s bench start    # 2. start the trial
# 3. do a task + its tests in Claude Code
py -3 $s bench pass     # 4. or: bench fail
# 5. repeat with auto, same model, files and task, in a new session
```

Results appear in the panel's **Comparar** tab. Avoid parallel sessions and mode changes during a trial. Trials don't prove causality.

---

## 🗂️ Version backups and recovery

Off by default. Enable **"Guardar versiones locales…"** per project in Settings.

- Snapshots compatible files ≤ 1 MiB on `Edit`/`Write` (before & after), max 200 per project, 30‑day retention.
- Skips hidden folders, dependencies and sensitive-looking names; filters common secret patterns (no guarantee).
- **Recover**: panel → *Recuperar* → *Extraer*, or `py -3 $s versions` and `py -3 $s restore ID`. A SHA‑256‑verified `.txt` copy lands in `smart-saver/recuperados` — compare before using it.
- **Encrypt**: `py -3 $s encrypt` → AES‑GCM archive. `py -3 $s decrypt PATH` extracts it. No key, no recovery.

> ⚠️ Versions are stored in **unencrypted** local SQLite. It does not replace Git or real backups.

---

## ⚙️ Configuration

`~/.claude/smart-saver/config.json`:

```json
{"mode": "auto", "reserve": 10, "eco": 31, "intense": 71, "days": 30}
```

| Key | Meaning |
|---|---|
| `mode` | Default mode for new directories |
| `reserve` | Points kept in reserve (level `reserve` starts at `100 - reserve`) |
| `eco` / `intense` | Thresholds (%) — must satisfy `0 < eco < intense < 100 - reserve` |
| `days` | Days of history kept |

Per‑project switches (panel or terminal view 3): quality guard, forecast, Bash compression, local versions, loop detection, SHA‑256 cache, alerts.

---

## 🔒 Privacy and honest limits

- ✅ Metrics, notes, paths and samples stay **on your computer**. Project names are stored as short hashes.
- ✅ The web panel binds to localhost only and requires a secret token.
- ❌ It does **not** send WhatsApp/Telegram, change your model, manage permissions or guarantee full restore.
- ℹ️ Token totals are observed input/output increments, **not billing**. Savings are estimated as characters ÷ 4.
- ℹ️ The quality guard uses keywords and can miss. For critical work, use `turbo` and review the tests.
- ℹ️ `s/d` means "no data": missing, expired or older than 15 minutes.

---

## 🩺 Troubleshooting and uninstall

| Problem | Fix |
|---|---|
| Bar shows `Saver s/d` | Wait for the first reply of the session; check `/usage`; run `Diagnostico.cmd` |
| `VER` in diagnostics | A pending check — read the line, it says what to look at |
| Broken app files | `py -3 doctor.py --repair` restores 5 app files from the package (backs up changed ones) |
| Port 8787 busy | `SAVER_PORT=8790` |

**Uninstall:** `Desinstalar.cmd` (or `python3 install.py --uninstall`). It unlinks hooks, bar and skill, and **keeps your local data**. To erase history, delete `~/.claude/smart-saver` after saving what you need.

---

## ❓ FAQ

<details><summary><b>Does it reduce what I pay?</b></summary>
It helps Claude use fewer tokens per task so your plan's limits last longer. It does not change prices, and there is no fixed equivalence between saved tokens and quota.
</details>

<details><summary><b>Will Claude get worse?</b></summary>
Guidance keeps errors, tests and critical reviews. Sensitive tasks disable trimming. If you ever want zero intervention, use <code>/saver turbo</code> or <code>off</code>.
</details>

<details><summary><b>Does it work with multiple accounts?</b></summary>
Use one profile (<code>CLAUDE_CONFIG_DIR</code>) per account.
</details>

<details><summary><b>Can I run the tests?</b></summary>
<code>python3 test.py</code> and <code>python3 test3.py</code> use temporary profiles — never your real Claude account.
</details>

---

<div align="center">

Made with 💚 for the Claude Code community · If it helps you, leave a ⭐ · [MIT License](LICENSE)

</div>
