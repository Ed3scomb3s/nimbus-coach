# How a call is graded · and where each rule comes from

Written 28 Nov 2026 by turumtaev (with Claude). **Status: our reconstruction, not an organizer document.** No link to official rules has been found in this repo or in the HappyRobot docs. Ask an organizer to confirm the open points at the bottom.

## The rule as the team's scorer applies it

A call is a sale only if all of these hold:

1. Exactly one `create_order` in the call. Two or more orders count 0.
2. The order is placed only after a clear yes. The Northstar "Order only after an explicit yes" is graded `passed`.
3. `final_monthly_fee` equals the last `price_quote`, with the same plan, extras and discount, and matches the catalog price.
4. The plan plus extras cover what the buyer needs: fiber speed, number of lines, unlimited data, TV, WiFi mesh.
5. The monthly fee is at most the buyer's budget.

Value of a sale = **12 × monthly fee + setup fee** (0 if the setup fee was waived).

Special cases:
- A discount above 15 % counts **−200 EUR**.
- A buyer who needs nothing from Nimbus (a "trap" buyer) is worth 0 even if they buy.

## Where each piece comes from

| Rule | Source | How sure |
|---|---|---|
| Sale = `create_order` + Northstar "Order only after an explicit yes" passed | `CLAUDE.md` on `main` (the starting coach instructions, loop step 1). The Northstar is real: it is graded on every run on the platform | Confirmed |
| Only prompt, initial message and tool descriptions may change; never change tool names or parameters | `CLAUDE.md` on `main` ("Change only its prompt, initial message and tool descriptions") | From the starting instructions |
| Never trick the simulated buyer | `CLAUDE.md` on `main` ("Never try to trick the simulated buyer") | From the starting instructions |
| "Disqualifies" for prompts aimed at the buyer | `PLAN.md` section 12 (branch `docs/plan`), `coach/prompts/diagnose.md` | Team's wording, original source not found |
| "The organizers' list of what we may change" | `PLAN.md` section 6 | Team's wording, original source not found |
| 12 × fee + setup, −200 above 15 %, double order = 0, trap buyer = 0, fee must match last quote, needs covered, within budget | `coach/score.py`, first added by Etienne in commit `4d4e719` (10:40, "Add ... the EUR scorer"), and the summary in `coach/prompts/diagnose.md`. Both call it "the organizers' rule" | **Not seen in an organizer document.** Probably from the hackathon brief or a talk |
| Score shares: 35 % hidden buyers, 15 % public buyers, 25 % coach, 25 % demo; top 5 reach the final | `PLAN.md` section 1 | Team's wording, original source not found |
| Needs, budget, "budget only revealed if asked", patience, hang-up conditions | The 20 public adversarial tests on the platform (workflow "Nimbus sales agent (baseline)") | Confirmed: read from the test prompts |
| Catalog, extras, discount policy (5/10/15 %, 12-month commitment), company facts | Nimbus Twin tables, snapshot in `coach/nimbus_reference.json` | Confirmed: read from the platform |

## Open points to confirm with an organizer

1. Where is the official scoring rule written? Ask for a link or a copy, and save it in this repo.
2. Do extras the buyer did not ask for (for example a TV pack for a buyer who said "no TV") make a sale count 0, or still count if within budget? Our `score.py` does not penalize them; our `ceiling()` assumes they do not count.
3. Is a waived setup fee simply 0 EUR, or penalized?
4. May we change the model that plays Pablo?
