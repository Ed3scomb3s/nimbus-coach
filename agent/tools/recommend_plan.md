# Tool `recommend_plan` (added 14:00, HappyRobot branch `miguel/tool-recommend-plan`)

Allowed since the organizers' 13:45 rule update (new tools and logic behind the agent's tools; main path,
`get_catalog` / `price_quote` / `create_order` and their parameters unchanged; no outside services).

**Why.** Pablo runs on a low-cost model. The coaches' counts show it loses EUR on plan choice and discount
arithmetic: it picks the obvious plan instead of the most valuable valid one (a couple needing 600 Mb + 2 lines
with a 50 EUR budget is worth more on Fiber 600 + 1 Line + an extra 30 GB line at 50 than on the 49 promo),
gives a discount the budget did not need, or a bigger one than needed. A read-only SQL query does this exactly,
from the live catalog and discount policy, so it also follows any later price or policy change by itself.

**What it does.** Parameters from the conversation: `fiber_mb` (0 = no fiber), `lines`, `unlimited_data`, `tv`,
`mesh`, `budget_eur` (optional). For every plan that covers the needs (speed, lines, unlimited data; no plan with
more included lines than needed), it adds the needed extras, tries 0 % then each allowed discount step, keeps the
smallest step that fits the budget, and returns up to two options, most valuable first (cheapest first when no
budget is known, so Pablo never upsells blind). If nothing fits, it returns the lowest valid price with
`fits_budget = false`. Pablo still quotes with `price_quote` and orders with `create_order`, so a sale counts as
before.

**Checked** against the scorer's `ceiling()` on H-17 (600), H-18 (540), H-19 (504), H-20 (949.60), H-22 (615.60):
identical.

## SQL (node "Find best offer", Query Twin with SQL; `$P` = the tool's parameters)

```sql
WITH n AS (SELECT <fiber_mb>::int AS fiber, <lines>::int AS lines, <unlimited_data> AS unl, <tv> AS tv,
                  <mesh> AS mesh, <budget_eur>::numeric AS budget),          -- parsed defensively from text
d AS (SELECT 0::numeric AS pct UNION SELECT trim(s)::numeric FROM discount_policy, unnest(string_to_array(steps_pct, ',')) s WHERE id = 1),
pk AS (SELECT n.budget, c.plan_id, c.name, c.setup_fee,
         c.monthly_fee + [TV_PACK if tv] + [MESH if mesh] + max(lines - c.lines, 0) * [LINE_UNL if unl else LINE_30] AS list_fee,
         '<extras list>' AS extra_ids
       FROM catalog c, n
       WHERE (fiber = 0 ? c.fiber_mb = 0 : c.fiber_mb >= fiber) AND c.lines <= max(lines, 1)
         AND (NOT unl OR c.lines = 0 OR c.mobile_gb_per_line >= 999) AND (fiber > 0 OR lines > 0)),
pr AS (SELECT pk.*, d.pct, round(list_fee * (100 - d.pct) / 100, 2) AS fee FROM pk, d),
fit AS (SELECT DISTINCT ON (plan_id) * FROM pr WHERE (budget IS NULL AND pct = 0) OR fee <= budget ORDER BY plan_id, pct)
SELECT ... FROM fit ORDER BY (budget IS NULL ? fee : -(12 * fee + setup_fee)) LIMIT 2
UNION ALL <lowest valid price with fits_budget = false, only when nothing fits>
```
The exact query is on the HappyRobot node (commit 01a22238-51f1-7ceb-8e7a-44fe36600e4a).
