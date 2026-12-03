#!/usr/bin/env python3
"""Check a Selfie Cam (UGC phone review) ad against the skill's rules. Free: run it on the plans before spending, and on the cut.

  check.py <plan.json>        a Revana plan (product, frames or clips): every clip prompt carries the house look,
                              the right sound, no text in the picture; first frame and reference media never
                              mixed; adults only; 9:16; what each clip will cost
  check.py <edit.json>        the cut plan: length, pace, the hook in the first second, short lines, the product
                              where the format puts it, no music unless asked
  check.py <final.mp4>        the finished file: length, cut rate from the picture, loudness near -14 LUFS,
                              and whether it will play smoothly (even frame timing, a soundtrack with no holes)
  check.py <final.mp4> --edit edit.json
                              also: is every cut in the picture where the plan put it?
  check.py <either> --seconds 20
                              another target length: the pace stays the same.

"$UPLOAD:frames/f1.png" in a plan is a file the proof runner uploads before that job runs; it is not a
leftover placeholder. Exit code 1 when a check fails.
"""
import json
import os
import re
import subprocess
import sys

# ---- the format (the only part that differs between the Revana ad skills) ----
TALK = True                      # lines spoken in the clips
HOUSE = ["phone front camera", "selfie"]       # every clip prompt opens with the look line
CLIP_MUST = ["handheld"]
BANNED = ["clinically", "cure", "guaranteed", "doctor", "miracle", "fda", "lose weight", "real customer", "#1 rated"]
EDIT_MUST = [("punch", "a jump cut", "one shot with \"punch\" (a jump-cut zoom): the UGC tell")]
RULES = {
    "length": (9.0, 30.0),       # seconds; 12-20 s is the sweet spot
    "shot": (0.9, 4.5),          # one thought a shot, jump cuts between
    "mean_shot": (1.2, 3.8),
    "hook_by": 0.8,              # a phone review starts talking at once
    "words_per_line": 12,
    "words_per_second": 3.8,
    "product_from": 0.5,         # the product is in hand all along; the verdict on it lands in the second half
    "lufs": (-16.0, -12.0),
    "clip_seconds": (4, 15),
    "hold_seen": 5.0,
}
# ------------------------------------------------------------------------------

NO_TEXT = ["no on-screen text", "no text"]
MINOR = re.compile(r"\b(teen|teenage|teenager|child|kid|boy|girl|schoolgirl|schoolboy|minor|"
                   r"1[0-7][- ]year[- ]old|aged? 1[0-7])\b", re.I)
ADULT_OK = re.compile(r"\b(young (wo)?man|young adult|1[89]|[2-9][0-9])\b", re.I)


def length_target(seconds):
    RULES["length"] = (round(seconds * 0.8, 1), round(seconds * 1.15, 1))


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
        print(f"{'ok  ' if ok else 'FAIL'}  {name:<24} {got:<26} {want}")


def show(xs):
    return "none" if not xs else f"{len(xs)}: {', '.join(xs[:4])}" + ("..." if len(xs) > 4 else "")


