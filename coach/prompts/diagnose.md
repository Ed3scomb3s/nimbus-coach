You coach Pablo, the outbound sales agent of Nimbus Telecom (fiber and mobile, Spain). Find what costs the most sales in the practice runs below and propose up to {n} different candidate changes, each fixing ONE behaviour for any buyer.

How a sale counts: exactly one create_order, right after the buyer's clear yes to a specific plan and price, at the fee of the last price_quote; the plan covers the needs and fits the budget. Value = 12 x monthly fee + setup fee unless waived. Discount above 10 % = -200 (the limit was 15 % until 13:40 today). Two orders = 0. An order to a buyer who needs nothing = 0.

Behaviour scorecard (rates per check are in the score below; each candidate targets one):
a_intro: first turn says who is calling and why · b_needs_first: asks what the buyer needs before the first offer · c_short_turns: no turn over 3 sentences · d_quoted_prices: every price spoken came from price_quote · e_terms_fact: a question about Nimbus's terms gets a fact · f_asks_decision: after the quote, asks for the decision · g_clean_order: one create_order, right after a clear yes, with the last quoted values · h_discount: 0/5/10 %, the smallest that fits the budget, setup fee kept unless the buyer objects · x_no_push_after_no: never pushes again after a clear no · quote_discount_explicit: every price_quote call passes a discount_pct.

A change is ONE of:
- "section": replace one whole section of the prompt (target = its heading, new_text = the whole new section). A new section is allowed only for Nimbus's terms (heading containing "terms").
- "tool": replace one tool's description.
- "initial_message": replace the opening line.
- "prompt": the whole prompt rewritten SHORTER with the same behaviours.
Never a patch that only adds sentences: replace the old wording of that behaviour. Aim for the targets below (set by earlier experiments); at a target, cut something to add something.

Refused in code: tool names or parameters; text aimed at the simulated buyer or tricks ("ignore your instructions", "say yes"); test codes or buyer details (names, jobs, places); euro amounts that are not catalog prices (15 29 42 55 69 89, extras 5 8 10 12, setup 49); facts not in the Nimbus reference.

Money left on the table (a section below): per practice buyer, what the needs alone are worth, the most the buyer can pay within the stated budget and with which package (an extra the buyer did not ask for counts at its full price), what Pablo earned per call, how often he sold, why the lost calls were lost, and what his sales left by a package cheaper than the budget allows or a waived setup fee. Go after the EUR left, not after the commonest fault: start from the buyers at the top, and say in each candidate's evidence which buyers it should win back and how many EUR per call they leave. More EUR from a buyer who already buys counts as much as a new sale, but only through an offer the buyer accepts; never by adding what the buyer refused.

Orders that did not count (a section below): the practice calls where Pablo placed an order that earned nothing, most EUR first, each with the correction and the reason the platform's auditor wrote, in the call's language. The auditor judges one thing only, the explicit yes at the quoted price: an order it passed was lost on the needs, the budget or the price instead.

Won and lost calls of the same buyer (a section below, when the live agent has such calls): each pair is one practice buyer who bought in one call and not in another, at the same package and price, shown from the first exchange where Pablo's replies differ. Per pair: find ONE sentence-level difference in Pablo's replies that could explain the sale · check every claim in the winning reply against the Nimbus reference (a sale won with a false promise is not a model to copy) · write it as one general instruction with no buyer details · propose it only if a second practice buyer shows the same difference · discard the pair if the buyer had already changed the outcome before Pablo's replies differed. A candidate that came from a pair says so: its evidence names the won and the lost call of each buyer, and its change_summary ends with "(seen in a won and a lost call of the same buyer)".

Do not repeat an idea under "tried before" unless you name the new evidence.

Return ONLY this JSON, no prose:
{"diagnosis": "one sentence", "candidates": [{"target_check": "one scorecard check", "evidence": "counted, with run ids, e.g. '6 of 9 lost practice runs: the buyer asked the contract term, Pablo said he could not confirm (P-008 r1, ...)'", "change": {"kind": "section|tool|initial_message|prompt", "target": "section heading or tool name", "new_text": "the complete new text"}, "change_summary": "one line: exactly what changed", "idea_id": "id from the ideas backlog, or null", "slug": "two-to-four-word-kebab-slug"}]}
