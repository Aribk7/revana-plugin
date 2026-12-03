#!/usr/bin/env python3
"""Where the sound is in each clip, so you can set "trim" without guessing. Needs ffmpeg + ffprobe.

  trims.py clips/            every .mp4 in a folder
  trims.py clips/a1.mp4 ...  or named clips

For each clip: its length and frame rate, each stretch of sound (a spoken line, a thud, footsteps) and a
"trim" that holds the last long stretch, which is usually the line: a quarter second before it starts to
a little after it ends. Seedance starts a line 0.6-3 s into a clip, so the default (the whole clip) is
almost never the cut you want. Look at the clip too: this only hears, it does not see.
"""
import os
import re
import subprocess
import sys


def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate:format=duration", "-of", "default=nw=1:nk=1", f],
                       capture_output=True, text=True).stdout.split()
    try:
        a, b = o[0].split("/")
        return float(o[-1]), round(float(a) / float(b))
    except (IndexError, ValueError, ZeroDivisionError):
        return None, None


def sounds(f, dur):
    """Stretches louder than -30 dB, at least 0.12 s long."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "silencedetect=n=-30dB:d=0.15",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    quiet = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
    out, t = [], 0.0
    for a, b in quiet:
        if a - t >= 0.12:
            out.append((t, a))
        t = b
    if dur - t >= 0.12:
        out.append((t, dur))
    return out


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    files = []
    for a in args:
        if os.path.isdir(a):
            files += sorted(os.path.join(a, n) for n in os.listdir(a) if n.lower().endswith((".mp4", ".mov")))
        else:
            files.append(a)
    for f in files:
        dur, fps = probe(f)
        if dur is None:
            print(f"{os.path.basename(f)}: cannot read")
            continue
        win = sounds(f, dur)
        # Sounds less than 0.35 s apart are one line with a breath in it.
        merged = []
        for a, b in win:
            if merged and a - merged[-1][1] < 0.35:
                merged[-1] = (merged[-1][0], b)
            else:
                merged.append((a, b))
        long = [w for w in merged if w[1] - w[0] >= 0.3]
        line = long[-1] if long else None
        trim = f'"trim": [{max(0.0, line[0] - 0.25):.2f}, {min(dur, line[1] + 0.15):.2f}]' if line else "no sound: pick by eye"
        print(f"{os.path.basename(f):<14} {dur:4.1f} s {fps} fps   sound: "
              + (", ".join(f"{a:.2f}-{b:.2f}" for a, b in merged) or "none") + f"   ->  {trim}")


if __name__ == "__main__":
    main()
