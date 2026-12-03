#!/usr/bin/env python3
"""Compare a cut with the reference reel's measured numbers. Free: run it on edit.json before spending.

  check.py <edit.json>      the plan: shot lengths, the rewind, the lines, the real ending
  check.py <final.mp4>      the finished file: length and cut rate from the picture, and whether it will
                            play smoothly (even frame timing, a soundtrack with no holes)
  check.py <final.mp4> --edit edit.json
                            also: is every cut in the picture where the plan put it? Catches a picture
                            that has slid against its sound and captions.
  check.py <either> --seconds 25
                            a short cut: the same pace, with the counts scaled down to that length. An end
                            card may stand in for the real ending.

The targets were measured shot by shot on the reference (64.1 s, 55 shots, 3.7M views) with rea-video;
references/breakdown.md has the full table. Exit code 1 when a check fails.
"""
import json
import os
import re
import subprocess
import sys

REF = {
    "length": (55.0, 75.0, 64.1),        # seconds: allowed range, reference
    "shots": (42, 70, 55),
    "mean_shot": (0.95, 1.5, 1.17),      # seconds
    "longest_shot": (0.0, 3.2, 2.68),
    "cuts_per_min": (42.0, 60.0, 50.5),
    "first_line_by": 0.5,                # a voice inside the first half second
    "rewind_at": (4.0, 8.5, 5.9),
    "lines": (12, 24, 19),
    "words_per_line": 10,                # the longest line in the reference is 10 words, over two shots
    "words_total": (50, 115, 87),
    "real_tail": (5.0, 9.5, 7.2),        # seconds of real footage at the end
    "real_clips": 3,                     # at least (the reference has 5)
    "stills_share": 0.2,                 # at most (the reference: 12% of the length is stills)
}


SHORT = False


def short_cut(seconds):
    """Scale the counts to a shorter video. The pace (shot length, cuts a minute) stays the reference's."""
    global SHORT
    SHORT = True
    k = seconds / 64.1
    REF["length"] = (round(seconds * 0.85, 1), round(seconds * 1.15, 1), seconds)
    REF["shots"] = (int(42 * k), int(70 * k) + 1, round(55 * k))
    REF["lines"] = (max(4, int(12 * k)), int(24 * k) + 3, round(19 * k))
    REF["words_total"] = (int(50 * k), int(115 * k) + 8, round(87 * k))
    REF["rewind_at"] = (2.5, 7.5, round(min(5.9, max(3.0, 5.9 * k * 2)), 1))
    REF["stills_share"] = 0.3


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


class Report:
    def __init__(self):
        self.failed = 0

    def row(self, ok, name, got, want):
        self.failed += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'}  {name:<24} {got:<22} {want}")

    def rng(self, name, v, key, unit=""):
        lo, hi, ref = REF[key]
        self.row(lo <= v <= hi, name, f"{v:.2f}{unit}" if isinstance(v, float) else f"{v}{unit}",
                 f"{lo}-{hi}{unit} (reference {ref}{unit})")


