# The keep-or-drop rule: recommendation and spec

Statistician, Team 02, 28 Nov. Everything below comes from the saved graded runs (1,245 calls, read-only) and from
`sim.py`, `round_sim.py`, `pipeline_sim.py`, `vr.py` in this folder. Rerun: `capped uv run --with numpy python sim.py`.

## 1. The noise model (starting agent, 798 real calls, 35 race buyers, 20 to 25 calls per buyer)

`probe-*` ran the starting agent on a fork (`coach/probe-batch`) on the same 35 buyers, so they are control data.

- One rep of the 35 buyers: mean **7,424 EUR, SD 1,575 (21 %)**. The 20 public buyers: mean 5,230, SD 1,118
  (the observed 6,378 / 6,894 / 4,997 fit this).
- **Each buyer is a coin.** 98.8 % of the variance of a total is "sale yes or no at a fixed value for that buyer";
  the spread of the value when sold is 0.2 %; penalties are 1.1 %. Sale probability per buyer runs from 0 to 0.95;
  15 of 35 buyers sit between 0.2 and 0.6, where a coin is noisiest. 7 buyers never bought (5 traps, P-002, P-013).
- All of the variance of a total is call-to-call luck inside the same buyer (the buyers are fixed). Per call, 53 % of
  the variance is inside a buyer and 47 % is between buyers; comparing buyer with buyer removes the second part.
- Penalties (-200 EUR) are not rare accidents: 37 of 41 are two trap buyers (H-11 in 92 % of its calls, H-10 in 62 %),
  P-014 15 %. A count of penalties goes up by luck in about half of all comparisons.
- Drift of the bench over time: **not shown**. Six batches of the same agent between 09:40 and 10:37 UTC: chi-square
  4.2 on 5 degrees of freedom. The first batch (the saved `baseline`) is +1.7 SD above the other five, which is what the
  most extreme of six batches does by luck one time in three. The reviewer's 26,921 vs 21,681 EUR is 1.4 SE.
  Cheap insurance stays in the schedule anyway (a control arm in every batch).

What the noise allows: candidate at 3 reps against a control at 3 reps has a standard error of 1,286 EUR per rep,
17 % of the total. A true +20 % is 1.15 SE, a true +10 % is 0.6 SE. **+10 % cannot be told from luck at any affordable
size** (about 40 reps per arm for 80 % power). +20 % needs about 9 reps against a well-measured control. +40 % shows at 3.

## 2. The rules compared (keep probability of one candidate, 4,000 simulated candidates per cell)

| rule | no effect, 3 / 9 reps | +10 %, 3 / 9 | +20 %, 3 / 9 | +40 %, 3 / 9 |
|---|---|---|---|---|
| current `decide`, target check moves 65 to 92 % | 11 % / 9 % | 13 % / 11 % | 13 % / 11 % | 13 % / 11 % |
| current `decide`, target check does not move | 0.6 % / 0.1 % | 0.7 % / 0.1 % | 1.1 % / 0.1 % | 0.9 % / 0.1 % |
| current experiment lane (EUR up by 1 SE of rep totals) | 9 % / 6 % | 18 % / 19 % | 29 % / 32 % | 45 % / 38 % |
| teammate's test-by-test rule | 5 % / 4 % | 13 % / 16 % | 23 % / 29 % | 44 % / 38 % |
| paired z >= 1.28, control of the same size | 9 % / 10 % | 24 % / 39 % | 44 % / 75 % | 85 % / 100 % |
| Bayes (Beta per buyer x value), P >= 0.90, same-size control | 12 % / 10 % | 27 % / 41 % | 47 % / 77 % | 87 % / 100 % |
| **ours: z >= 1.645, control = fresh arm + history** | **5 % / 5 %** | **20 % / 35 %** | **47 % / 78 %** | **92 % / 100 %** |
| ours with z >= 1.28 | 10 % / 10 % | 32 % / 49 % | 60 % / 87 % | 96 % / 100 % |

What the table says:

- The current `decide` does not test EUR. Its keep rate is the same 9 to 13 % whether the candidate is worth 0, +20 or
  +40 %, as long as the declared check moves; and about 1 % for any gain that does not show in the declared check.
- The current experiment lane and the teammate's rule stop improving with more calls (+40 % is kept less often at 9
  reps than at 3). The cause is the guard "no new penalty or double order": the count rises by luck, and more calls
  give it more chances. The reviewer's finding is confirmed.
- Paired z, the Bayesian rule and ours are the same test when the effect is in the sale probability. The Bayesian
  version (posterior of the sale probability times a pooled value) is blind to a gain in value per sale: a +20 % value
  gain is kept 13 % of the time by it and 60 % by ours. So the statistic is the EUR difference itself.
- The control is the largest lever. The same candidate reps against "fresh control arm + 23 saved reps" instead of a
  same-size control lift the keep rate of a real +20 % from 43 % to 60 % at 3 reps, at the same false-keep rate.
