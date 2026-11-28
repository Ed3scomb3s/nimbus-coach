"""Replay one round of the loop's own log as a video, for the demo's screen capture.

  uv run --with pillow python docs/replay.py --log runs/loop.log --round v4 --speed 20 --out docs/loop-round.mp4

Reads only the log: the lines between the round's '=== round start' and '=== round end', shown at the time they were
written, `speed` times faster. Lines without a time (CHANGELOG entries, git output) keep the time of the line before.
The first frames say what it is. Needs ffmpeg on the PATH; frames are piped to it, nothing else is written.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 10
KEY_ROWS = 12
BG, FG, DIM, HI, BAD, CLOCK = (17, 17, 17), (225, 225, 225), (130, 130, 130), (110, 180, 255), (255, 170, 90), (255, 255, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
HIGHLIGHT = re.compile(r"^why: |diagnosis: |heat 1: z|at \d+ reps:|bench moved|preflight|^## v|WATCHDOG|deployed|keep|remote moved|=== round")
CALL = re.compile(r"^\d\d:\d\d:\d\d\s{2,}\S+ r\d+: ")


def seconds(hms: str) -> int:
    h, m, s = map(int, hms.split(":"))
    return h * 3600 + m * 60 + s


def round_lines(log: Path, tag: str) -> list[tuple[int, str]]:
    """(time in s, line) of the first complete round whose lines name `tag` (e.g. 'v4: ')."""
    lines = log.read_text(errors="replace").splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith("=== round start")]
    for i in starts:
        end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("=== round end")), None)
        if end is None:
            continue
        block = lines[i:end + 1]
        if not any(l.startswith(f"## {tag} ·") for l in block):  # complete: the round wrote its CHANGELOG
            continue
        out, t = [], seconds(re.search(r"(\d\d:\d\d:\d\d)", block[0]).group(1))
        for l in block:
            m = re.match(r"^(\d\d:\d\d:\d\d) ", l) or re.match(r"^=== round \w+ (\d\d:\d\d:\d\d)", l)
            if m:
                t = seconds(m.group(1))
            out.append((t, l))
        return out
    raise SystemExit(f"no complete round {tag} in {log}")


def hm(s: int) -> str:
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True, type=Path)
    ap.add_argument("--round", default="v4")
    ap.add_argument("--speed", type=float, default=20)
    ap.add_argument("--date", default="28 Nov")
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "loop-round.mp4")
    a = ap.parse_args()
    lines = round_lines(a.log, a.round)
    t0, t1 = lines[0][0], lines[-1][0]
    title = f"replay of round {a.round}, {a.date}, {hm(t0)} to {hm(t1)}, {a.speed:g}x"
    font, small, big = ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT, 22), ImageFont.truetype(FONT, 44)
    cols = (W - 40) // 10
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "30",
                           "-preset", "veryfast", "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE)

    def frame(img: Image.Image, n: int) -> None:
        data = img.tobytes()
        for _ in range(n):
            ff.stdin.write(data)

    card = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(card)
    d.text((W // 2, H // 2 - 40), title, font=big, fill=CLOCK, anchor="mm")
    d.text((W // 2, H // 2 + 30), f"the coach's own log, runs/loop.log, {len(lines)} lines", font=small, fill=DIM, anchor="mm")
    frame(card, FPS * 4)

    step = a.speed / FPS  # log seconds per frame
    shown, k, now = [], 0, float(t0)
    while now <= t1 + step:
        while k < len(lines) and lines[k][0] <= now:
            shown.append(lines[k][1])
            k += 1
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, 44), fill=(34, 34, 34))
        d.text((20, 12), title, font=small, fill=DIM)
        clock = int(now)
        d.text((W - 20, 12), f"{clock // 3600:02d}:{clock % 3600 // 60:02d}:{clock % 60:02d}", font=small, fill=CLOCK, anchor="ra")
        # top: the decisions so far stay pinned (they would scroll away at this speed); bottom: every line as it comes
        key = [l for l in shown if HIGHLIGHT.search(l) or "WATCHDOG" in l]
        d.text((20, 52), "key lines", font=small, fill=DIM)
        y = 80
        for line in key[-KEY_ROWS:]:
            d.text((20, y), line[:cols], font=font, fill=BAD if "WATCHDOG" in line or "failed" in line else HI)
            y += 22
        top = 80 + KEY_ROWS * 22 + 8
        d.line((0, top, W, top), fill=(60, 60, 60), width=2)
        d.text((20, top + 6), "every line", font=small, fill=DIM)
        y = top + 34
        for line in shown[-((H - y) // 22):]:
            col = BAD if "WATCHDOG" in line or "failed" in line else HI if HIGHLIGHT.search(line) else DIM if CALL.match(line) else FG
            d.text((20, y), line[:cols], font=font, fill=col)
            y += 22
        frame(img, 1)
        now += step
    frame(img, FPS * 4)  # hold the last frame
    ff.stdin.close()
    ff.wait()
    print(f"wrote {a.out}: {title}, {len(lines)} lines")


if __name__ == "__main__":
    main()