def check_edit(path):
    base = os.path.dirname(os.path.abspath(path))
    spec = json.load(open(path))
    shots, r, t = spec["shots"], Report(), 0.0
    rows, unknown = [], 0
    for n, s in enumerate(shots):
        if s.get("rewind"):
            d = float(s.get("dur", 1.6))
        elif "image" in s or "card" in s:
            d = float(s.get("dur", 1.5))
        elif "dur" in s:
            d = float(s["dur"])
        elif "trim" in s:
            d = float(s["trim"][1]) - float(s["trim"][0])
        else:
            f = s["clip"] if os.path.isabs(s["clip"]) else os.path.join(base, s["clip"])
            d = probe(f) if os.path.exists(f) else None
            if d is None:
                unknown += 1
                d = 5.0
        rows.append((n, s, t, d))
        t += d
    total = t
    if unknown:
        print(f"note: {unknown} clips have no \"trim\" or \"dur\" and are not on disk yet; counted as 5 s each")
    r.rng("length", total, "length", " s")
    r.rng("shots", len(shots), "shots")
    r.rng("average shot", total / len(shots), "mean_shot", " s")
    longest = max(rows, key=lambda x: x[3])
    r.row(longest[3] <= REF["longest_shot"][1], "longest shot", f"{longest[3]:.2f} s (shot {longest[0] + 1})",
          f"at most {REF['longest_shot'][1]} s (reference {REF['longest_shot'][2]} s)")
    r.rng("cuts per minute", (len(shots) - 1) / total * 60, "cuts_per_min")

    first = rows[0][1]
    r.row(bool(first.get("say")) and not first.get("rewind"), "opens on a spoken line",
          "yes" if first.get("say") else "no", "the climax line in the first half second")
    rw = [x for x in rows if x[1].get("rewind")]
    lo, hi, ref = REF["rewind_at"]
    r.row(len(rw) == 1 and lo <= rw[0][2] <= hi, "rewind", f"{len(rw)} at {rw[0][2]:.1f} s" if rw else "none",
          f"one, {lo}-{hi} s in (reference {ref} s)")

    left = [x[0] + 1 for x in rows if "<" in json.dumps({k: v for k, v in x[1].items() if k not in ("n", "beat")})]
    r.row(not left, "placeholders", f"{len(left)} shots" + (f" ({', '.join(map(str, left[:6]))}...)" if left else ""),
          "none left: every <...> replaced with your line or file")
    # A shot that plays another clip's sound is the tail of that line, not a new one.
    said = [x for x in rows if (x[1].get("say") or "").strip() and not x[1].get("sound")]
    words = lambda text: len(re.findall(r"[A-Za-z0-9$']+", re.sub(r"<[^>]*>", "two words", text)))
    counts = [words(x[1]["say"]) for x in said]
    r.rng("spoken lines", len(said), "lines")
    worst = max(zip(counts, said), key=lambda z: z[0]) if said else (0, None)
    r.row(worst[0] <= REF["words_per_line"], "longest line", f"{worst[0]} words" + (f" (shot {worst[1][0] + 1})" if said else ""),
          f"at most {REF['words_per_line']} words")
    r.rng("words in all", sum(counts), "words_total")

    tail = []
    for x in reversed(rows):
        if x[1].get("real"):
            tail.append(x)
        else:
            break
    tail_len = sum(x[3] for x in tail)
    lo, hi, ref = REF["real_tail"]
    last = rows[-1][1]
    if SHORT and not tail:
        card = ("image" in last or "card" in last) and not last.get("say")
        r.row(card, "ending", "an end card" if card else "no end card, no real footage",
              "real footage, or one closing picture with no dialogue")
    elif SHORT:
        r.row(tail_len >= 2.0, "real ending", f"{tail_len:.1f} s, {len(tail)} clips", "2 s or more of real footage")
    else:
        r.row(lo <= tail_len <= hi and len(tail) >= REF["real_clips"], "real ending",
              f"{tail_len:.1f} s, {len(tail)} clips", f"{lo}-{hi} s, {REF['real_clips']}+ clips (reference {ref} s, 5 clips)")
    r.row(not any(x[1].get("say") for x in tail), "real ending is silent", "yes" if not any(x[1].get("say") for x in tail) else "no",
          "no dialogue, music only")
    stills = sum(x[3] for x in rows if "image" in x[1]) / total
    stills = sum(x[3] for x in rows[:-1] if "image" in x[1]) / total if SHORT else stills   # not the end card
    r.row(stills <= REF["stills_share"], "stills", f"{stills * 100:.0f}% of the length",
          f"at most {REF['stills_share'] * 100:.0f}% (reference 12%)")
    mu = spec.get("music") or {}
    r.row(bool(mu.get("file")), "music", "yes" if mu.get("file") else "none", "one track, in on the rewind, up for the real ending")
    return r.failed


