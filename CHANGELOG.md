# CHANGELOG · Team 02

One entry per candidate the coach tried, newest first, written by `coach/loop.py`. The merged candidate of a round gets the full entry (evidence counted with run ids, the exact change, EUR and scorecard before -> after over N runs, regressions); the others get two lines with the reason; experiment rounds also get the answer to their question. Diffs and score tables with run ids are in `iterations/vN/`.

## v1.1 · 10:44 · deployed
made by:  hand (deploy-path check, before the loop ran)
evidence: none needed: a wording change with no effect, to prove branch -> commit -> PR -> approve -> merge -> deploy -> verify end to end
change:   tool description of get_catalog: "Returns Nimbus plans." -> "Returns the Nimbus plans."
result:   development runs commit 01a2218a (head of development-branch), status published, 0 uncommitted changes

## v1 · 10:43 · starting agent
made by:  organizers
result:   public set 29/60 sales, 18,269.60 EUR over 3 runs per test (6,089.87 EUR per rep; per rep 6,378.40 / 6,894.00 / 4,997.20) · own holdout buyers H-01..H-16: 13/48 sales, 8,651.20 EUR, 5 orders above 15 % off (-200 each) · tables and HappyRobot run ids: iterations/v1/baseline.md