- On the real saved candidates (`vr.py`), against all 798 calls of the starting agent: `dry-v2c-smallest-discount-step`
  +2,013 EUR per rep (+27 %), z = +2.07; `seed-miguel-full-sales-process` +3,089, z = +2.93 (88 calls, 33 buyers);
  `dry-v1` -1,259, z = -1.3; `dry-v2` -117, z = -0.1. Against the 3-rep `baseline` folder alone, v2c is z = +0.34:
  that baseline batch was a lucky one, and every candidate compared with it alone looks worse than it is.

## 3. A lower-noise estimate of EUR from the scorecard: does not work

- The 8 behaviour checks explain 38 % of the call-to-call sale luck inside a buyer (238 judged calls, leave one buyer
  out). Most of it is `e_terms_fact` (24 %) and `x_no_push_after_no` (21 %), which are results of the same call going
  well, not earlier signals. `clear_yes` (72 %) and `g_clean_order` are the sale restated.
- A control variate needs a quantity whose true mean for the candidate is known. Every check comes from the same call
  as the EUR and is exactly what a candidate changes, so correcting EUR with the checks removes part of the real effect.
- The best surrogate, "an order was placed, times a fixed share of orders that count", would cut the variance by 35 %
  (worth 1.5 times the calls). But that share is not fixed: 69.8 % for the starting agent (261 of 374), 68.5 % for
  v2c, 90 % for v2, 97.5 % for Miguel's seed. The bias (up to 30 %) is larger than the effects we look for.
- Verdict: decide on raw EUR. Use the scorecard to choose what to change and to explain a result, not to estimate EUR.

## 4. The recommendation

**One statistic, z, on all 35 race buyers. EUR is tested, the declared check plays no part in keep or drop.**

### Spec of the pure function

```
gain_z(candidate_calls, control_calls, ceiling) -> (gain, se, z)

inputs  candidate_calls, control_calls: {buyer: [call, ...]}, call = (eur, sale: bool, penalty: bool),
        scored by coach/score.py score_run; calls with reason "run_error" left out.
        control_calls = every graded call of the agent that is deployed now (see "control" below).
        ceiling: {buyer: EUR}, coach/score.py ceiling(); 0 for a buyer who needs nothing.
        Only buyers with at least one call on both sides are used.

per buyer i, with n_a candidate calls and n_b control calls:
  d_i   = mean(eur, candidate) - mean(eur, control)
  s     = counted sales in both arms together
  v_i   = mean eur of those sales, or ceiling_i when s = 0
  p_i   = (s + 0.5) / (n_a + n_b + 1)       if ceiling_i > 0 else 0
  q_i   = penalties in both arms / (n_a + n_b)
  var_i = (v_i^2 * p_i * (1 - p_i) + 200^2 * q_i * (1 - q_i)) * (1/n_a + 1/n_b)

gain = sum(d_i)            EUR per rep of the buyers used
se   = sqrt(sum(var_i))
z    = gain / se
```

Reference implementation, vectorised: `gain_z` in `stats/sim.py`; plain loop: `stat` in `stats/vr.py`.
The variance uses both arms pooled per buyer (what "no change" predicts), which stays honest at 1 or 2 reps where a
sample variance is often zero. Checked: with no real effect, z >= 1.645 keeps 5 % and z >= 1.28 keeps 10 % at every
size from 1 to 9 reps, with equal or unequal control size, and for a candidate that helps some buyers and hurts others
with zero net.

### Thresholds and schedule of one round (6 candidates)

| step | calls | what happens |
|---|---|---|
| Heat 1 | each candidate 2 reps on the 35 buyers, current agent 4 reps, same batch: **560** | z per candidate. The 2 highest with z >= 0 go on. None: the round ends, nothing changes. |
| Heat 2a | each finalist +4 reps (6 in all), current agent +4: **up to 420** | best finalist with **z >= 2.0: keep**, stop. A finalist with z < 0.8 is dropped. |
| Heat 2b | each finalist left +3 reps (9 in all), current agent +3: **up to 315** | **z >= 2.0: keep**, else drop. No further calls. |

- z is always computed on all calls so far of that candidate against all control calls.
- **Control** = the current agent's arm from this round's batches plus its saved calls since it was deployed. Before
  pooling, compare the fresh arm with the saved calls using the same `gain_z`; if |z| > 2, use the fresh arm only and
  write "bench moved" in the log. After a keep, the winner's own race calls are not reused as control (they were
  selected for being high): the next round runs the control arm at 6 reps in heat 1.
- Threshold by number of candidates in the round: 2.0 for 4 or more, 1.645 for 1 to 3.
- Rare events (penalty, sale to a buyer who needs nothing, double order): penalties are already inside EUR and inside
  the variance. Drop for them only on evidence: the same formula on the count of bad events
  (`sum(rate_a - rate_b) / sqrt(sum(q_i (1 - q_i) (1/n_a + 1/n_b)))`) at z >= 2. Never on a raw count.
