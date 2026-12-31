# Trend context — 2026-12-27 (JST)

Evidence basis: titles and RSS snippets in `data/raw/2026-12-27/sources-trusted.json`, plus **primary article bodies** where the writer has confirmed text for [S1]–[S7]. No new URLs beyond the trusted JSON.

## 1. Executive context

Today's GitHub Blog primaries cluster around **operating and improving Copilot-shaped agents**: employee Copilot Skills [S3], Evals for iterating on those skills [S6], Copilot Day FAQ on **Copilot Fusion** routing and cost predictability [S5], an **estimated** per-attempt energy comparison for Fusion on Terminal-Bench 4.1 [S7], and a separate **in-house** analytics agent **Qubot** with between-request learning loops [S1]. OpenAI primaries [S9]–[S16] cover creative tools, agent behavior, safety cases, Voyager, GPT-Ada, and vertical products—**no trusted primary links them to GitHub's Copilot posts**. Git [S2], CodeQL scanning [S4], and the May 2026 security incident post [S8] are adjacent infrastructure/security topics. **No primary is dated 2026-12-27**; do not write "announced today."

**Writer grouping (editorial only, not a source claim):** use → evaluate → operate → efficiency; keep **Qubot [S1]** adjacent but **not** the same product as customer Skills [S3] / Evals [S6] / Fusion [S5][S7].

## 2. Per-source links (Copilot axis primaries)

### [S1] What if your data analytics agent can learn in between requests?

https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/

- **Relation to prior trend:** Snippet and body frame **Qubot** as GitHub's **in-house** Copilot-powered analytics agent; "first step toward a self-improving analytics agent" with **nightly query-library** and **weekly session-log** automations (skills, instructions, catalog PRs)—distinct from general Copilot SKU marketing [S1].
- **Confidence:** high (primary)

### [S3] These are the Copilot skills GitHub employees use every day

https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/

- **Relation to prior trend:** Employee **Skill** (`SKILL.md`) practices and a build-your-own tutorial; complements Evals [S6] as "how we work" not "how Fusion routes" [S3].
- **Confidence:** high (primary)

### [S5] How GitHub Copilot Fusion picks a model, and other questions from GitHub Copilot Day

https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/

- **Relation to prior trend:** FAQ on Fusion **model routing** (Single / Cascade / Critique), effort levels, org policy pool; snippet also mentions tuning code reviews, automations, cost predictability—**fine-tuning models is not implied** by that phrase alone [S5].
- **Confidence:** high (primary)

### [S6] How to use evals to make GitHub Copilot more effective

https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/

- **Relation to prior trend:** Step-by-step **Evals** for everyday skills; pairs logically with [S3] but sources do not state a single shipped "stack" [S6].
- **Confidence:** high (primary)

### [S7] How GitHub Copilot Fusion can save energy on coding agent tasks

https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/

- **Relation to prior trend:** **Estimated** 41% less energy **per attempt** than runner-up on **Terminal-Bench 4.1** (Microsoft AI for Good Lab analysis); keep benchmark name, attempt design, and "estimated" qualifiers [S7].
- **Confidence:** high (primary)

## 3. Context-only references

| id | url | how used |
|----|-----|----------|
| S17 | https://arstechnica.com/information-technology/2026/12/pbs-station-learned-important-lessons-after-losing-access-to-50tb-of-data/ | **Do not use in Copilot article** unless explicitly scoped as general ops caution; not paired with [S1]–[S7]. |
| S18 | https://arstechnica.com/security/2026/12/credit-card-skimmer-attacks-on-e-commerce-sites-are-back-in-a-big-way/ | Context-only; no causal link to GitHub posts. |
| S19–S21 | (Windows NemesIIS Ars pieces) | Security context only; do not merge with [S8] without both cited separately. |
| S22 | https://arstechnica.com/information-technology/2026/12/backblaze-customer-found-a-tracking-pixel-that-sent-user-file-names-to-linkedin/ | Privacy/telemetry caution; **not** evidence for [S7] energy claims. |
| S23 | https://arstechnica.com/security/2026/12/msft-president-says-ai-models-converse-using-language-humans-dont-understand/ | Optional alignment-interest context for [S10]; **never** sole support for GitHub agent claims. |
| S24 | https://arstechnica.com/security/2026/12/nsa-advises-immediate-transition-to-quantum-safe-crypto-what-you-should-know/ | Security policy context only. |

*Rule:* context-only rows must not **alone** assert release dates, roadmaps, or benchmarks for Copilot products.

## 4. Do-not-assert

- A **single integrated Copilot / agent roadmap** spanning Qubot [S1], Skills [S3], Evals [S6], and Fusion [S5][S7].
- **Qubot = customer Copilot feature** or that nightly/weekly loops ship to all users [S1].
- **Model fine-tuning** as the meaning of "fine-tuning code reviews" in [S5] snippet without reading the FAQ body.
- **Measured datacenter energy** or **41% savings in production** beyond [S7]'s **estimated**, benchmark-scoped wording.
- **Industry-wide** claims about competitors not named in the cited [Sx].
- **"Published today"** (2026-12-27) for any primary.
- OpenAI [S9]–[S16] **product unification** with GitHub Copilot unless a future primary explicitly states it.