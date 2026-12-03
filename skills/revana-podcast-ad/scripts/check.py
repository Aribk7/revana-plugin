#!/usr/bin/env python3
"""Check a podcast ad against the skill's rules. Free: run it on the plans before spending, and on the cut.

  check.py <plan.json>        a Revana plan (cast, frames or clips): every clip prompt carries the house look,
                              one speaker, the voice, no text; first frame and reference media never mixed;
                              adults only; 9:16; what each clip will cost
  check.py <edit.json>        the cut plan: length, pace, the first line early, short
                              lines, the product in the last third, no music unless asked
  check.py <final.mp4>        the finished file: length, cut rate from the picture, loudness near -14 LUFS,
                              and whether it will play smoothly (even frame timing, a soundtrack with no holes)
  check.py <final.mp4> --edit edit.json
                              also: is every cut in the picture where the plan put it?
  check.py <either> --seconds 30
                              another target length (10-60 s): the pace stays the same.

Exit code 1 when a check fails.
"""
import json
import os
import re
import subprocess
import sys

RULES = {
    "length": (12.0, 35.0),        # seconds
    "shot": (1.2, 4.5),            # a podcast cut holds the speaker for the whole thought
    "mean_shot": (1.8, 4.4),  # one line a shot: a 10-word line needs ~4 s
    "first_line_by": 1.0,          # a podcast clip starts mid-conversation: a voice in the first second
    "words_per_line": 14,
    "words_per_second": 3.6,       # podcasts are talky; still leave a beat for the reaction
    "product_from": 0.35,          # the product comes up naturally after the hook, never in the first line
    "lufs": (-16.0, -12.0),
    "clip_seconds": (4, 15),
}
HOUSE = ["podcast studio", "cinema camera"]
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