# ---------- plan.json (the Revana jobs) ----------
def check_plan(path, spec):
    r = Report()
    jobs = spec.get("jobs", [])
    r.row(bool(jobs), "jobs", f"{len(jobs)}", "at least one")
    clip_cost, clip_secs = 0.0, 0
    leftovers, mixed, ratio, house, one, voice, text, audio, minors, dur, quiet, banned, extra, nores = \
        ([] for _ in range(14))
    for j in jobs:
        req = j.get("request", {})
        model, inp = req.get("model", ""), req.get("input", {})
        prompt = inp.get("prompt", "")
        low = prompt.lower()
        name = j.get("name", "?")
        if "<" in json.dumps(req):
            leftovers.append(name)
        if MINOR.search(prompt) and not ADULT_OK.search(prompt):
            minors.append(name)
        if any(b in low for b in BANNED):
            banned.append(name)
        if not model.startswith("seedance"):
            if inp.get("aspect_ratio") not in (None, "9:16", "1:1", "16:9", "4:5", "3:4"):
                ratio.append(name)
            continue
        refs = [k for k in ("image_urls", "reference_images", "video_urls", "reference_videos", "audio_urls",
                            "reference_audios") if inp.get(k)]
        if inp.get("image_url") and refs:
            mixed.append(name)
        if inp.get("aspect_ratio") != "9:16":
            ratio.append(name)
        if inp.get("resolution") not in ("480p", "720p", "1080p"):
            nores.append(name)
        if not all(w in low for w in HOUSE):
            house.append(name)
        if not any(w in low for w in NO_TEXT):
            text.append(name)
        if any(w not in low for w in CLIP_MUST):
            extra.append(name)
        if not inp.get("audio"):
            audio.append(name)
        says = '"' in prompt or "\u201c" in prompt
        if TALK and says:
            if "one speaker only" not in low:
                one.append(name)
            if not re.search(r"the speaker is [^.]+voice", prompt, re.I):
                voice.append(name)
        if not TALK and (says or "no dialogue" not in low):
            quiet.append(name)
        d = int(inp.get("duration") or 5)
        if not RULES["clip_seconds"][0] <= d <= RULES["clip_seconds"][1]:
            dur.append(name)
        clip_secs += d
        rate = {"480p": 0.11, "720p": 0.25, "1080p": 0.62}.get(inp.get("resolution", "720p"), 0.25)
        clip_cost += d * rate
    r.row(not leftovers, "placeholders", show(leftovers), "every <...> replaced")
    r.row(not minors, "adults only", show(minors), "every person 18+ (cast a teen as a young adult)")
    r.row(not banned, "no made-up claims", show(banned), "none of: " + ", ".join(BANNED[:5]) + (" ..." if len(BANNED) > 5 else ""))
    r.row(not mixed, "first frame vs refs", show(mixed), "image_url never with reference images/video/audio")
    r.row(not ratio, "format", show(ratio), "clips 9:16 (stills 9:16, 4:5 or 1:1)")
    r.row(not nores, "resolution", show(nores), "480p (draft) or 720p, set on every clip")
    r.row(not house, "house look line", show(house), "every clip opens with the look line (references/look.md)")
    r.row(not extra, "format words", show(extra), "every clip says: " + "; ".join(CLIP_MUST) if CLIP_MUST else "-")
    r.row(not text, "no text in picture", show(text), "\"No on-screen text\" in every clip")
    r.row(not audio, "sound on", show(audio), "audio: true on every clip (the sound is half this format)")
    if TALK:
        r.row(not one, "one speaker", show(one), "\"One speaker only.\" in every clip with a line")
        r.row(not voice, "voice description", show(voice), "\"The speaker is X, <voice>.\" the same every time")
    else:
        r.row(not quiet, "no words", show(quiet), "no quoted lines, and \"No dialogue\" in every clip")
    r.row(not dur, "clip length", show(dur), f"{RULES['clip_seconds'][0]}-{RULES['clip_seconds'][1]} s")
    voices = {}
    for j in jobs:
        for who, desc in re.findall(r"The speaker is (\w+), ([^.]+)\.", j.get("request", {}).get("input", {}).get("prompt", "")):
            voices.setdefault(who, set()).add(desc.strip().lower())
    drift = [w for w, d in voices.items() if len(d) > 1]
    r.row(not drift, "same voice each time", show(drift), "one voice description per person, word for word")
    if clip_secs:
        print(f"note: {clip_secs} s of Seedance, about ${clip_cost:.2f} at list price. revana.py batch quotes the real total.")
    return r.failed


# ---------- edit.json (the cut) ----------
def shot_len(s, base):
    if s.get("rewind"):
        return float(s.get("dur", 1.6))
    if "image" in s or "card" in s:
        return float(s.get("dur", 1.5))
    if "dur" in s:
        return float(s["dur"])
    if "trim" in s:
        return float(s["trim"][1]) - float(s["trim"][0])
    f = s["clip"] if os.path.isabs(s["clip"]) else os.path.join(base, s["clip"])
    return probe(f) if os.path.exists(f) else None


