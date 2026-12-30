<div align="center">
  <img src="docs/hero.svg" alt="RepoReflex — 讓 Repository 從每次 Agent Session 中學習" width="100%" />

# RepoReflex

**讓你的 Repository 從每次 Agent Session 中學習。**

把得來不易的修正、使用者糾正與已驗證流程，轉成小型、可測試、可版本控制的 Agent Skill；不需要常駐服務、資料庫、Proxy 或額外模型 API。

[English](README.md) · [設計說明](docs/DESIGN.md) · [市場定位](docs/LANDSCAPE.md) · [發布與成長策略](docs/LAUNCH-PLAYBOOK.md)
</div>

---

## 核心結論

聊天紀錄不是可靠的工程知識載體。RepoReflex 會把目前工作階段中**可觀察且已驗證的結果**，整理成跟著程式碼一起維護的 Agent Skill：

```text
成功修正
  ↓
最小必要證據
  ↓
建立／更新／改存其他文件／略過
  ↓
SKILL.md + 驗證方式 + Trigger Evals
  ↓
本機驗證與 Git 版本控制
```

> **每次糾正都成為 Regression Case；每個解決流程都成為 Reflex。**

## 快速安裝

```bash
npx skills add rufushsu9987/repo-reflex -g -y
```

完成一個任務後，直接對 Codex、Claude Code、Cursor、Gemini CLI、OpenCode 或其他相容 Agent 說：

```text
把這次修正記錄成 repo reflex。
```

也可以說：

```text
學會這件事。
把這個流程變成可重複使用的 Skill。
把這次經驗留給下一個 Agent。
更新既有 reflex，避免同一個錯誤再發生。
```

RepoReflex 會：

1. 蒐集目前 Repository 與工作階段中的可驗證證據；
2. 判斷是否值得建立 Skill，而不是把每件小事都寫進記憶；
3. 遮蔽 Token、密碼、Private Key 與敏感設定；
4. 建立或更新最小可用的 Agent Skill；
5. 加入正向、負向與 Regression Trigger Cases；
6. 執行規格、安全性與品質驗證。

## 安裝後 Script 的位置

`npx skills add ... -g` 會把完整的 Skill 目錄（包含 `scripts/`）安裝到各 Agent 的全域 Skills 目錄，不會在您的專案 Repository 根目錄建立 `scripts/`。因此輔助 Script 必須從已安裝的 Skill 目錄執行：

```text
<agent-global-skills-dir>/repo-reflex/
├── SKILL.md
├── scripts/
│   ├── collect_evidence.py
│   ├── redact.py
│   ├── scaffold_reflex.py
│   ├── validate_reflex.py
│   └── package_skill.py
├── references/
└── assets/
```

各 Agent 常見的全域安裝位置（實際路徑可能隨 Agent 與 CLI 版本不同）：

| Agent | 全域 Skill 目錄 |
| --- | --- |
| Claude Code | `~/.claude/skills/repo-reflex/` |
| Codex | `~/.codex/skills/repo-reflex/` (or `~/.agents/skills/repo-reflex/`) |
| Cursor | `~/.cursor/skills/repo-reflex/` |
| Gemini CLI | `~/.gemini/skills/repo-reflex/` |
| OpenCode | `~/.config/opencode/skills/repo-reflex/` (or `~/.opencode/skills/repo-reflex/`) |
| Kiro | `~/.kiro/skills/repo-reflex/` |
| Portable Agent Skills layout | `~/.agents/skills/repo-reflex/` |

如果不確定安裝位置，可以尋找包含 `repo-reflex/SKILL.md` 的目錄：

```bash
SKILL_DIR="$(dirname "$(find "$HOME" -maxdepth 5 -path '*/repo-reflex/SKILL.md' -print -quit 2>/dev/null)")"
echo "$SKILL_DIR"
```

接著以已安裝的 Skill 目錄呼叫 Script，而不是專案相對路徑 `scripts/`：

```bash
python "$SKILL_DIR/scripts/collect_evidence.py" --repo . --include-diff \
  --output .repo-reflex/evidence.json
python "$SKILL_DIR/scripts/validate_reflex.py" \
  .agents/skills/<reflex-name> --strict

# Claude Code 全域安裝範例：
python ~/.claude/skills/repo-reflex/scripts/validate_reflex.py \
  .agents/skills/<reflex-name> --strict
```

