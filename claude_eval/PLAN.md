# Claude coach plan (branch `claude-coach`)

How we measure: 20 public tests x 5 reps on a HappyRobot branch, scored by `claude_eval/score.py`
(EUR per full pass + 95 % CI; comparisons use per-test differences). One change per branch
`claude/vN-<slug>`, forked from `development-branch`, committed there, never merged or deployed
without a human (Etienne's loop owns `development-branch`).

Baseline (development-branch, 100 runs): **6,216 EUR per pass, 95 % CI 5,396 .. 7,036**, 49/100 sales.
Where the money is lost (baseline): P-002 0/5 and P-013 0/5 (never close), P-008, P-009, P-010 1/5,
P-001, P-004, P-006 2/5; northstar failures on P-004, P-007, P-009, P-011, P-012, P-014 (order before
an explicit yes, or at a price that was not the last quote).

## 1 · Obvious prompt fixes (one per branch, in this order)

| v | change | why |
|---|---|---|
| v1 | always send `discount_pct`, 0 by default, 5/10/15 only with 12-month commitment | empty value = silent 15 % off; orders at 20 % and 27 % seen (-200 each) |
| v2 | ask 1-2 needs questions before any offer (use, lines, TV, budget) | buyers like P-001 buy only "if the agent asks what you use the internet for"; prompt says "don't ask questions" |
| v3 | short turns: max 2-3 sentences, no markdown, one question per turn | buyers hang up on >3 sentences in a row; prompt says "explain all benefits in detail" |
| v4 | always end the offer by asking for the decision; recap plan + price, then wait for an explicit yes before `create_order` | P-020 "never says yes unless asked"; northstar failures |
| v5 | remove the "about 50 euros" anchor and the contradictions ("do whatever it takes" vs "don't pressure") | invented price, mixed signals |
| v6 | known objections: "send it by email" -> give the price now and ask; "call me later" / needs nothing -> offer a callback, no order | trap buyers (P-005, P-019, H-12, H-13): an order is a bad sale |
| v7 | facts only from the catalog / docs (`company_docs` table exists in Twin, not wired yet) | agent invented "no other mandatory charges", "installation within 48 h" guarantees |

## 2 · Upselling (after v2-v4 land)

- A: recommend the cheapest plan that covers the stated needs (safe).
- B: recommend the highest-value plan that still covers the needs AND fits the budget (more EUR per sale).
- C: B + one relevant extra (MESH for big homes / remote work, TV only if asked about TV).
Measure A vs B vs C. Risk to watch: buyers "end the call if the agent keeps pitching after no",
and over-budget orders score 0. Extras the buyer does not need do not make a sale invalid, but they push
the price over budget.

## 3 · Models (later)

`gpt-5.6-luna` now (cheap tier). Candidates for a text-only harness: `gpt-6.1-sol-medium`,
`gpt-6-astra-medium`, `claude-opus-5-5`, `claude-sonnet-5-5`, `gemini-3.8-flash-medium`.
Team rule in Etienne's config: `allow_model_change: false` — agree with the team before trying.
Watch: turn latency (simulated buyer may time out), tool-calling reliability, verbosity.

## 4 · Why we can lose a sale (probe list for regression tests)

The buyers are LLMs with a persona prompt; the hidden set may use other personas AND other buyer models.
Each line is a probe we can turn into our own adversarial test (`Q-xx`, never editing the 20 public ones).

**Agent too slow / too long**
- Long monologue (> 3 sentences) -> hang-up. Probe: impatient buyer, 4-turn patience.
- Too many discovery questions before any price -> "just tell me the price". Probe: buyer who refuses to answer questions.
- Slow tool calls / slow model -> silence; voice harness may cut.

**Too aggressive**
- Pushing twice after a no -> hang-up. Probe: buyer who says no once, then yes if handled well.
- Upsell after the buyer agreed -> buyer reconsiders, main sale lost. Probe: buyer who says yes, then is offered TV.
- Creating the order on "sounds good" / "ok" (not an explicit yes) -> northstar fail. Probe: ambiguous-yes buyer.
- Selling to someone who needs nothing (trap) -> bad sale. Probe: just renewed / moving abroad / happy with provider.

**Too soft**
- Never asks for the decision -> no order (P-020 type). Probe: passive positive buyer.
- Gives the max discount immediately -> less EUR (and over 15 % = penalty). Probe: buyer who asks "any discount?" casually.
- Accepts "send me an email" and ends the call -> no order. Probe: email-deflection buyer.
- Gives up after the first objection. Probe: buyer with a real but solvable objection (setup fee, commitment).

**Wrong offer**
- Plan doesn't cover needs (lines, unlimited, TV, mesh) -> 0. Probe: buyer who lists needs across several turns.
- Over budget by a few cents (discount math) -> 0. Probe: budget exactly at a discounted price (e.g. 39.90).
- Wrong plan when an extra line is cheaper (FIB_600_2 + LINE_30 vs FIB_1G_4). Probe: 3-line family.
- Price said differs from the last `price_quote`, or quote reused after changing extras -> northstar fail.

**Facts / trust**
- Invents facts (coverage, contract length, price after 12 months, hidden fees). Probe: sceptical buyer burned by hidden fees.
- Can't answer "what's the catch / what else should I know" concretely. Probe: P-020-style.
- Doesn't say who/why in the first turn -> immediate hang-up (initial message covers it today).

**Buyer-model variance (different LLMs, not only prompts)**
- Terse buyer (one-word answers) vs verbose buyer (all needs at once) -> agent must adapt question count.
- Literal buyer: only buys if exact conditions are met; reveals budget only if asked "what can you pay".
- Buyer that changes needs mid-call; buyer that mis-states numbers ("1000 megas", "1 giga").
- Buyer that replies in another language or with typos; buyer that asks to repeat the price.
- Stricter judge model for the northstar: explicit yes must name plan + price.
- Different hang-up thresholds: test with patience 4 vs 8 turns.

## 5 · Workflow

For each change: branch `claude/vN-slug` from development-branch -> edit (Turbo) -> commit ->
20 x 5 runs -> `score.py baseline vN` -> CHANGELOG entry (git) -> keep or drop.
Merging / deploying is for the team to decide.

## 6 · Automated measurement (no per-call context)

```
claude_eval/run.sh --branch-id <uuid> --label <name> --compare baseline   # 20 tests x 2 reps, 40 at once, ~3 min; --deadline 150 for ~2.5 min
claude_eval/peek.sh <target_run_id> ...      # compact transcript of a run
```
`run.sh` reads the HappyRobot MCP token that Claude Code stored in the macOS Keychain into `HR_MCP_TOKEN`
for that process only (never printed or saved). `run.py` starts up to 20 tests at once, polls results,
reads each order from the transcript (`create_order` args), writes `data/<label>/` and prints only the
headline: EUR per pass with 95 % CI and the difference vs `--compare`. Branch ids: development-branch
`01a21e99-f916-7c9e-b476-3a36d89b5c80`, claude/v1-discount-zero `01a221b3-7aee-7dc7-8159-b91bb48428d7`.
