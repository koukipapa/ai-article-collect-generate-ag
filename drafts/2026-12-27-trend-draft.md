# GitHub Copilot trend brief — 2026-12-27

## Source limitations

- **Evidence set:** GitHub Blog primaries [S1][S3][S5][S6][S7] only for this brief; OpenAI primaries [S9]–[S16] and context-only Ars [S17]–[S24] are **out of scope** here.
- **Vendor concentration:** All cited primaries are **GitHub (Microsoft)** first-party posts; **no independent third-party replication** of benchmark or offline-eval numbers is claimed in this draft.
- **Collection date:** Articles were published **2026-12-15 through 2026-12-22** (per trusted JSON); none are dated 2026-12-27.

## Lead

**Official facts:** GitHub Blog published **separate** posts in mid-December 2026 on in-house analytics agent Qubot [S1], employee Copilot Skills [S3], an Evals how-to [S6], Copilot Fusion FAQ from Copilot Day [S5], and Fusion **estimated** energy per attempt on Terminal-Bench 4.1 [S7].

**Editorial synthesis:** These posts **do not**, in the cited text, describe one integrated customer product roadmap or a unified "agent stack."

---

## In-house analytics agent (Qubot) — [S1]

**Key quote:** “This is our first step toward a self-improving agent.” [S1]

**Official bullets:**

- **Qubot** is GitHub’s Copilot-powered **in-house** analytics agent for the data warehouse [S1].
- Two automated **learning loops between requests**: (1) nightly automation building a searchable query-history library; (2) weekly automation on session logs opening PRs to improve skills, agent instructions, and data catalog [S1].
- Artifacts must be actionable, generalizable, and non-obvious; otherwise treated as noise [S1].
- Offline eval: with the query library enabled, **hard** question accuracy rose by **about 20 percentage points**, with **no meaningful increase** in response time (easy/medium/hard suite; baseline = library disabled) [S1].
- **Editorial note:** The post describes libraries, session logs, and repository PRs—not base-model weight retraining ([S1] does not discuss fine-tuning).

[S1] https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/

---

## Copilot skills (employee practices) — [S3]

**Key quote:** “Five GitHub employees share how they work, what they automate, and how you can build a skill of your own.” [S3]

**Official bullets:**

- **Skill** = folder including `SKILL.md` instructing Copilot when/how to run tasks; shareable via PR [S3].
- Employee examples (e.g. Laura locating/displaying docs for review, contract checks, captions, follow-up drafts, SLO comparisons); separate **sort-docs** tutorial (path-based doc sorting) [S3].
- Paths: personal `~/.copilot/skills/`; project-shared `.github/skills/`; team bundle via a private repo with `skills/<name>/` copied into personal folders [S3].

[S3] https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/

---

## Evals guide — [S6]

**Key quote:** “This step-by-step guide will help you make and improve the skills you use every day.” [S6]

**Official bullets:**

- **Evals** verify skills on repeated tasks via Copilot Evals (chat/Canvas): job definition → skill → eval → improve → rerun → optional model comparison [S6].
- Runs consume **Copilot AI credits**; default requires approval before execution [S6].

[S6] https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/

---

## Copilot Fusion routing (Copilot Day FAQ) — [S5]

**Key quote:** FAQ summarizing top Copilot Day questions [S5].

**Official bullets — how Fusion picks a model [S5]:**

- Per request: task needs (reasoning, codegen, debugging, tool use), **effort** level quality bar, real-time model health/availability [S5].
- Execution patterns: **Single** (most requests); **Cascade** (draft + judge/escalate); **Critique** (draft + parallel reviewers; reviser does not edit reviewers’ output) [S5].
- Model pool = plan + org policy allowlist [S5].
- Snippet topics also include **tuning code reviews**, automations, and **cost predictability** (details in FAQ body, not in RSS snippet alone) [S5].

[S5] https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/

---

## Fusion energy (Terminal-Bench 4.1) — [S7]

**Official bullets (benchmark conditions):**

| Field | Value [S7] |
|--------|------------|
| Benchmark | Terminal-Bench 4.1 |
| Attempt design | 66 tasks × 5 runs = **330 attempts** per configuration; averages **include failures** |
| Leaderboard snapshot | **2026-11-19, 2026** |
| Energy metric | **Estimated** Wh/attempt from token use + facility **PUE**; **not** datacenter telemetry |
| Closed models | Matched to open-weight references for modeling |
| Scope | Coding-agent benchmark tasks; not everyday laptop power draw |

**Official bullets (results, estimated):**

- Copilot Fusion Max: **235/330 (71.2%)**, **$6.02**/attempt avg, **471 Wh**/attempt [S7].
- Runner-up **at snapshot (2026-11-19)** Claude Code Opus 5.5 Max: **217/330 (65.8%)**, **$14.30**, **800 Wh**/attempt [S7].
- **~41%** less energy per attempt vs runner-up (point estimate); **36%–46%** range with Monte Carlo on token-weight/PUE uncertainty (runner-up held at 800 Wh) [S7].
- Best open-weight cited: Kimi K3.1 Pro **197/330 (59.7%)**, **258 Wh**/attempt, **$3.29** [S7].
- Summary-call log coverage may differ across sources [S7].

[S7] https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/

---

## Sources

| id | title | published (RFC/RSS) | url |
|----|-------|---------------------|-----|
| S1 | What if your data analytics agent can learn in between requests? | Tue, 22 Dec 2026 16:00:00 +0000 | https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/ |
| S3 | These are the Copilot skills GitHub employees use every day | Mon, 21 Dec 2026 16:00:00 +0000 | https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/ |
| S5 | How GitHub Copilot Fusion picks a model… | Thu, 17 Dec 2026 23:34:10 +0000 | https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/ |
| S6 | How to use evals to make GitHub Copilot more effective | Wed, 16 Dec 2026 17:31:44 +0000 | https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/ |
| S7 | How GitHub Copilot Fusion can save energy on coding agent tasks | Tue, 15 Dec 2026 16:00:00 +0000 | https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/ |