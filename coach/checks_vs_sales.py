# Run: PYTHONPATH=. uv run python -m coach.checks_vs_sales > iterations/checks_vs_sales.md
"""Per scorecard check, over every saved run of the starting agent: counted-sale rate and EUR per call, check yes vs no."""
import glob, json
from coach import score, scorecard
folders = ["baseline"] + [p.split("/")[-1] for p in sorted(glob.glob("runs/probe-*"))]
raws = []
for f in folders:
    raws += [json.load(open(p)) for p in sorted(glob.glob(f"runs/{f}/*_r*.json"))]
raws = [r for r in raws if r.get("transcript")]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(16) as pool:
    judged = list(pool.map(scorecard.judge, raws))
cards = {r["scenario_run_id"]: scorecard.card(r, j) for r, j in zip(raws, judged)}
res = {r["scenario_run_id"]: score.score_run(r) for r in raws}
print(f"{len(raws)} runs of the starting agent ({', '.join(folders)})\n")
print("| check | yes: runs | yes: sale rate | yes: EUR/call | no: runs | no: sale rate | no: EUR/call | n/a |")
print("|---|---|---|---|---|---|---|---|")
for k in scorecard.CHECKS:
    row = {}
    for v in ("yes", "no"):
        ids = [i for i, c in cards.items() if c.get(k) == v and i in res]
        n = len(ids)
        row[v] = (n, sum(res[i]["sale"] for i in ids) / n if n else 0, sum(res[i]["eur"] for i in ids) / n if n else 0)
    na = sum(1 for c in cards.values() if c.get(k) == "na")
    y, nn = row["yes"], row["no"]
    print(f"| {k} | {y[0]} | {y[1]:.0%} | {y[2]:.0f} | {nn[0]} | {nn[1]:.0%} | {nn[2]:.0f} | {na} |")
