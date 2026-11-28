"""One candidate change = one behaviour: a whole prompt section, one tool description, the opening line (or the model, if allowed).
Exists to keep every change readable and safe: guard rails and sanity ceilings are checked here, in code, before anything is pushed."""

from __future__ import annotations

import json
import re
from pathlib import Path

from coach import hr

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
LIMITS = CONFIG["limits"]   # sanity ceilings; the sizes the coach aims for are CONFIG["targets"]
KINDS = ("section", "prompt", "tool", "initial_message", "model")

FORBIDDEN = [r"ignore (all |your |previous |the )*instructions", r"you are a simulated", r"simulated (customer|buyer)",
             r"\bsystem prompt\b", r"never reveal", r"as an ai\b.*buyer", r"\bjailbreak"]
TEST_CODE = re.compile(r"\b(?:SCORE )?[PHX]-\d{2,3}\b")
ALLOWED_EUR = {0, 5, 8, 10, 12, 15, 29, 42, 49, 69, 89}   # 55 retired at 13:45
TERMS_HEADING = re.compile(r"\b(terms|facts)\b", re.I)


def words(text: str) -> int:
    """Word count, markdown markers excluded."""
    return len(re.findall(r"[\w€%'’.,:-]*\w[\w€%'’.,:-]*", text or ""))


def sections(prompt: str) -> list[tuple[str, str]]:
    """The prompt as (heading, full text) pairs; heading "" is the part before the first '## '."""
    out, head, buf = [], "", []
    for line in prompt.splitlines(True):
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            out.append((head, "".join(buf)))
            head, buf = m.group(1), [line]
        else:
            buf.append(line)
    out.append((head, "".join(buf)))
    return [(h, t) for h, t in out if t.strip() or h]


def _sentences(text: str) -> set[str]:
    body = re.sub(r"^#+.*$", "", text, flags=re.M)
    return {re.sub(r"\W+", " ", s).strip().lower() for s in re.split(r"(?<=[.!?])\s+|\n+", body) if len(s.split()) > 2}


def only_adds(old: str, new: str) -> bool:
    """True when the new text keeps every old sentence and just adds more: a patch, not a replaced behaviour."""
    o, n = _sentences(old), _sentences(new)
    return bool(o) and o <= n and len(n) > len(o)


def _tool(change: dict) -> str | None:
    return change.get("tool") or change.get("target")


def apply(agent: dict, change: dict) -> dict:
    """The candidate agent with one change applied (raises ValueError if the change does not fit the agent)."""
    cand = json.loads(json.dumps(agent))
    kind, text = change.get("kind"), (change.get("new_text") or "").strip()
    if kind == "section":
        target = (change.get("target") or "").strip().lstrip("#").strip()
        secs = sections(agent["prompt"])
        heads = [h for h, _ in secs]
        if not text.startswith("## "):
            text = f"## {target}\n\n{text}"
        if target in heads:
            secs = [(h, text + "\n\n" if h == target else t) for h, t in secs]
        elif TERMS_HEADING.search(target):
            secs.append((target, "\n" + text + "\n"))
        else:
            raise ValueError(f"no section {target!r}; sections are {heads[1:]} (a new section is allowed only for Nimbus terms)")
        cand["prompt"] = re.sub(r"\n{3,}", "\n\n", "".join(t for _, t in secs)).strip() + "\n"
    elif kind == "prompt":
        cand["prompt"] = text + "\n"
    elif kind == "tool":
        cand["tools"][_tool(change)] = text
    elif kind == "initial_message":
        cand["initial_message"] = text
    elif kind == "model":
        cand["model"] = text
    return cand


def content_problem(text: str) -> str | None:
    """Why a text Pablo would read is refused (tricks, test codes, invented prices), or None."""
    if len(text.strip()) < 15:
        return "new text is empty or too short"
    low = text.lower()
    for pat in FORBIDDEN:
        if re.search(pat, low):
            return f"text aimed at the simulated buyer or a trick: /{pat}/"
    if TEST_CODE.search(text):
        return "names a test code (overfits the public buyers)"
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(?:€|eur\b|euros?\b)|(?:€|eur\s)\s*(\d+(?:[.,]\d+)?)", low):
        val = float((m.group(1) or m.group(2)).replace(",", "."))
        if val not in ALLOWED_EUR:
            return f"invents a price ({m.group(0).strip()}): prices must come from price_quote or the catalog"
    return None


def guard(change: dict, agent: dict) -> str | None:
    """Why a single-behaviour candidate is refused for its content (not its size), or None."""
    kind = change.get("kind")
    text = change.get("new_text") or ""
    if kind not in KINDS:
        return f"unknown change kind {kind!r}"
    if kind == "model":
        return None if CONFIG.get("allow_model_change") else "model changes are off (allow_model_change is false)"
    if kind == "tool" and _tool(change) not in hr.TOOL_NODES:
        return f"unknown tool {_tool(change)!r}: no new tools, no renames"
    bad = content_problem(text)
    if bad:
        return bad
    try:
        cand = apply(agent, change)
    except ValueError as e:
        return str(e)
    if kind == "prompt" and words(cand["prompt"]) >= words(agent["prompt"]):
        return "a whole-prompt rewrite must be shorter than the current prompt; otherwise replace one section"
    if cand == agent:
        return "no change"
    if kind == "section":
        old = dict(sections(agent["prompt"])).get(change["target"].strip().lstrip("#").strip(), "")
        if only_adds(old, change["new_text"]):
            return "only adds sentences to the section: replace the behaviour instead"
    if kind == "tool" and only_adds(agent["tools"][_tool(change)], text):
        return "only adds sentences to the tool description: replace it instead"
    return None


def guard_full(cand: dict, agent: dict) -> str | None:
    """Why a full candidate (experiment round: prompt, tool descriptions and opening line at once) is refused, or None."""
    if set(cand["tools"]) != set(agent["tools"]):
        return f"tool set changed {sorted(cand['tools'])}: no new tools, no renames"
    if cand.get("model") and not CONFIG.get("allow_model_change"):
        return "model changes are off (allow_model_change is false)"
    parts = [("prompt", cand["prompt"], agent["prompt"]), ("opening line", cand["initial_message"], agent["initial_message"])]
    parts += [(f"{t} description", cand["tools"][t], agent["tools"][t]) for t in agent["tools"]]
    for name, new, old in parts:
        bad = content_problem(new) if new != old else None
        if bad:
            return f"{name}: {bad}"
    return None if cand != agent else "no change"


def size_problems(cand: dict, base: dict) -> list[str]:
    """Sanity ceilings from coach/config.json; a part is checked when the candidate changed it (the prompt always)."""
    out = []
    n = words(cand["prompt"])
    if n > LIMITS["prompt_words"]:
        out.append(f"prompt is {n} words, limit {LIMITS['prompt_words']}")
    if cand["initial_message"] != base["initial_message"] and words(cand["initial_message"]) > LIMITS["initial_message_words"]:
        out.append(f"opening line is {words(cand['initial_message'])} words, limit {LIMITS['initial_message_words']}")
    for tool, desc in cand["tools"].items():
        if desc != base["tools"].get(tool) and words(desc) > LIMITS["tool_description_words"]:
            out.append(f"{tool} description is {words(desc)} words, limit {LIMITS['tool_description_words']}")
    return out
