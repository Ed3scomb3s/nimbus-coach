"""Draw docs/progress.svg and refresh the numbers table in docs/demo.md from the repo's own files.

Run from the repo root after the loop has pushed a round:  uv run python docs/progress.py

Sources, nothing typed by hand:
- iterations/v1/baseline.md                      the starting agent (10:43)
- iterations/vN/changelog.md                     the round's time
- iterations/vN/<lane>/decision.json             each candidate's outcome
- iterations/vN/<lane>/before.md                 the live agent's own calls in that round (control arm)
- iterations/vN/<lane>/after.md of the deployed  the new live agent, as measured when it was kept
- CHANGELOG.md                                   entries made by hand (drawn as dashed lines)
"""

from __future__ import annotations

import json
import math
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IT = ROOT / "iterations"
SVG = ROOT / "docs" / "progress.svg"
DEMO = ROOT / "docs" / "demo.md"
START, END = "<!-- numbers:start (docs/progress.py writes this block) -->", "<!-- numbers:end -->"

HALO = 'paint-order="stroke" stroke="#ffffff" stroke-width="8" stroke-linejoin="round"'  # text stays readable over lines
KEPT, NOT_KEPT, INK, INK2, GRID = "#257de0", "#8a8a8a", "#191919", "#555555", "#e4e4e4"


def table(path: Path) -> dict:
    """The label, reps and per-set summary rows of one scored table written by coach/measure.py."""
    text = path.read_text()
    head = re.match(r"# (\S+) · branch \S+ · (\d+) reps", text)
    sets = {}
    for m in re.finditer(r"^\| (\w+) \| (\d+) \| (\d+) \| (\d+) \| [\d.]+ \| ([\d.]+) \| ([\d. /]+) \|", text, re.M):
        name, tests, runs, sales, mean, reps = m.groups()
        name = {"all": "race", "train": "practice", "holdout": "check"}.get(name, name)
        sets[name] = {"tests": int(tests), "runs": int(runs), "sales": int(sales), "mean": float(mean),
                      "reps": [float(x) for x in reps.split(" / ")]}
    return {"label": head.group(1), "reps": int(head.group(2)), "sets": sets, "file": str(path.relative_to(ROOT))}


def se(xs: list[float]) -> float:
    return statistics.stdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else 0.0


def rounds() -> list[dict]:
    """One record per round the loop recorded, oldest first."""
    out = []
    dirs = sorted((d for d in IT.iterdir() if re.fullmatch(r"v\d+", d.name) and (d / "changelog.md").exists()),
                  key=lambda d: int(d.name[1:]))
    for d in dirs:
        first = (d / "changelog.md").read_text().splitlines()[0]
        time = re.search(r"· (\d\d:\d\d) ·", first).group(1)
        lanes = []
        for lane in sorted(p for p in d.iterdir() if (p / "decision.json").exists()):
            dec = json.loads((lane / "decision.json").read_text())
            lanes.append({"dir": lane, "id": dec["id"], "status": dec["status"]})
        out.append({"tag": d.name, "dir": d, "time": time, "lanes": lanes})
    return out


def measurements() -> tuple[list[dict], list[dict]]:
    """Live-agent measurements over the day (one per round where the files hold one) and the rounds."""
    hist = json.loads((IT / "history.json").read_text())
    # the starting agent's table; a later copy restricted to the 35 race buyers wins (v1 also counted H-08, since excluded)
    starts = [table(IT / "v1" / "baseline.md")]
    starts += [t for t in (table(f) for f in sorted(IT.glob("v*/*/before.md"))) if t["label"] == starts[0]["label"]]
    start = min(starts, key=lambda t: (t["sets"]["race"]["tests"] > 35, -t["sets"]["race"]["runs"]))
    points = [{"time": hist[0]["time"], "what": "starting agent", "kind": "start", **start}]
    seen = {start["label"]}
    rs = rounds()
    for r in rs:
        kept = [l for l in r["lanes"] if l["status"] == "deployed"]
        tried = len(r["lanes"])
        if kept:
            t = table(kept[0]["dir"] / "after.md")
            m = re.search(r"^change:\s+(?:full agent \(experiment\): )?([^(;\n]+)", (r["dir"] / "changelog.md").read_text(), re.M)
            points.append({"time": r["time"], "what": f"{r['tag']} kept", "kind": "kept", "round": r,
                           "change": m.group(1).strip().rstrip(",") if m else "", **t})
            seen.add(t["label"])
            continue
        controls = [table(l["dir"] / "before.md") for l in r["lanes"] if (l["dir"] / "before.md").exists()]
        controls = [c for c in controls if c["label"] not in seen and "race" in c["sets"]]
        if controls:
            best = max(controls, key=lambda c: (c["sets"]["race"]["tests"], c["sets"]["race"]["runs"]))
            points.append({"time": r["time"], "what": f"{r['tag']}: {tried} tried, 0 kept", "kind": "not kept",
                           "round": r, **best})
            seen.add(best["label"])
    return points, rs