def check_edit(path, spec):
    base = os.path.dirname(os.path.abspath(path))
    shots, r, t = spec["shots"], Report(), 0.0
    rows, unknown = [], 0
    for n, s in enumerate(shots):
        d = shot_len(s, base)
        if d is None:
            unknown += 1
            d = 3.0
        rows.append((n, s, t, d))
        t += d
    total = t
    if unknown:
        print(f"note: {unknown} clips have no \"trim\" or \"dur\" and are not on disk yet; counted as 3 s each")
    lo, hi = RULES["length"]
    r.row(lo <= total <= hi, "length", f"{total:.1f} s", f"{lo}-{hi} s")
    body = rows[:-1] if len(rows) > 1 and ("image" in rows[-1][1] or "card" in rows[-1][1]) else rows
    lo, hi = RULES["shot"]
    long_ = [x for x in body if x[3] > hi + 0.05]
    short_ = [x for x in body if x[3] < lo - 0.05]
    r.row(not long_, "longest shot", f"{max(x[3] for x in rows):.2f} s" + (f" (shot {long_[0][0] + 1})" if long_ else ""),
          f"at most {hi} s")
    r.row(not short_, "shortest shot", f"{min(x[3] for x in rows):.2f} s" + (f" (shot {short_[0][0] + 1})" if short_ else ""),
          f"at least {lo} s, or it reads as a glitch")
    mean = total / len(shots)
    lo, hi = RULES["mean_shot"]
    r.row(lo <= mean <= hi, "average shot", f"{mean:.2f} s ({len(shots)} shots)", f"{lo}-{hi} s")

    # The hook: a line, a hit or a shot marked "hook" inside the first second.
    first = next((x for x in rows if (x[1].get("say") or "").strip() or x[1].get("sfx") or x[1].get("hook")), None)
    opener = first[2] if first else 99
    r.row(opener <= RULES["hook_by"], "hook", f"at {opener:.1f} s" if first else "none",
          f"by {RULES['hook_by']} s: a line, a sound hit or a shot marked \"hook\": true")

    said = [x for x in rows if (x[1].get("say") or "").strip() and not x[1].get("sound")]
    count = lambda text: len(re.findall(r"[A-Za-z0-9$'\u00C0-\u024F]+", text))
    counts = [count(x[1]["say"]) for x in said]
    if TALK:
        worst = max(zip(counts, said), key=lambda z: z[0]) if said else (0, None)
        r.row(worst[0] <= RULES["words_per_line"], "longest line",
              f"{worst[0]} words" + (f" (shot {worst[1][0] + 1})" if said else ""), f"at most {RULES['words_per_line']} words")
        wps = sum(counts) / total if total else 0
        r.row(bool(said) and wps <= RULES["words_per_second"], "talk density", f"{sum(counts)} words, {wps:.1f}/s",
              f"some lines, at most {RULES['words_per_second']}/s")
        bad = [x[0] + 1 for x in said if any(b in x[1]["say"].lower() for b in BANNED)]
        r.row(not bad, "no made-up claims", f"shots {bad}" if bad else "none", "claims come from the user, word for word")
    else:
        r.row(not said, "no words", f"{len(said)} spoken lines" if said else "none", "no dialogue: sound only")
        cap = spec.get("captions")
        r.row(not cap or (cap or {}).get("mode") in (None, "none"), "captions off", "on" if cap and cap.get("mode") not in (None, "none") else "off",
              "\"captions\": null (titles on the end card only)")

    prod = [x for x in rows if x[1].get("product")]
    late = [x for x in prod if x[2] + x[3] > total * RULES["product_from"]]
    r.row(bool(late), "product", f"{len(prod)} shots marked, {len(late)} after {int(RULES['product_from'] * 100)}%" if prod else "no shot marked",
          f"mark product shots \"product\": true; one lands after {int(RULES['product_from'] * 100)}% of the ad")
    for key, label, want in EDIT_MUST:
        r.row(any(x[1].get(key) for x in rows), label, "yes" if any(x[1].get(key) for x in rows) else "missing", want)
    left = [x[0] + 1 for x in rows if "<" in json.dumps(x[1])]
    r.row(not left, "placeholders", f"{len(left)} shots" if left else "none", "every <...> replaced")
    mu = spec.get("music") or {}
    r.row(not mu.get("file") or spec.get("music_asked"), "music", "a track" if mu.get("file") else "none (the clips' own sound)",
          "none unless the user asked (then set \"music_asked\": true)")
    whips = sum(1 for x in rows if x[1].get("whip"))
    r.row(whips <= 1, "hard cuts", f"{whips} whip" + ("s" if whips != 1 else ""), "at most one whip")
    lufs = spec.get("loudness", -14)
    r.row(lufs is not None and -16 <= lufs <= -12, "loudness target", f"{lufs}", "-14 LUFS")
    return r.failed