- Optional guard for the never-read check buyers: drop if z on the check group alone is below -1.0.
  Not simulated; by calculation it drops about 1 % of real +20 % candidates.

### What it does (whole round simulated, selection and early stops included, `pipeline_sim.py`)

| the 6 candidates | deploys something | deploys the real gain | calls |
|---|---|---|---|
| none is real | **14 %** (12 % without saved control calls) | - | 1,060 |
| one is +10 % | 30 % | 21 % | 1,080 |
| one is +20 % | 64 % | **58 %** (46 % without saved control calls) | 1,050 |
| one is +40 % | 97 % | 96 % | 980 |
| one is +20 %, two are -15 % | 67 % | 64 % | 1,040 |
| all are -10 % | 2.5 % | - | 940 |

Cost: about **1,050 calls per round, at most 1,295**, about 11 minutes of bench at the measured 1.6 calls per second
(300 calls in 186 s). The current schedule costs 168 calls in heat 1 plus 105 calls per finalist per 3 reps, plus
control top-ups: 600 to 1,100.

Against the current rule, per candidate that reaches the decision: false keep 5 % (z >= 1.645) against 9 to 11 % when
the check moves; a real +20 % at 9 reps kept 78 % against 11 %; a real +10 % at 9 reps 35 % against 11 %.

With z >= 1.645 instead of 2.0 for the round of 6: a round with nothing real deploys 25 %, a +20 % is deployed 65 %.

### How many candidates per round, for a fixed number of calls (`round_sim.py`, about 1,260 calls)

More candidates with a cheap first heat beat fewer candidates measured deeply. Expected true gain deployed per round,
keep at z >= 2.0: 3 candidates at 9 reps +11 %; 6 candidates (heat 1 of 2 to 3 reps, 2 finalists) +17 %;
11 candidates (2 reps, 2 finalists +4) +21 %. One candidate at 9 reps: +4.5 % for 630 calls.
This rests on an assumed mix of candidates (25 % harmful, 35 % nothing, 20 % +10 %, 15 % +20 %, 5 % +40 %), set
loosely from 6 saved candidates. **Use 6, the configured maximum; never fewer than 5**; go to 8 to 11 only if the
candidates are different ideas, not rewordings.

## 5. Our formula in five plain lines

1. Every buyer is a coin: the agent sells to buyer i with probability p_i for a fixed value v_i.
2. Gain = sum over buyers of (candidate's mean EUR on that buyer - current agent's mean EUR on that buyer).
3. Noise = sqrt( sum over buyers of v_i^2 x p_i (1 - p_i) x (1/candidate calls + 1/control calls) ).
4. Keep only if Gain / Noise >= 2: fewer than 1 round in 7 with nothing real deploys anything.
5. Six candidates get 2 calls per buyer, the best two get 4 more, then 3 more; the current agent runs beside them every time.

## 6. What could not be established

- Per-buyer sale probabilities come from 20 to 25 calls each (plus or minus 0.10 per buyer).
- Whether the bench drifts: no sign in 6 batches over one hour. If it does (assumed: every sale probability shifts by 0.25 on the log-odds scale between batches, `--drift 0.25`),
  pooling saved control calls doubles the false keeps (10 % to 20 %); the |z| > 2 gate and the control arm are for that.
- The current rule's rows assume the scorecard checks move independently of sales and a target going 65 to 92 %.
  The reviewer got 36 % where this gets 10 % (this includes the nine other-check guards); both say the same thing.
- The mix of candidates behind "how many per round" is an assumption.
- Nothing here measures whether a gain on the 35 buyers carries to hidden buyers. The rule treats all 35 alike and
  does not depend on which are public; the Exam group remains the check for that.

## Change of 28 Nov, 13:50: keep at z >= 1.28 for the last rounds
After the market update the saved control calls are void and about three rounds are left. One round can only see a gain
above about 8 % at z >= 1.645, so that bar would keep almost nothing real in the time left. From round v5 the keep line is
z >= 1.28 on fresh calls (10 % of candidates that change nothing pass it, against 5 % before; see the check above) and a
finalist is closed below z 0.5 after its first extra repetitions (0.8 before). Everything else stands: the decision counts
only calls made after nomination, against control calls of the same batches; bad events and the check buyers still drop a
candidate. The price is stated, not hidden: about one keep in ten would be luck if a candidate did nothing.


## Reverting a kept change
`race.rollback_check` in `coach/config.json`, off until the team switches it on. With the keep line at z >= 1.28, about one
keep in ten can be luck, so a kept change gets one more look. In the round after a keep the control arm is the new agent;
its heat-1 calls are compared with the control calls of the agent it replaced (same buyers, same statistic, `rule.gain_z`).
At z <= -1.28 (`race.rollback_z`) the old prompt, opening line and tool descriptions go back through `hrctl.ship()`, the
round ends and the CHANGELOG says "rolled back"; otherwise one line says it stays. Across the market change it is skipped.