def planned_cuts(edit, fps):
    """Where the plan puts each cut, and the stretch a rewind covers (its flashes are cuts of their own)."""
    spec = json.load(open(edit))
    base = os.path.dirname(os.path.abspath(edit))
    t, cuts, rewinds = 0.0, [], []
    for s in spec["shots"]:
        if s.get("rewind"):
            d = float(s.get("dur", 1.6))
        elif "image" in s or "card" in s:
            d = float(s.get("dur", 1.5))
        elif "dur" in s:
            d = float(s["dur"])
        elif "trim" in s:
            d = float(s["trim"][1]) - float(s["trim"][0])
        else:
            f = s["clip"] if os.path.isabs(s["clip"]) else os.path.join(base, s["clip"])
            d = probe(f) or 5.0
        d = max(1, round(d * fps)) / fps
        if s.get("rewind"):
            rewinds.append((t, t + d))
        cuts.append(t)
        t += d
    return cuts[1:], rewinds


def check_video(path, edit=None):
    r = Report()
    total = probe(path)
    if total is None:
        sys.exit(f"cannot read {path}")
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", "select='gt(scene,0.28)',showinfo", "-an",
                        "-f", "null", "-"], capture_output=True, text=True)
    cuts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", p.stderr)]
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] >= 0.15]   # a rewind fires many times
    shots = len(cuts) + 1
    r.rng("length", total, "length", " s")
    r.rng("shots (detected)", shots, "shots")
    # Cuts inside one clip (a jump cut, a line then its reaction) do not show in the picture, so a finished
    # file is allowed to read up to a quarter slower than the plan. Check the plan for the true pace.
    lo, hi, ref = REF["mean_shot"]
    mean = total / shots
    r.row(lo <= mean <= hi * 1.33, "average shot", f"{mean:.2f} s", f"{lo}-{hi * 1.33:.2f} s seen (reference {ref} s)")
    lo, hi, ref = REF["cuts_per_min"]
    cpm = len(cuts) / total * 60
    r.row(lo * 0.75 <= cpm <= hi, "cuts per minute", f"{cpm:.2f}", f"{lo * 0.75:.0f}-{hi:.0f} seen (reference {ref})")
    print("note: counted from the picture; cuts between similar shots are missed, so the true pace is a little faster.")

    # Will it play smoothly? Uneven frame timing and holes in the soundtrack are what make a player stall.
    def stream(sel, entries):
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", entries,
                            "-of", "csv=p=0", path], capture_output=True, text=True)
        return o.stdout.strip()
    rates = stream("v:0", "stream=r_frame_rate,avg_frame_rate").split("\n")[0].split(",")
    if edit:
        try:
            a, b = rates[0].split("/")
            fps = round(float(a) / float(b))
        except (ValueError, ZeroDivisionError, IndexError):
            fps = 24
        plan, rewinds = planned_cuts(edit, fps)
        stray = [c for c in cuts if not any(a - 0.1 <= c <= b + 0.1 for a, b in rewinds)
                 and min((abs(c - p) for p in plan), default=9) > 0.13]
        r.row(len(stray) <= 1, "cuts where planned", "yes" if len(stray) <= 1 else
              f"{len(stray)} of {len(cuts)} are not (first at {stray[0]:.2f} s)",
              "each cut in the picture within a few frames of the plan")
    r.row(len(rates) == 2 and rates[0] == rates[1], "frame timing", "even" if len(rates) == 2 and rates[0] == rates[1]
          else f"uneven ({' vs '.join(rates)})", "the same frame rate throughout")
    pts = [float(x.split(",")[0]) for x in stream("a:0", "packet=pts_time").split("\n") if x.strip(",")]
    holes = [(a, b) for a, b in zip(pts, pts[1:]) if b - a > 0.06]
    end = pts[-1] if pts else 0.0
    r.row(bool(pts) and not holes and end > total - 0.2, "soundtrack",
          "none" if not pts else f"{len(holes)} holes, first at {holes[0][0]:.1f} s" if holes
          else f"ends at {end:.1f} s" if end <= total - 0.2 else "continuous",
          "continuous from the first frame to the last")
    return r.failed


if __name__ == "__main__":
    args = sys.argv[1:]
    edit = None
    if "--seconds" in args:
        i = args.index("--seconds")
        short_cut(float(args[i + 1]))
        del args[i:i + 2]
    if "--edit" in args:
        i = args.index("--edit")
        edit = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    target = args[0]
    failed = check_edit(target) if target.endswith(".json") else check_video(target, edit)
    print("\nall checks pass" if not failed else f"\n{failed} to fix before spending")
    sys.exit(1 if failed else 0)