# ---------- final.mp4 ----------
def planned_cuts(edit, fps):
    spec = json.load(open(edit))
    base = os.path.dirname(os.path.abspath(edit))
    t, cuts = 0.0, []
    for s in spec["shots"]:
        d = shot_len(s, base) or 3.0
        d = max(1, round(d * fps)) / fps
        cuts.append(t)
        t += d
    return cuts[1:]


def check_video(path, edit=None):
    r = Report()
    total = probe(path)
    if total is None:
        sys.exit(f"cannot read {path}")
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", "select='gt(scene,0.28)',showinfo", "-an",
                        "-f", "null", "-"], capture_output=True, text=True)
    cuts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", p.stderr)]
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] >= 0.3]
    lo, hi = RULES["length"]
    r.row(lo <= total <= hi, "length", f"{total:.1f} s", f"{lo}-{hi} s")
    longest = max([b - a for a, b in zip([0.0] + cuts, cuts + [total])])
    r.row(longest <= RULES["hold_seen"], "longest hold (seen)", f"{longest:.1f} s", f"under {RULES['hold_seen']} s, end card included")

    a = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    found = re.findall(r"I:\s+(-?[0-9.]+) LUFS", a)
    lufs = float(found[-1]) if found else None
    lo, hi = RULES["lufs"]
    r.row(lufs is not None and lo <= lufs <= hi, "loudness", f"{lufs} LUFS" if lufs is not None else "no sound",
          f"{lo} to {hi} (target -14)")

    def stream(sel, entries):
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", entries,
                            "-of", "csv=p=0", path], capture_output=True, text=True)
        return o.stdout.strip()
    wh = stream("v:0", "stream=width,height").split("\n")[0].split(",")
    try:
        portrait = abs(int(wh[0]) / int(wh[1]) - 9 / 16) < 0.01
    except (ValueError, IndexError, ZeroDivisionError):
        portrait = False
    r.row(portrait, "format", "x".join(wh), "9:16")
    rates = stream("v:0", "stream=r_frame_rate,avg_frame_rate").split("\n")[0].split(",")
    if edit:
        try:
            x, y = rates[0].split("/")
            fps = round(float(x) / float(y))
        except (ValueError, ZeroDivisionError, IndexError):
            fps = 24
        plan = planned_cuts(edit, fps)
        missing = [q for q in plan if min((abs(c - q) for c in cuts), default=9) > 0.13]
        r.row(len(missing) <= max(1, len(plan) // 3), "cuts where planned", "yes" if not missing else
              f"{len(plan) - len(missing)} of {len(plan)} seen (similar shots can hide a cut)",
              "each planned cut visible within a few frames")
    r.row(len(rates) == 2 and rates[0] == rates[1], "frame timing", "even" if len(rates) == 2 and rates[0] == rates[1]
          else f"uneven ({' vs '.join(rates)})", "the same frame rate throughout")
    pts = [float(x.split(",")[0]) for x in stream("a:0", "packet=pts_time").split("\n") if x.strip(",")]
    holes = [(x, y) for x, y in zip(pts, pts[1:]) if y - x > 0.06]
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
        length_target(float(args[i + 1]))
        del args[i:i + 2]
    if "--edit" in args:
        i = args.index("--edit")
        edit = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    target = args[0]
    if target.endswith(".json"):
        spec = json.load(open(target))
        failed = check_plan(target, spec) if "jobs" in spec else check_edit(target, spec)
    else:
        failed = check_video(target, edit)
    print("\nall checks pass" if not failed else f"\n{failed} to fix" + (" before spending" if target.endswith(".json") else ""))
    sys.exit(1 if failed else 0)
