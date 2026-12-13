<div align="center">

<img src="images/hero-zh.png" alt="Smart Saver 4.0 — 節省 Claude Code 配額，品質不打折" width="100%">

[English](../README.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · **繁體中文**

![版本](https://img.shields.io/badge/版本-4.0-66e3c3?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-D97757?style=for-the-badge)
![本機](https://img.shields.io/badge/資料-100%25%20本機-102b3e?style=for-the-badge)
![平台](https://img.shields.io/badge/Windows%20·%20Linux%20·%20WSL-支援-0b1e2c?style=for-the-badge)
![授權](https://img.shields.io/badge/授權-MIT-green?style=for-the-badge)

### 即時掌握額度，有意識地使用 tokens，在關鍵處保持品質。

</div>

---

## 目錄

1. [Smart Saver 是什麼？](#-smart-saver-是什麼)
2. [功能](#-功能)
3. [運作方式](#-運作方式)
4. [安裝](#-安裝)
5. [日常使用](#-日常使用)
6. [終端機監控](#-終端機監控)
7. [網頁面板](#-網頁面板)
8. [親自量測節省效果](#-親自量測節省效果)
9. [版本備份與復原](#-版本備份與復原)
10. [設定](#-設定)
11. [隱私與誠實的限制](#-隱私與誠實的限制)
12. [疑難排解與解除安裝](#-疑難排解與解除安裝)
13. [常見問題](#-常見問題)

---

## 💡 Smart Saver 是什麼？

**Smart Saver** 是一套為 **Claude Code** 打造的 skill 與 hooks，會即時監看你的 **5 小時工作階段**與 **7 天每週**額度，並溫和地調整 Claude 的工作方式，讓配額用得更久 —— 但在關鍵任務上絕不偷工減料。

- 📊 **狀態列**在每次對話時顯示配額、上下文與當日預算。
- 🤖 **自動模式**會隨用量上升依序切換 `normal → eco → 加強 → 保留`。
- 🛡️ **品質保護**：訊息若涉及驗證、付款、遷移、資安或正式環境，會停用所有精簡。
- 🖥️ **終端機監控**與**私人網頁面板**，提供歷史、匯出與復原。
- 🔒 **所有資料都留在你的電腦上。** 無遙測、無外部伺服器。

> 工具本身的介面（狀態列、終端機與面板）為西班牙文。本指南會說明每個畫面。

---

## ✨ 功能

| | 功能 | 說明 |
|---|---|---|
| 📈 | **即時額度狀態列** | `5h 38% · 7d 57% · Ctx 24%`，含彩色進度條、重置倒數與 24 小時預算 |
| ⚙️ | **自動模式** | 依用量、速度（`!ritmo`）與線性耗盡預測提升節省等級 |
| 🛡️ | **品質保護** | 以關鍵字偵測敏感任務，改為要求 Claude 完整驗證 |
| 🗜️ | **Bash 輸出壓縮** | 合併連續重複的輸出行（`[x40] 行`），僅在省下 >256 字元且無錯誤訊息時套用 |
| 🔁 | **重複讀取與迴圈提醒** | 以 SHA‑256 比對 2 MB 以下的檔案，提醒 Claude 重複讀取未變更內容或重複呼叫工具 |
| ⏸️ | **中斷後繼續** | `/saver save` 記錄筆記、`/saver resume` 查看動作歷史；可偵測沒有 `Stop` 事件的中斷工作 |
| 🗂️ | **本機版本（選用）** | 在 `Edit`/`Write` 前後保存檔案快照，以 SHA‑256 驗證後擷取 |
| 🔐 | **加密匯出** | 將已保存版本匯出為 AES‑GCM 檔案，可存放於電腦之外 |
| 📤 | **匯出** | 從面板匯出 CSV、Excel 與可列印 PDF |
| 🧪 | **A/B 測試** | 在相同任務上比較 `turbo` 與 `auto`：tokens、秒數與通過／失敗 |

---

## 🔄 運作方式

<img src="images/flow-zh.png" alt="Smart Saver 運作流程" width="100%">

```mermaid
flowchart LR
    A[Claude Code] -- 狀態列 JSON --> B(saver.py status)
    B --> C[(local.db<br/>SQLite)]
    A -->|"hooks: UserPromptSubmit<br/>PreToolUse · PostToolUse · Stop"| D(saver.py hook)
    D --> C
    C --> E{等級}
    E -->|"normal / eco / 加強 / 保留"| F[注入簡短指引<br/>至 Claude 的上下文]
    E -->|"關鍵任務"| G[完整驗證<br/>不精簡]
    C --> H["/saver · 終端機 · 網頁面板"]
```

<img src="images/modes-zh.png" alt="自動模式等級" width="100%">

| 模式 | 適用時機 |
|---|---|
| `auto` *（預設）* | 由 Smart Saver 依你的配額與速度選擇等級 |
| `eco` | 永遠精簡回覆、精簡探索 |
| `turbo` | 暫停輸出最佳化與重複提醒 —— 適合關鍵工作 |
| `off` | 暫停此目錄的紀錄與狀態列 |

---

## 📦 安裝

**需求：** Python 3.10 以上與 Claude Code。Windows 需要 `py` 啟動器，並以 Git Bash 作為 Claude Code 的 shell。WSL 需另外安裝。

### Windows

1. 下載此儲存庫（**Code → Download ZIP**）或 Release 的 ZIP，並**全部解壓縮**。
2. 關閉 Claude Code。
3. 雙擊 **`SmartSaver/Instalar.cmd`**（安裝），不需要系統管理員權限。
4. 重新啟動 Claude Code，檢查 `/hooks`，並執行 **`Diagnostico.cmd`**（診斷）—— 每一行都應顯示 `OK`。

### Linux / WSL / macOS

```bash
git clone https://github.com/jorgevb27/claude-smart-saver.git
cd claude-smart-saver/SmartSaver
python3 install.py
python3 doctor.py      # 健康檢查
```

> **已經有自訂狀態列？** 安裝程式會停止以保護它。若要取代（會保留備份）：`py -3 install.py --replace-bar`。
> **從 1.0–3.0 升級？** 請先執行舊版套件的 `Desinstalar.cmd`（解除安裝），歷史資料會保留。

**選用**（Excel 匯出與加密）：

```bash
python3 -m pip install -r SmartSaver/opcionales.txt
```

設定存放於 `~/.claude`（或 `CLAUDE_CONFIG_DIR`），程式會複製到 `~/.claude/smart-saver/`。

---

## 🚀 日常使用

安裝後，每次對話時提示列下方都會顯示：

```text
5h 38% ███░░░░░░  7d 57% █████░░░░  Ctx 24% ██░░░░░░░
Saver · eco · 135 min · 24h ≤10.8 pp
```

`5h` 工作階段用量 · `7d` 每週用量 · `Ctx` 上下文視窗 · 目前等級 · 距工作階段重置的分鐘數 · **預算**：在保留 10 個百分點的前提下，未來 24 小時可使用的每週百分點。

### `/saver` 指令

| 指令 | 動作 |
|---|---|
| `/saver` 或 `/saver report` | 完整報告：額度、重置時間、模型、tokens 與每日活動 |
| `/saver dashboard` | 在對話中顯示終端機儀表板 |
| `/saver auto` · `eco` · `turbo` · `off` | 變更**目前目錄**的模式 |
| `/saver save "筆記"` | 儲存檢查點筆記（僅限字母、數字與空格） |
| `/saver resume` | 在停電或關閉後顯示最後的筆記與近期動作 |
| `/saver panel` | 產生靜態 HTML 報告 |

> 💡 `/saver` 指令會經過 Claude，因此會消耗少量配額。若要免費查詢，請直接執行腳本：
> ```powershell
> $s = "$HOME\.claude\smart-saver\saver.py"; py -3 $s report
> ```
> ```bash
> python3 ~/.claude/smart-saver/saver.py report
> ```

---

## 🖥️ 終端機監控

雙擊 **`Terminal.cmd`**，選擇專案資料夾，即可開啟即時監控（每 2 秒更新，視窗需 ≥ 58×29）。
Linux：在專案資料夾中執行 `python3 ~/.claude/smart-saver/saver.py tui`。

<div align="center"><img src="images/terminal.png" alt="終端機監控" width="640"></div>

| 按鍵 | 畫面 |
|---|---|
| `1` | 摘要 —— 額度與每日 tokens |
| `2` | 歷史與測試 |
| `3` | 設定 —— `M` 切換模式、`J/K` 移動、`空白鍵` 開關 |
| `4` | 備份 —— `E` 擷取已驗證的副本 |
| `5` | 說明 · `Q` 離開 |

---

## 🌐 網頁面板

雙擊 **`Panel.cmd`**，選擇你啟動 Claude Code 的資料夾。Linux/WSL：`python3 ~/.claude/smart-saver/saver.py web`。
伺服器**只監聽 `127.0.0.1:8787`**，並使用隨機的私密網址（以 `SAVER_PORT` 變更連接埠，`Ctrl+C` 停止）。請勿分享此網址。

| 摘要 | 設定 |
|---|---|
| <img src="images/panel-resumen.png" alt="摘要"> | <img src="images/panel-config.png" alt="設定"> |

| 用量與匯出 | 模式比較 | 復原版本 |
|---|---|---|
| <img src="images/panel-consumo.png" alt="用量"> | <img src="images/panel-comparar.png" alt="比較"> | <img src="images/panel-recuperar.png" alt="復原"> |

分頁：**Resumen**（摘要）· **Consumo**（用量，CSV/Excel/PDF）· **Comparar**（比較）· **Recuperar**（復原）· **Auditoría**（稽核）· **Configuración**（各專案開關）。用量 ≥ 90 % 時的桌面通知需要瀏覽器授權且面板保持開啟。

---

## 🧪 親自量測節省效果

Smart Saver 不承諾神奇數字 —— 而是讓你**自己量測**：

```powershell
py -3 $s turbo          # 1. 基準模式，開新工作階段，等待狀態列第一次更新
py -3 $s bench start    # 2. 開始測試
# 3. 在 Claude Code 中完成一項任務與其測試
py -3 $s bench pass     # 4. 或：bench fail
# 5. 以 auto 在新的工作階段重複，使用相同模型、檔案與任務
```

結果會顯示在面板的 **Comparar** 分頁。測試期間請避免同時開多個工作階段或切換模式。測試結果不代表因果關係。

---

## 🗂️ 版本備份與復原

預設關閉。請在設定中依專案啟用 **「Guardar versiones locales…」**（保存本機版本）。

- 在 `Edit`/`Write` 前後保存 ≤ 1 MiB 的相容檔案，每個專案最多 200 筆，保留 30 天。
- 略過隱藏資料夾、相依套件與敏感名稱；過濾常見的機密模式（不保證完全）。
- **復原**：面板 → *Recuperar* → *Extraer*，或 `py -3 $s versions` 與 `py -3 $s restore ID`。經 SHA‑256 驗證的 `.txt` 副本會寫入 `smart-saver/recuperados`，使用前請先比對。
- **加密**：`py -3 $s encrypt` → AES‑GCM 檔案。`py -3 $s decrypt 路徑` 可解出。沒有金鑰就無法復原。

> ⚠️ 版本保存在**未加密**的本機 SQLite 中，無法取代 Git 或正式備份。

---

## ⚙️ 設定

`~/.claude/smart-saver/config.json`：

```json
{"mode": "auto", "reserve": 10, "eco": 31, "intense": 71, "days": 30}
```

| 鍵 | 意義 |
|---|---|
| `mode` | 新目錄的預設模式 |
| `reserve` | 保留點數（`保留` 等級從 `100 - reserve` 開始） |
| `eco` / `intense` | 門檻（%）—— 必須符合 `0 < eco < intense < 100 - reserve` |
| `days` | 歷史資料保留天數 |

各專案開關（面板或終端機第 3 頁）：品質保護、預測、Bash 壓縮、本機版本、迴圈偵測、SHA‑256 快取與提醒。

---

## 🔒 隱私與誠實的限制

- ✅ 指標、筆記、路徑與樣本都**留在你的電腦上**。專案以短雜湊值儲存。
- ✅ 網頁面板僅監聽 localhost，並需要私密權杖。
- ❌ **不會**傳送 WhatsApp/Telegram、不會更換模型、不管理權限，也不保證完整復原。
- ℹ️ tokens 總數是觀察到的輸入／輸出增量，**不是帳單**。節省量以字元數 ÷ 4 估算。
- ℹ️ 品質保護依賴關鍵字，可能會漏判。關鍵任務請使用 `turbo` 並檢查測試。
- ℹ️ `s/d` 表示「無資料」：缺少、過期或超過 15 分鐘。

---

## 🩺 疑難排解與解除安裝

| 問題 | 解決方式 |
|---|---|
| 狀態列顯示 `Saver s/d` | 等待工作階段的第一個回覆；檢查 `/usage`；執行 `Diagnostico.cmd` |
| 診斷出現 `VER` | 待確認項目 —— 該行會說明要檢查什麼 |
| 程式檔案損壞 | `py -3 doctor.py --repair` 會從套件還原 5 個程式檔（並備份已變更的檔案） |
| 連接埠 8787 被占用 | `SAVER_PORT=8790` |

**解除安裝：** `Desinstalar.cmd`（或 `python3 install.py --uninstall`）。會移除 hooks、狀態列與 skill，並**保留你的本機資料**。若要清除歷史，請在保存所需資料後刪除 `~/.claude/smart-saver`。

---

## ❓ 常見問題

<details><summary><b>會降低我的費用嗎？</b></summary>
它幫助 Claude 在每項任務中使用更少 tokens，讓方案額度更耐用。它不會改變價格，節省的 tokens 與配額之間也沒有固定換算。
</details>

<details><summary><b>Claude 的表現會變差嗎？</b></summary>
指引會保留錯誤訊息、測試與關鍵審查。敏感任務會停用精簡。若希望完全不介入，請使用 <code>/saver turbo</code> 或 <code>off</code>。
</details>

<details><summary><b>支援多個帳號嗎？</b></summary>
請為每個帳號使用一個設定檔（<code>CLAUDE_CONFIG_DIR</code>）。
</details>

<details><summary><b>可以執行測試嗎？</b></summary>
<code>python3 test.py</code> 與 <code>python3 test3.py</code> 使用暫時設定檔 —— 絕不會動到你真正的 Claude 帳號。
</details>

---

<div align="center">

用 💚 為 Claude Code 社群打造 · 如果對你有幫助，請給個 ⭐ · [MIT 授權](../LICENSE)

</div>