專案層級安裝（`npx skills add ... -y`）則會放在專案內的 Agent 專屬目錄，例如 `.claude/skills/repo-reflex/` 或 `.agents/skills/repo-reflex/`。本文件下方的 `python scripts/...` 範例假設您在這個專案的原始碼 Clone 目錄中；若使用全域安裝，請改用以 `$SKILL_DIR/scripts/` 開頭的路徑。

## 產出內容

預設會建立在 Repository 內：

```text
.agents/skills/terraform-workload-identity/
├── SKILL.md
├── references/
│   ├── evidence.md
│   └── verification.md
└── assets/
    └── evals.json
```

這些檔案具備以下特性：

- **可攜性**：遵循 Agent Skills 開放格式；
- **可審查性**：所有規則、假設與驗證方式都能透過 Git diff 檢查；
- **選擇性學習**：一次性事件與未驗證猜測會被拒絕；
- **可測試性**：包含正向、負向及 Regression 情境；
- **Local-first**：輔助 Script 不連網、不需額外 API Key；
- **Context-efficient**：主 `SKILL.md` 保持精簡，細節按需載入。

## 與其他做法比較

| 方案 | 持久化 | 可用 Git 審查 | 跨 Agent | 額外服務/API | 保存可驗證流程 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 聊天紀錄 | 部分 | 否 | 否 | 否 | 非結構化 |
| Vector／SQLite Memory | 是 | 通常否 | 依框架 | 常需要 | 偏向事實記憶 |
| 手寫 `SKILL.md` | 是 | 是 | 是 | 否 | 是，但耗時 |
| 大型 Self-improvement Framework | 是 | 部分 | 不一定 | 常需要 | 是 |
| **RepoReflex** | **是** | **是** | **是** | **不需要** | **是，且有驗證** |

### 與 Transcript-to-Skill 工具的差異

既有工具可以直接分析完整 Session Transcript，這在可安全保存完整對話時很實用。RepoReflex 採用不同的信任邊界：

- 不要求保留或匯出完整 Transcript，也不使用隱藏推理；
- 所有結論需對應到可審查的 diff、錯誤、指令、測試或明確標示的假設；
- 簡單規則可以改存 Test、Policy、Runbook 或 `AGENTS.md`，而不是一律建立 Skill；
- 每個 Reflex 都包含 Anti-trigger、Regression Case、驗證證據與 deterministic quality gate。

相關專案與差異詳見 [市場定位與設計邊界](docs/LANDSCAPE.md)。

## 可選的本機工具

核心 Skill 可以直接由 Agent 依照 Markdown 執行；Python 3.10+ 可使用零相依輔助工具。以下指令在原始碼 Clone 目錄執行；全域安裝後請改用 `"$SKILL_DIR/scripts/..."`（見[安裝後 Script 的位置](#安裝後-script-的位置)）：

```bash
# 蒐集並遮蔽目前 Git Repository 的證據
python scripts/collect_evidence.py --repo . --include-diff \
  --output .repo-reflex/evidence.json

# 建立 Reflex 骨架
python scripts/scaffold_reflex.py --repo . \
  --name kubernetes-rollout-diagnosis \
  --description "Diagnose stalled Kubernetes rollouts. Use when a Deployment rollout stalls or times out."

# 驗證與評分
python scripts/validate_reflex.py \
  .agents/skills/kubernetes-rollout-diagnosis --json

# 建立可上傳的 .skill 壓縮檔
python scripts/package_skill.py --source . \
  --output dist/repo-reflex.skill
```

## 安全與隱私

RepoReflex 的預設行為：

- 不含 Telemetry；
- Script 不會發出網路請求；
- 不需要外部 LLM 或 API Key；
- 略過常見 Credential Files；
- 遮蔽 Token、Private Key、含帳密 URL 與敏感環境變數；
- 不保存私人聊天全文或隱藏推理；
- 將降低 Authentication、TLS、測試、掃描或 Policy 的做法視為高風險。

自動遮蔽只能作為 Defense-in-depth，提交前仍應人工檢查。詳見 [SECURITY.md](SECURITY.md)。

## 開發與驗證

```bash
git clone https://github.com/rufushsu9987/repo-reflex.git
cd repo-reflex

make test
make validate
make package
```

專案只使用 Python Standard Library。

## License

MIT © 2026 Rufus Hsu