# ---------- plan.json (the Revana jobs) ----------
def check_plan(path, spec):
    r = Report()
    jobs = spec.get("jobs", [])
    r.row(bool(jobs), "jobs", f"{len(jobs)}", "at least one")
    clip_cost, clip_secs = 0.0, 0
    leftovers, mixed, ratio, house, one, voice, text, audio, minors, dur = ([] for _ in range(10))
    for j in jobs:
        req = j.get("request", {})
        model, inp = req.get("model", ""), req.get("input", {})
        prompt = inp.get("prompt", "")
        name = j.get("name", "?")
        if "<" in json.dumps(req):
            leftovers.append(name)
        if MINOR.search(prompt) and not ADULT_OK.search(prompt):
            minors.append(name)
        if not model.startswith("seedance"):
            if inp.get("aspect_ratio") not in (None, "9:16", "1:1", "16:9", "4:5", "3:4"):
                ratio.append(name)
            continue
        low = prompt.lower()
        refs = [k for k in ("image_urls", "reference_images", "video_urls", "reference_videos", "audio_urls",
                            "reference_audios") if inp.get(k)]
        if inp.get("image_url") and refs:
            mixed.append(name)
        if inp.get("aspect_ratio") != "9:16":
            ratio.append(name)
        if not all(w in low for w in HOUSE):
            house.append(name)
        if not any(w in low for w in NO_TEXT):
            text.append(name)
        says = '"' in prompt or "\u201c" in prompt
        if says:
            if "one speaker only" not in low:
                one.append(name)
            if not re.search(r"the speaker is [^.]+voice", prompt, re.I):
                voice.append(name)
            if not inp.get("audio"):
                audio.append(name)
        d = int(inp.get("duration") or 5)
        if not RULES["clip_seconds"][0] <= d <= RULES["clip_seconds"][1]:
            dur.append(name)
        clip_secs += d
        rate = {"480p": 0.11, "720p": 0.25, "1080p": 0.62}.get(inp.get("resolution", "720p"), 0.25)
        clip_cost += d * rate
    show = lambda xs: "none" if not xs else f"{len(xs)}: {', '.join(xs[:4])}" + ("..." if len(xs) > 4 else "")
    r.row(not leftovers, "placeholders", show(leftovers), "every <...> replaced")
    r.row(not minors, "adults only", show(minors), "every person 18+ (cast a teen as a young adult)")
    r.row(not mixed, "first frame vs refs", show(mixed), "image_url never with reference images/video/audio")
    r.row(not ratio, "format", show(ratio), "clips 9:16 (sheets 1:1, places 16:9 or 9:16)")
    r.row(not house, "house look line", show(house), "every clip opens with the studio look line (references/look.md)")
    r.row(not text, "no text in picture", show(text), "\"No on-screen text\" in every clip")
    r.row(not one, "one speaker", show(one), "\"One speaker only.\" in every clip with a line")
    r.row(not voice, "voice description", show(voice), "\"The speaker is X, <voice>.\" the same every time")
    r.row(not audio, "sound on", show(audio), "audio: true on every clip with a line")
    r.row(not dur, "clip length", show(dur), f"{RULES['clip_seconds'][0]}-{RULES['clip_seconds'][1]} s")
    voices = {}
    for j in jobs:
        for who, desc in re.findall(r"The speaker is (\w+), ([^.]+)\.", j.get("request", {}).get("input", {}).get("prompt", "")):
            voices.setdefault(who, set()).add(desc.strip().lower())
    drift = [w for w, d in voices.items() if len(d) > 1]
    r.row(not drift, "same voice each time", show(drift), "one voice description per character, word for word")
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
            d = 2.5
        rows.append((n, s, t, d))
        t += d
    total = t
    if unknown:
        print(f"note: {unknown} clips have no \"trim\" or \"dur\" and are not on disk yet; counted as 2.5 s each")
    lo, hi = RULES["length"]
    r.row(lo <= total <= hi, "length", f"{total:.1f} s", f"{lo}-{hi} s")
    body = [x for x in rows if not x[1].get("end")] if len(rows) > 1 else rows
    body = body[:-1] if ("image" in rows[-1][1] or "card" in rows[-1][1]) else body   # the end card may hold longer
    lo, hi = RULES["shot"]
    long_ = [x for x in body if x[3] > hi + 0.05]
    short_ = [x for x in body if x[3] < lo - 0.05]
    r.row(not long_, "longest shot", f"{max(x[3] for x in rows):.2f} s" + (f" (shot {long_[0][0] + 1})" if long_ else ""),
          f"at most {hi} s: cut to a reaction or an insert instead")
    r.row(not short_, "shortest shot", f"{min(x[3] for x in rows):.2f} s" + (f" (shot {short_[0][0] + 1})" if short_ else ""),
          f"at least {lo} s, or it reads as a glitch")
    mean = total / len(shots)
    lo, hi = RULES["mean_shot"]
    r.row(lo <= mean <= hi, "average shot", f"{mean:.2f} s ({len(shots)} shots)", f"{lo}-{hi} s")

    # The opening: a line, an impact or the strongest frame inside the first second and a half.
    first_say = next((x for x in rows if (x[1].get("say") or "").strip() or x[1].get("sound")), None)
    first_hit = next((x for x in rows if x[1].get("sfx")), None)
    starts = [x[2] for x in (first_say, first_hit) if x]
    opener = min(starts) if starts else 99
    r.row(opener <= RULES["first_line_by"], "cold open", f"first line or hit at {opener:.1f} s" if starts else "none",
          f"by {RULES['first_line_by']} s: open on the strongest frame, not a wide")

    said = [x for x in rows if (x[1].get("say") or "").strip() and not x[1].get("sound")]
    count = lambda text: len(re.findall(r"[A-Za-z0-9$'\u00C0-\u024F]+", text))
    counts = [count(x[1]["say"]) for x in said]
    worst = max(zip(counts, said), key=lambda z: z[0]) if said else (0, None)
    r.row(worst[0] <= RULES["words_per_line"], "longest line",
          f"{worst[0]} words" + (f" (shot {worst[1][0] + 1})" if said else ""), f"at most {RULES['words_per_line']} words")
    wps = sum(counts) / total if total else 0
    r.row(said and wps <= RULES["words_per_second"], "talk density", f"{sum(counts)} words, {wps:.1f}/s",
          f"some lines, at most {RULES['words_per_second']}/s: leave room for looks and reactions")

    prod = [x for x in rows if x[1].get("product")]
    late = [x for x in prod if x[2] >= total * RULES["product_from"]]
    r.row(bool(late), "product payoff", f"{len(prod)} shots marked, {len(late)} in the last 40%" if prod else "no shot marked",
          "mark product shots \"product\": true; the payoff lands late")
    left = [x[0] + 1 for x in rows if "<" in json.dumps(x[1])]
    r.row(not left, "placeholders", f"{len(left)} shots" if left else "none", "every <...> replaced")
    mu = spec.get("music") or {}
    r.row(not mu.get("file") or spec.get("music_asked"), "music", "a track" if mu.get("file") else "none (room tone + sfx)",
          "none unless the user asked (then set \"music_asked\": true)")
    whips = sum(1 for x in rows if x[1].get("whip"))
    r.row(whips <= 1, "hard cuts", f"{whips} whip" + ("s" if whips != 1 else ""), "at most one whip: the house look is hard cuts")
    lufs = spec.get("loudness", -14)
    r.row(lufs is not None and -16 <= lufs <= -12, "loudness target", f"{lufs}", "-14 LUFS")
    return r.failed


# ---------- final.mp4 ----------
def planned_cuts(edit, fps):
    spec = json.load(open(edit))
    base = os.path.dirname(os.path.abspath(edit))
    t, cuts = 0.0, []
    for s in spec["shots"]:
        d = shot_len(s, base) or 2.5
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
    mean = total / (len(cuts) + 1)
    lo, hi = RULES["mean_shot"]
    r.row(lo * 0.8 <= mean <= hi * 1.35, "average shot (seen)", f"{mean:.2f} s, {len(cuts) + 1} shots",
          f"{lo * 0.8:.1f}-{hi * 1.35:.1f} s (cuts between similar shots are missed)")
    longest = max([b - a for a, b in zip([0.0] + cuts, cuts + [total])])
    r.row(longest <= 4.5, "longest hold (seen)", f"{longest:.1f} s", "under 4.5 s, end card included")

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
        stray = [c for c in cuts if min((abs(c - q) for q in plan), default=9) > 0.13]
        r.row(len(stray) <= 1, "cuts where planned", "yes" if len(stray) <= 1 else
              f"{len(stray)} of {len(cuts)} are not (first at {stray[0]:.2f} s)",
              "each cut in the picture within a few frames of the plan")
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
