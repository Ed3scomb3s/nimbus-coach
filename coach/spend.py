"""Adds up what the coach's Claude calls cost (diagnosis via claude -p, judge via the API) in runs/spend.jsonl.
Exists so an unattended loop cannot run up the API bill: past budget_usd (coach/config.json) the loop stops with an ALERT file."""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "runs" / "spend.jsonl"
_lock = threading.Lock()


def add(usd: float, what: str) -> None:
    """Record one call's cost."""
    with _lock:
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps({"at": time.strftime("%H:%M:%S"), "usd": round(usd or 0, 6), "what": what}) + "\n")


def judge_cost(usage: dict) -> float:
    """USD of one judge call from its token usage."""
    p = CONFIG["judge_usd_per_mtok"]
    inp = usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0) + usage.get("cache_read_input_tokens", 0)
    return (inp * p["input"] + usage.get("output_tokens", 0) * p["output"]) / 1e6


def total() -> float:
    """USD spent so far."""
    if not LOG.exists():
        return 0.0
    return round(sum(json.loads(line)["usd"] for line in LOG.read_text().splitlines() if line.strip()), 4)


def over_budget() -> str | None:
    """None while under budget_usd; else the ALERT text (also written to ALERT)."""
    spent = total()
    if spent < CONFIG["budget_usd"]:
        return None
    text = f"{time.strftime('%H:%M')} coach stopped: Claude spend {spent:.2f} USD reached budget_usd {CONFIG['budget_usd']}\n"
    (ROOT / "ALERT").write_text(text)
    return text.strip()