def hand_entries() -> list[tuple[str, str]]:
    """(time, short title) of CHANGELOG entries made by hand, e.g. '## 13:41 · deployed by hand, a rule fix: ...'."""
    out = []
    for m in re.finditer(r"^## (\d\d:\d\d) · (.*by hand.*)$", (ROOT / "CHANGELOG.md").read_text(), re.M):
        out.append((m.group(1), m.group(2).split(":")[0].replace("&", "and")))
    return out


def minutes(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def eur(x: float) -> str:
    return f"{x:,.2f}".rstrip("0").rstrip(".")


def svg(points: list[dict], rs: list[dict]) -> str:
    W, H = 1600, 900
    L, R, T, B = 170, 60, 150, 170
    t0, t1 = minutes("10:30"), minutes("16:00")
    ymax = 16000
    x = lambda hm: L + (minutes(hm) - t0) / (t1 - t0) * (W - L - R)
    y = lambda v: T + (1 - v / ymax) * (H - T - B)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="Inter, DejaVu Sans, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="62" font-size="40" font-weight="700" fill="{INK}">What Pablo sells per repetition of the 35 race buyers</text>',
         f'<text x="{L}" y="108" font-size="26" fill="{INK2}">Live agent, 28 Nov. One mark per round of the coach. Whisker: plus or minus one standard error over repetitions.</text>']
    for v in range(0, ymax + 1, 4000):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{GRID}" stroke-width="2"/>')
        o.append(f'<text x="{L - 18}" y="{y(v) + 9:.1f}" font-size="26" text-anchor="end" fill="{INK2}">{v:,} EUR</text>')
    for hm in ("11:00", "12:00", "13:00", "14:00", "15:00", "16:00"):
        o.append(f'<text x="{x(hm):.1f}" y="{H - B + 44}" font-size="26" text-anchor="middle" fill="{INK2}">{hm}</text>')
    o.append(f'<line x1="{x("16:00"):.1f}" x2="{x("16:00"):.1f}" y1="{T}" y2="{H - B}" stroke="{INK2}" stroke-width="2" stroke-dasharray="8 8"/>')
    o.append(f'<text x="{x("16:00") - 10:.1f}" y="{T + 30}" font-size="24" text-anchor="end" fill="{INK2}">freeze</text>')
    path = " ".join(f'{"M" if i == 0 else "L"}{x(p["time"]):.1f},{y(p["sets"]["race"]["mean"]):.1f}' for i, p in enumerate(points))
    o.append(f'<path d="{path}" fill="none" stroke="{INK2}" stroke-width="2"/>')
    # changes made by hand (CHANGELOG entries without a version): a thin dashed line with the entry's own title
    for hm, title in hand_entries():
        hx = x(hm)
        o.append(f'<line x1="{hx:.1f}" x2="{hx:.1f}" y1="{T}" y2="{H - B}" stroke="{INK2}" stroke-width="2" stroke-dasharray="3 7"/>')
        o.append(f'<text transform="translate({hx - 8:.1f},{T + 8}) rotate(-90)" font-size="21" text-anchor="end" fill="{INK2}">{hm} {title}</text>')
    # short labels next to each mark (value, round), placed so none covers a mark or another label;
    # what a kept change was goes in a callout in the empty band under the line
    boxes = [(x(p["time"]) - 22, min(y(p["sets"]["race"]["mean"]) - 22, y(p["sets"]["race"]["mean"] + se(p["sets"]["race"]["reps"]))),
              x(p["time"]) + 22, max(y(p["sets"]["race"]["mean"]) + 22, y(p["sets"]["race"]["mean"] - se(p["sets"]["race"]["reps"]))))
             for p in points]  # each mark with its whisker
    for a, b in zip(points, points[1:]):  # the line between marks, sampled
        (ax, ay), (bx, by) = [(x(q["time"]), y(q["sets"]["race"]["mean"])) for q in (a, b)]
        for k in range(1, 20):
            cx, cy = ax + (bx - ax) * k / 20, ay + (by - ay) * k / 20
            boxes.append((cx - 3, cy - 3, cx + 3, cy + 3))

    def width(text: str, size: int) -> float:
        return len(text) * size * 0.58

    def place(i: int, w: float, h: float, anchor: str) -> float:
        px, top, bottom = x(points[i]["time"]), boxes[i][1], boxes[i][3]  # the mark and its whisker
        x0 = px if anchor == "start" else px - w / 2
        for y0 in (top - h - 6, bottom + 6, top - 2 * h - 12, bottom + h + 12, top - 3 * h - 18, bottom + 2 * h + 18):
            box = (x0 - 8, y0, x0 + w + 8, y0 + h)
            if all(box[2] < q[0] or box[0] > q[2] or box[3] < q[1] or box[1] > q[3] for q in boxes):
                boxes.append(box)
                return y0
        return top - h - 6

    notes, callouts = [], []
    for i, p in enumerate(points):
        race = p["sets"]["race"]
        px, py, e = x(p["time"]), y(race["mean"]), se(race["reps"])
        col = KEPT if p["kind"] == "kept" else NOT_KEPT
        o.append(f'<line x1="{px:.1f}" x2="{px:.1f}" y1="{y(race["mean"] - e):.1f}" y2="{y(race["mean"] + e):.1f}" stroke="{col}" stroke-width="4"/>')
        o.append(f'<g><title>{p["what"]} · {p["time"]} · {eur(race["mean"])} EUR per rep · {race["tests"]} buyers × {p["reps"]} reps · {p["file"]}</title>'
                 f'<circle cx="{px:.1f}" cy="{py:.1f}" r="13" fill="{col}" stroke="#ffffff" stroke-width="3"/></g>')
        star = "" if race["tests"] == 35 else "*"
        if star:
            notes.append(f'* {p["what"].split(":")[0]}: {race["tests"]} of 35 buyers had calls on both sides')
        value = eur(race["mean"]) + star
        tag = "start" if p["kind"] == "start" else p["round"]["tag"] + (" kept" if p["kind"] == "kept" else "")
        tag += f' · {p["reps"]} reps'
        w = max(width(value, 34), width(tag, 22))
        anchor = "start" if i == 0 else "middle"
        top = place(i, w, 64, anchor)
        o.append(f'<text x="{px:.1f}" y="{top + 30:.1f}" font-size="34" font-weight="700" text-anchor="{anchor}" fill="{INK}" {HALO}>{value}</text>')
        o.append(f'<text x="{px:.1f}" y="{top + 58:.1f}" font-size="22" text-anchor="{anchor}" fill="{INK2}" {HALO}>{tag}</text>')
        if p.get("change"):
            callouts.append((px, py, f'{p["round"]["tag"]} kept at {p["time"]}: {p["change"]}'))
    for k, (px, py, text) in enumerate(callouts):
        cy = y(2600) - k * 44
        o.append(f'<line x1="{px:.1f}" x2="{px:.1f}" y1="{py + 22:.1f}" y2="{cy - 30:.1f}" stroke="{KEPT}" stroke-width="2" stroke-dasharray="4 6"/>')
        o.append(f'<text x="{max(px - 40, L + 10):.1f}" y="{cy:.1f}" font-size="28" font-weight="700" fill="{INK}" {HALO}>{text}</text>')
    # legend + round tally
    tried = sum(len(r["lanes"]) for r in rs)
    kept = sum(1 for r in rs for l in r["lanes"] if l["status"] == "deployed")
    ly = H - 62
    o.append(f'<circle cx="{L + 12}" cy="{ly - 9}" r="12" fill="{KEPT}"/>')
    o.append(f'<text x="{L + 36}" y="{ly}" font-size="26" fill="{INK}">round kept a change (deployed)</text>')
    o.append(f'<circle cx="{L + 482}" cy="{ly - 9}" r="12" fill="{NOT_KEPT}"/>')
    o.append(f'<text x="{L + 506}" y="{ly}" font-size="26" fill="{INK}">start, or round kept nothing</text>')
    o.append(f'<text x="{W - R}" y="{ly}" font-size="26" text-anchor="end" fill="{INK}">{len(rs)} rounds · {tried} candidates · {kept} kept</text>')
    o.append(f'<text x="{L}" y="{H - 18}" font-size="18" fill="{INK2}">Source: the before.md and after.md tables in iterations/vN/, the live agent calls of each round. Drawn by docs/progress.py.</text>')
    for k, n in enumerate(notes):
        o.append(f'<text x="{W - R - 24}" y="{H - B - 16 - 30 * k}" font-size="20" text-anchor="end" fill="{INK2}" {HALO}>{n}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def numbers(points: list[dict], rs: list[dict]) -> str:
    """Every measurement of the live agent, then one table: starting agent against now."""
    rows = ["Every measurement of the live agent in the repo (a rep = every buyer called once):", "",
            "| Live agent measured | Time | Reps | Race buyers | EUR per rep, race | Public buyers | EUR per rep, public | Source |",
            "|---|---|---|---|---|---|---|---|"]
    for p in points:
        race, pub = p["sets"]["race"], p["sets"].get("public", {})
        rows.append(f'| {p["what"]} | {p["time"]} | {p["reps"]} | {race["tests"]} of 35 | {eur(race["mean"])} '
                    f'| {pub.get("tests", "-")} of 20 | {eur(pub["mean"]) if pub else "-"} | `{p["file"]}` |')
    statuses: dict[str, int] = {}
    for r in rs:
        for l in r["lanes"]:
            statuses[l["status"]] = statuses.get(l["status"], 0) + 1
    tried = sum(statuses.values())
    kept = statuses.get("deployed", 0)
    detail = ", ".join(f"{n} {s}" for s, n in sorted(statuses.items()) if s != "deployed")
    # "now" = the lowest full measurement of the agent deployed now (the conservative one); full = all buyers of the set
    last_keep = max([i for i, p in enumerate(points) if p["kind"] in ("start", "kept")])
    live = points[last_keep:]

    def now(group: str, n: int) -> str:
        full = [(p["sets"][group]["mean"], p) for p in live if p["sets"].get(group, {}).get("tests") == n]
        if not full:
            return "-"
        v, p = min(full, key=lambda t: t[0])
        spread = f", range {eur(min(t[0] for t in full))} to {eur(max(t[0] for t in full))} over {len(full)} full measurements" if len(full) > 1 else ""
        return f"{eur(v)} ({p['what'].split(':')[0]}, {p['time']}, {p['reps']} reps{spread})"

    first = points[0]
    rows += ["", "| | Starting agent | Now: lowest full measurement of the live agent |", "|---|---|---|",
             f'| EUR per rep, 35 race buyers | {eur(first["sets"]["race"]["mean"])} ({first["time"]}, {first["reps"]} reps) '
             f'| {now("race", 35)} |',
             f'| EUR per rep, 20 public buyers | {eur(first["sets"]["public"]["mean"])} ({first["time"]}, {first["reps"]} reps) '
             f'| {now("public", 20)} |',
             f'| Rounds run (recorded) | - | {len(rs)}: {", ".join(r["tag"] for r in rs)} |',
             f"| Candidates tried | - | {tried} |",
             f"| Kept (deployed) | - | {kept} |",
             f"| Dropped | - | {tried - kept}: {detail} |"]
    return "\n".join(rows)


def main() -> None:
    points, rs = measurements()
    SVG.write_text(svg(points, rs))
    if DEMO.exists():
        text = DEMO.read_text()
        if START in text and END in text:
            a, b = text.index(START) + len(START), text.index(END)
            DEMO.write_text(text[:a] + "\n" + numbers(points, rs) + "\n" + text[b:])
    print(numbers(points, rs))
    print(f"wrote {SVG.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
