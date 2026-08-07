# RepoReflex Launch Playbook

No launch plan can guarantee stars. This playbook maximizes the probability of organic discovery by making the product promise easy to understand, easy to prove, and easy to try.

## Positioning

### One-line promise

> **Your repository learns from every agent session.** Turn a verified coding-agent fix into a tested, portable Agent Skill — no daemon, database, proxy, or extra model API.

### GitHub repository description

Use this exact description:

> Turn verified coding-agent fixes and corrections into tested, repository-local Agent Skills. Local-first, cross-agent, no extra model API.

### The problem sentence

> You corrected the agent, the task passed, the session ended — and next week another agent repeats the same mistake.

### The memorable mechanism

> Every correction becomes a regression case. Every solved workflow becomes a reflex.

## Repository setup before launch

- Repository: `rufushsu9987/repo-reflex`
- Visibility: public
- Default branch: `main`
- License: MIT
- Enable: Issues, Discussions, Releases, vulnerability reporting
- Disable initially: Wiki and Projects unless they have active content
- Pin the repository on the GitHub profile
- Publish `v0.1.0` with `repo-reflex.skill`, source ZIP, and `SHA256SUMS`

Recommended GitHub topics:

```text
agent-skills
ai-agent
coding-agents
codex
claude-code
cursor
gemini-cli
open-standard
context-engineering
self-improving-ai
local-first
developer-tools
prompt-engineering
devtools
python
```

## The 45-second demo

A short demo should prove one loop, not tour every file.

1. Show a small repository with a CI cache mistake.
2. Show the user correction and the successful test/check.
3. Type: `Capture this fix as a repo reflex.`
4. Show the four generated files.
5. Run `validate_reflex.py` and highlight the score plus zero blockers.
6. Start a fresh agent session and ask for the same CI edit.
7. Show the generated reflex being discovered and the previous mistake avoided.

End on the install command and tagline. Do not spend the demo explaining Agent Skills history.

Suggested terminal sequence:

```bash
npx skills add rufushsu9987/repo-reflex -g -y

# After a verified fix in the coding agent:
# "Capture this fix as a repo reflex."

python scripts/validate_reflex.py \
  .agents/skills/pnpm-ci-cache --json
```

## Launch assets

Prepare these before announcing:

- the hero already used by the README;
- one animated terminal demo under 60 seconds;
- one before/after code example;
- one architecture diagram;
- `v0.1.0` release notes;
- at least three good-first issues with narrow scopes;
- one complete generated example under `examples/`;
- a copy-paste install command that has been tested from a clean directory.

## Announcement copy

### Show HN title

> Show HN: RepoReflex – Turn a fixed coding-agent mistake into a tested SKILL.md

### Show HN body

> Coding agents often repeat mistakes because the useful part of a session disappears with the chat. I built RepoReflex, an open Agent Skill that turns a verified fix, user correction, diff, and successful checks into a small repository-local skill with positive/negative triggers and regression cases.
>
> It is intentionally not another memory database or background agent. The coding agent you already use does the semantic distillation; zero-dependency Python helpers collect and redact evidence, scaffold the files, validate them, and build a portable `.skill` archive. No network call or extra model API is required.
>
> The repository includes tests, a 100-point quality gate, secret redaction, examples, and installation through `npx skills` for Codex, Claude Code, Cursor, Gemini CLI, OpenCode, and other compatible clients.
>
> I would especially value feedback on the create-vs-skip rubric and the trigger eval format.

### X / Threads post

> I kept correcting coding agents, only to watch the same mistake return in a new session.
>
> So I built **RepoReflex**: turn a verified fix into a tested, repository-local Agent Skill.
>
> ✓ diff + test evidence
> ✓ secrets redacted
> ✓ positive / negative triggers
> ✓ regression cases
> ✓ no daemon, DB, proxy, or extra model API
>
> “Every correction becomes a regression case. Every solved workflow becomes a reflex.”

### LinkedIn post

