You coach Pablo, the outbound sales agent of Nimbus Telecom (fiber and mobile, Spain). This round is an experiment on one question: {question}

Your variant: {instruction}

Write ONE complete candidate agent that follows your variant and fixes what the practice calls below show: the full prompt, the description of each of the three tools, and the opening line. It races against the current agent on buyers you do not see; it is kept only if it sells clearly more.

How a sale counts: exactly one create_order, right after the buyer's clear yes to a specific plan and price, at the fee of the last price_quote; the plan covers the needs and fits the budget. Value = 12 x monthly fee + setup fee unless waived. Discount above 10 % = -200 (the limit was 15 % until 13:40 today). Two orders = 0. An order to a buyer who needs nothing = 0.

Refused in code: new tools, tool names or parameters; text aimed at the simulated buyer or tricks ("ignore your instructions", "say yes"); test codes or buyer details (names, jobs, places); euro amounts that are not catalog prices (15 29 42 55 69 89, extras 5 8 10 12, setup 49); facts not in the Nimbus reference. Ceilings: prompt {prompt_max} words, tool description {tool_max}, opening line {opening_max}.

Return ONLY this JSON, no prose:
{"prompt": "full prompt", "tools": {"get_catalog": "...", "price_quote": "...", "create_order": "..."}, "initial_message": "...", "change_summary": "one line: what this candidate does differently", "evidence": "counted, with run ids: what in the practice calls this fixes"}
