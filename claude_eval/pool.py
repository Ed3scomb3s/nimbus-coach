"""Pool several measurements of the same branch into one folder: python3 -I claude_eval/pool.py OUT IN1 IN2 ..."""
import json
import sys
from pathlib import Path

out, ins = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
out.mkdir(parents=True, exist_ok=True)
runs, lines = [], ["# pooled from " + ", ".join(p.name for p in ins)]
for p in ins:
    runs += json.loads((p / "runs.json").read_text())["runs"]
    lines += [l for l in (p / "orders.txt").read_text().splitlines() if l and not l.startswith("#")]
(out / "runs.json").write_text(json.dumps({"label": out.name, "pooled": [p.name for p in ins], "runs": runs}, indent=1))
(out / "orders.txt").write_text("\n".join(lines) + "\n")
print(f"{len(runs)} runs -> {out}")