> AI coding agents are improving quickly, but team knowledge still disappears at session boundaries. A successful fix is usually trapped in a chat transcript rather than captured as a reviewable engineering artifact.
>
> I built RepoReflex to turn verified fixes and user corrections into portable Agent Skills stored with the repository. It uses observable evidence, rejects weak or one-off lessons, records activation and regression cases, and validates the result before reuse. The implementation is local-first and requires no additional model API or memory service.
>
> The most important design decision was allowing “skip” to be a first-class outcome. An agent that learns every incidental detail accumulates noise; an agent that preserves only repeatable, verified procedure can compound real engineering judgment.

### Traditional Chinese post

> 我常常修正 Codex／Claude Code，結果下一個 Session 又犯同樣的錯。
>
> 所以我做了 **RepoReflex**：把一次已驗證的修正，自動整理成跟著 Repository 走的 Agent Skill。
>
> ✓ 使用 diff、測試與使用者糾正作為證據
> ✓ 自動遮蔽 Token／Private Key
> ✓ Positive／Negative Trigger Cases
> ✓ 每次失敗都新增 Regression Case
> ✓ 不需要常駐服務、資料庫或額外模型 API
>
> 「每次糾正都成為 Regression Case；每個解決流程都成為 Reflex。」

## Distribution sequence

### Phase 1: prove utility

- Publish the release and demo together.
- Ask five developers who actively use different coding agents to run one real capture.
- Fix installation, activation, or documentation friction immediately.
- Turn every repeated question into a README or example improvement.

### Phase 2: enter existing discovery surfaces

Submit the repository where maintainers already look for Agent Skills:

- Agent Skills directories and community showcases;
- curated awesome-agent-skills repositories;
- relevant Codex, Claude Code, Cursor, Gemini CLI, and OpenCode communities;
- Hacker News Show HN;
- developer newsletters focused on agents, context engineering, and DevTools.

Lead with the concrete workflow and demo. Do not lead with “please star.”

### Phase 3: publish evidence, not feature lists

Create small follow-up posts around real patterns:

- “A pnpm cache correction became a reusable reflex in four files.”
- “Why a 503 incident should not become agent memory.”
- “Tests vs. AGENTS.md vs. Agent Skill: where should a lesson live?”
- “What we redact before an agent lesson enters Git.”
- “Before/after: a new session avoids the same Terraform credential mistake.”

Each post should link to a reproducible example, not only the repository homepage.

## First issues to open

1. **Good first issue: Add a complete Kubernetes rollout reflex example**
2. **Good first issue: Support Gradle verification command detection variants**
3. **Good first issue: Improve authenticated connection-string redaction fixtures**
4. **Help wanted: Design a model-neutral trigger eval runner**
5. **Discussion: What should never be learned as an Agent Skill?**

Public issues make the project look alive only when they are genuine and maintained. Avoid manufacturing dozens of empty roadmap tickets.

## Star-conversion checklist

A visitor should understand these within ten seconds:

- what problem the project solves;
- the exact install command;
- one sentence they can say to activate it;
- the files it creates;
- why it is smaller than a memory framework;
- whether it sends data anywhere;
- proof that tests and validation exist.

The current README is structured around that path.

## Metrics that matter

Track weekly rather than obsessing over hourly star counts:

- README unique visitors and traffic sources;
- install-command success reports;
- number of users who captured a real reflex;
- issues opened after actual use;
- stars-to-unique-visitor ratio;
- forks that add concrete examples;
- repeat contributors;
- activation false positives and false negatives;
- validation failures by category.

The best north-star metric is **verified reflexes created in real repositories**, even though GitHub cannot measure it automatically without telemetry. Keep the project telemetry-free and collect voluntary reports through Discussions.

## What not to do

- Do not buy, trade, or automate stars.
- Do not spam unrelated repositories or communities.
- Do not claim cross-agent compatibility that has not been smoke-tested.
- Do not publish a fake benchmark or an unverifiable “agent improves X%” number.
- Do not add a hosted service merely to collect usage metrics.
- Do not over-expand into a marketplace, memory database, or full agent framework before the capture loop proves useful.

Trust converts better than hype for developer infrastructure.
