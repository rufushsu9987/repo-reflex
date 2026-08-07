# RepoReflex Landscape and Design Boundary

Last reviewed: 2026-08-07.

RepoReflex is not presented as the first project that learns from agent sessions. The area already includes transcript-driven skill editing, persistent agent memory, benchmark-driven skill evolution, and background evolution services. RepoReflex deliberately occupies a narrower boundary: **turn observable, verified repository evidence into the smallest reviewable Agent Skill without requiring transcript retention, a daemon, a database, or another model API.**

## Related approaches

| Project or approach | Primary focus | RepoReflex boundary |
| --- | --- | --- |
| [`mitsuhiko/agent-stuff` — `improve-skill`](https://github.com/mitsuhiko/agent-stuff/tree/main/skills/improve-skill) | Analyze a session transcript to improve or create a skill. | Works without preserving or exporting a full transcript; starts from user correction, repository state, diff, errors, and successful checks. Adds deterministic redaction, create/improve/route/skip triage, trigger regressions, scoring, and packaging. |
| [`sentient-agi/EvoSkill`](https://github.com/sentient-agi/EvoSkill) | Evolve skills and prompts through benchmark iterations, agent runs, model providers, held-out evaluation, and frontier selection. | Handles the lightweight post-task capture loop. The host coding agent performs semantic distillation once; local helpers produce and gate ordinary files. |
| [`AMAP-ML/SkillClaw`](https://github.com/AMAP-ML/SkillClaw) | Continuously evolve skills from intercepted sessions through a local proxy and optional evolution service. | Does not intercept requests, run a background process, or maintain shared session storage. Capture is explicit and reviewable. |
| [`jayzeng/agentmemory`](https://github.com/jayzeng/agentmemory) and Markdown memory systems | Preserve facts, decisions, daily logs, and project context between sessions. | Preserves bounded procedures only when they have triggers, anti-triggers, safety rules, and observable verification. It is not a general memory layer. |
| Manual `SKILL.md` authoring | Maximum control with no runtime dependency. | Keeps that portability while reducing repetitive evidence gathering, templating, regression-case authoring, and release validation. |

## Why observable evidence instead of hidden reasoning

A durable engineering artifact should be reviewable by another person. RepoReflex therefore uses:

- explicit user corrections and requirements;
- changed file names and bounded diff excerpts;
- exact error symptoms;
- commands that failed or succeeded;
- tests, builds, policies, and runtime checks actually observed;
- repository constraints and overlapping skills.

Private chain-of-thought, unavailable context, and invented causal stories are outside the contract. The generated reflex can state an assumption, but it cannot silently promote an assumption into a fact.

## Why `route` and `skip` are first-class outcomes

Not every correction should become a skill:

- a simple invariant is usually stronger as a test or policy rule;
- a stable repository convention may belong in `AGENTS.md` or project documentation;
- an incident timeline may belong in a runbook or postmortem;
- a one-off preference may not deserve durable repository state;
- an unverified hypothesis should remain an investigation note.

A system that always writes memory will accumulate noise and contradictory instructions. RepoReflex treats refusal as a quality feature.

## Competitive advantage to preserve

Future features should strengthen the explicit capture loop rather than turn RepoReflex into another agent platform:

1. no required network call or external model API;
2. no daemon, proxy, database, or opaque memory index;
3. no full-transcript retention requirement;
4. evidence, trigger behavior, and verification remain ordinary reviewable files;
5. every automated edit remains bounded and safe to reject in Git;
6. benchmarks may be added, but the core must stay useful without one.
