#!/usr/bin/env python3
"""Cut a finished Crunch (ASMR) ad from generated clips (the same cutter as revana-drama-ad). Needs ffmpeg + ffprobe; captions need Pillow.

  assemble.py <edit.json> <out.mp4>

edit.json (paths are relative to the edit.json file):
{
  "size": [1080, 1920],
  "shots": [
    {"clip": "clips/c01.mp4", "trim": [0.2, 1.6], "audio": false, "sfx": "hit"},
    {"clip": "clips/c02.mp4", "trim": [1.1, 2.9], "say": "seriously?"},
    {"clip": "clips/c03.mp4", "trim": [0.9, 2.6], "say": "that wasn't me."},
    {"clip": "clips/c02.mp4", "trim": [3.0, 4.6], "sound": {"clip": "clips/c03.mp4", "trim": [2.6, 3.4]}},
    {"clip": "clips/c06.mp4", "trim": [0.5, 2.0], "whip": true},
    {"image": "frames/f09.png", "dur": 1.5, "move": "in"},
    {"clip": "clips/c08.mp4", "trim": [1.2, 3.6], "say": "and he's single."}
  ],
  "captions": {"mode": "subtitles"},
  "loudness": -14
}

The frame rate follows the clips ("fps": "auto", the default): Seedance clips are 24 a second, and cutting
them into a 30-a-second file repeats every fifth frame, which looks like stutter. Set "fps" only to force one.

Shots
- A shot plays its whole clip unless "trim" [from, to] or "dur" says otherwise. A clip shorter
  than "dur" is slowed to fit (keep that under ~1.25x or it looks wrong).
- "audio": false mutes the clip's own sound (Seedance dialogue, room tone and effects are kept by default).
- Drama pace: a new shot every 1.5-3 s. Generate 4-6 s clips and use "trim" to keep the best 1.5-3 s;
  one clip often gives two cuts (the line, then the listener's reaction or an insert).
- "sound": {"clip": "clips/c03.mp4", "trim": [2.6, 3.4]}: play another clip's sound under this shot, so a
  line carries on over the listener's face (shot-reverse-shot). Put the words in "say" if they need a caption.
- "punch": 1.2 on a clip shot: crop into the middle by that much (1.0-1.5). Two shots cut from one clip
  read as one long hold; punching in on the second makes it a cut (the line wide, the reaction close).
- "image": a still held for "dur" with a slow push ("move": in | out | none). The end card is one.
- "card": a full-screen text card, "bg" and "color" as hex.
- "title": text over the shot, top of the frame, for the whole shot (a brand line on the end card).
- "whip": true: the shot arrives out of a sideways blur, 0.2 s. Use it once at most: the house look is
  hard cuts.
- "real": true: the user's own footage (a real product video). Its sound is muted unless "audio": true.
- "sfx" on a shot: a sound at the start of that shot, "whoosh" or {"name": "hit", "offset": 0.3, "volume": 0.5}.
- "rewind": true is here too (a time jump, as in the viral reel skill); a drama ad rarely needs it.

Sound
- No music by default: the lines, room tone and effects come from the clips. "music": {"file": ..., "volume": 0.12}
  only when the user asks for it ("from" skips into the track, "start" brings it in later).
- "sfx" at the top level places sounds by time. Built-in names (made on the spot, no files needed):
  whoosh, pop, ding, hit, rewind. Or {"file": "my.wav", "at": 12.0}.
- "loudness": the final mix is normalised to this many LUFS (-14 suits Reels, TikTok and Shorts); null skips it.

Captions ("captions": null turns them off)
- "mode": "subtitles" (the default here) is the streaming-drama look: small lowercase white text with a soft
  shadow, low-centre, a phrase of up to seven words at a time, as the line is said.
- "phrases" is white bold capitals, five words at a time; "lines" shows each shot's whole line; "pop" one or
  two big words at a time.
- Timing is found from each shot's own sound (Seedance starts a line 0.5-1.7 s into a clip, so trim that
  lead-in). For exact timing pass "words": [{"text": "who is that?", "start": 14.6, "end": 15.4}, ...].
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {' '.join(cmd[:6])} ...\n{r.stderr[-1500:]}")
    return r.stdout


def duration(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).strip())


def has_audio(f):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                     "-of", "csv=p=0", f]).strip())


BOLD = ["/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf"]
BLACK = ["/System/Library/Fonts/Supplemental/Arial Black.ttf",
         "/System/Library/Fonts/Supplemental/Impact.ttf"]


def find_font(kind="pop"):
    """assets/font.ttf wins. Phrase captions use a plain bold sans (the reference reel's look), the rest a heavier one."""
    here = os.path.dirname(os.path.abspath(__file__))
    order = BOLD + BLACK if kind in ("phrase", "sub") else BLACK + BOLD
    for p in [os.path.join(here, "..", "assets", "font.ttf")] + order:
        if os.path.exists(p):
            return p
    return None


def speech_window(f, dur):
    """Where speech starts and ends in a cut shot, from its own sound: the first and last stretch
    louder than the room. None when the shot is silent or all one level."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "silencedetect=n=-32dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x.split("silence_start: ")[1].split()[0]) for x in r.stderr.splitlines() if "silence_start: " in x]
    ends = [float(x.split("silence_end: ")[1].split()[0]) for x in r.stderr.splitlines() if "silence_end: " in x]
    if not starts and not ends:
        return None
    a = ends[0] if starts and starts[0] <= 0.05 and ends else 0.0
    b = starts[-1] if starts and starts[-1] > a + 0.3 and (len(ends) < len(starts) or ends[-1] >= dur - 0.05) else dur
    if b - a < 0.4:
        return None
    return [round(a, 3), round(b, 3)]


def auto_words(shots_timed):
    """Spread each shot's 'say' over its time window, weighted by word length, in 1-2 word chunks."""
    out = []
    for s in shots_timed:
        text = (s.get("say") or "").strip()
        if not text:
            continue
        words = text.split()
        chunks, i = [], 0
        while i < len(words):
            w = words[i]
            if len(w) <= 3 and i + 1 < len(words) and len(words[i + 1]) <= 6:
                chunks.append(w + " " + words[i + 1]); i += 2
            else:
                chunks.append(w); i += 1
        if s.get("speech"):
            a, b = s["t0"] + s["speech"][0], s["t0"] + s["speech"][1]
        else:
            a, b = s["t0"] + 0.15, s["t1"] - 0.25
        if b - a < 0.4:
            a, b = s["t0"], s["t1"]
        weights = [len(c) + 2 for c in chunks]
        total, t = sum(weights), a
        for c, wgt in zip(chunks, weights):
            d = (b - a) * wgt / total
            out.append({"text": c, "start": round(t, 3), "end": round(t + d, 3)}); t += d
    return out


def auto_lines(shots_timed):
    """One caption per shot: its whole spoken line, while it is being said."""
    out = []
    for s in shots_timed:
        text = (s.get("say") or "").strip()
        if not text:
            continue
        if s.get("speech"):
            a, b = s["t0"] + s["speech"][0], s["t0"] + s["speech"][1]
        else:
            a, b = s["t0"] + 0.1, s["t1"] - 0.1
        out.append({"text": text, "start": round(a, 3), "end": round(max(b, a + 0.6), 3), "kind": "line"})
    return out


def split_phrases(text, max_words=5, max_chars=26):
    """A spoken line as the reference reel captions it: sentence by sentence, at most five words at a time."""
    out = []
    # a sentence ends at . ! ? before a capital, so "four p.m. crash" stays one phrase
    for sent in re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"'\u201d]))\s+(?=[A-Z0-9\"'\u201c])", text.strip()):
        words = sent.split()
        if not words:
            continue
        n = max(1, -(-len(words) // max_words), -(-len(" ".join(words)) // max_chars))
        n = min(n, len(words))
        for i in range(n):
            part = words[i * len(words) // n:(i + 1) * len(words) // n]
            if part:
                out.append(" ".join(part))
    return out


def auto_phrases(shots_timed, kind="phrase"):
    """Phrase captions: each shot's line split into phrases, spread over where the speech is, by length."""
    out = []
    for s in shots_timed:
        text = (s.get("say") or "").strip()
        phrases = split_phrases(text, 7, 38) if kind == "sub" else split_phrases(text)
        if not phrases:
            continue
        if s.get("speech"):
            a, b = s["t0"] + s["speech"][0], s["t0"] + s["speech"][1]
        else:
            a, b = s["t0"] + 0.05, s["t1"] - 0.05
        b = max(b, min(s["t1"], a + 0.45 * len(phrases)))
        weights = [len(p) + 4 for p in phrases]
        total, t = sum(weights), a
        for p, wgt in zip(phrases, weights):
            d = (b - a) * wgt / total
            out.append({"text": p, "start": round(t, 3), "end": round(t + d, 3), "kind": kind}); t += d
        out[-1]["end"] = round(max(out[-1]["end"], min(s["t1"], out[-1]["start"] + 0.5)), 3)
    return out


def _font(size, kind="pop"):
    from PIL import ImageFont
    path = find_font(kind)
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def _wrap(d, text, font, stroke, max_w):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if cur and d.textbbox((0, 0), trial, font=font, stroke_width=stroke)[2] > max_w:
            lines.append(cur); cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


STYLES = {  # size as a share of the width, vertical centre as a share of the height, max lines
    "pop": (0.105, 0.68, 1),
    "line": (0.062, 0.70, 3),
    "phrase": (0.054, 0.71, 2),  # measured on the reference reel: rows 3.3% of the height, centred at 71%
    "title": (0.075, 0.15, 3),
    "sub": (0.043, 0.70, 2),     # streaming-drama subtitles: small, lowercase, low-centre, inside the safe area
}


def draw_text(img, text, kind):
    from PIL import ImageDraw
    W, H = img.size
    d = ImageDraw.Draw(img)
    rel, cy, max_lines = STYLES.get(kind, STYLES["pop"])
    if kind == "sub":
        text = text.strip().lower().rstrip(",;:")
    else:
        text = text.upper().strip(",;:") if kind != "title" or text.isupper() else text
    if kind == "pop":
        text = text.strip(".")
    size = int(W * rel)
    while True:
        font = _font(size, kind)
        stroke = 1 if kind == "sub" else max(2, size // 22) if kind == "phrase" else max(3, size // 12)
        lines = _wrap(d, text, font, stroke, W * 0.86)
        if len(lines) <= max_lines or size < 30:
            break
        size = int(size * 0.9)
    lh = int(size * 1.18)
    y = int(H * cy) - lh * len(lines) // 2
    for line in lines:
        box = d.textbbox((0, 0), line, font=font, stroke_width=stroke)
        x = (W - (box[2] - box[0])) // 2 - box[0]
        off = (2, 3) if kind in ("phrase", "sub") else (5, 7)
        d.text((x + off[0], y + off[1]), line, font=font, fill=(0, 0, 0, 140), stroke_width=stroke,
               stroke_fill=(0, 0, 0, 90))
        d.text((x, y), line, font=font, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        y += lh


def text_card(s, size, tmp, n):
    """A full-screen text card as a PNG."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sys.exit("Text cards need Pillow: pip3 install pillow")
    W, H = size
    hexc = lambda h, dflt: tuple(int((h or dflt).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    img = Image.new("RGB", (W, H), hexc(s.get("bg"), "#0d0d0d"))
    d = ImageDraw.Draw(img)
    text = str(s["card"])
    size_px = int(W * (0.2 if len(text) <= 6 else 0.1))
    while True:
        font = _font(size_px)
        lines = _wrap(d, text, font, 0, W * 0.84)
        if len(lines) <= 4 or size_px < 40:
            break
        size_px = int(size_px * 0.9)
    lh = int(size_px * 1.15)
    y = H // 2 - lh * len(lines) // 2
    for line in lines:
        box = d.textbbox((0, 0), line, font=font)
        d.text(((W - (box[2] - box[0])) // 2 - box[0], y), line, font=font, fill=hexc(s.get("color"), "#ffffff"))
        y += lh
    p = os.path.join(tmp, f"card_{n:03d}.png")
    img.save(p)
    return p


def caption_track(items, size, fps, total, tmp):
    """All text over the video (captions and titles, which may overlap) as one transparent track."""
    try:
        from PIL import Image
    except ImportError:
        print("Captions skipped: pip install pillow to turn them on.")
        return None
    W, H = size
    items = [dict(i, start=max(0.0, float(i["start"])), end=min(total, float(i["end"]))) for i in items]
    items = [i for i in items if i["end"] - i["start"] >= 1.0 / fps]
    # A caption ends where the next one of the same kind starts, so two never stack.
    for kind in ("pop", "line", "phrase", "sub"):
        same = sorted([i for i in items if i.get("kind") == kind], key=lambda x: x["start"])
        for a, b in zip(same, same[1:]):
            a["end"] = min(a["end"], b["start"])
    cuts = sorted({0.0, total, *[i["start"] for i in items], *[i["end"] for i in items]})
    blank = os.path.join(tmp, "cap_blank.png")
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(blank)
    frames, cache = [], {}
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-3:
            continue
        on = tuple(n for n, i in enumerate(items) if i["start"] <= a + 1e-6 and i["end"] >= b - 1e-6)
        if not on:
            frames.append((blank, b - a)); continue
        if on not in cache:
            img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for n in on:
                draw_text(img, items[n]["text"], items[n].get("kind", "pop"))
            cache[on] = os.path.join(tmp, f"cap_{len(cache):04d}.png")
            img.save(cache[on])
        frames.append((cache[on], b - a))
    if not frames:
        return None
    lst = os.path.join(tmp, "captions.txt")
    with open(lst, "w") as f:
        for p, d in frames:
            f.write(f"file '{p}'\nduration {d:.3f}\n")
        f.write(f"file '{frames[-1][0]}'\n")
    out = os.path.join(tmp, "captions.mov")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-vf", f"fps={fps},format=rgba", "-c:v", "png", "-t", f"{total:.3f}", out])
    return out


SFX = {  # built-in sounds, made with ffmpeg so the skill ships no audio files
    "whoosh": "anoisesrc=d=0.38:c=pink:a=0.9:r=48000,highpass=f=350,lowpass=f=5200,"
              "afade=t=in:d=0.2:curve=qsin,afade=t=out:st=0.2:d=0.18",
    "pop": "aevalsrc='0.8*sin(2*PI*(760-2600*t)*t)*exp(-38*t)':d=0.14:s=48000",
    "ding": "aevalsrc='0.55*sin(2*PI*1568*t)*exp(-6*t)+0.25*sin(2*PI*3136*t)*exp(-9*t)':d=0.8:s=48000",
    "hit": "aevalsrc='0.9*sin(2*PI*(95-70*t)*t)*exp(-8*t)+0.25*(random(0)*2-1)*exp(-60*t)':d=0.55:s=48000",
}


def sfx_file(name, tmp, dur=None):
    """A built-in sound as a wav. 'rewind' is as long as the rewind it sits under."""
    if name == "rewind":
        d = max(0.4, float(dur or 1.6))
        src = (f"aevalsrc='0.35*sin(2*PI*(2600-2100*t/{d:.3f})*t)*(0.55+0.45*sin(2*PI*31*t))"
               f"+0.18*(random(0)*2-1)':d={d:.3f}:s=48000,highpass=f=500,afade=t=in:d=0.05,"
               f"afade=t=out:st={d - 0.12:.3f}:d=0.12")
        tag = f"rewind_{int(d * 1000)}"
    elif name in SFX:
        src, tag = SFX[name], name
    else:
        sys.exit(f'unknown sfx "{name}". Built-in: {", ".join(sorted(SFX))}, rewind. Or use {{"file": "..."}}.')
    out = os.path.join(tmp, f"sfx_{tag}.wav")
    if not os.path.exists(out):
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, "-ac", "2", "-ar", "48000", out])
    return out


def clip_rate(f):
    """A clip's frame rate, rounded (24, 25, 30...)."""
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
             "-of", "csv=p=0", f]).strip().split("\n")[0]
    try:
        a, b = r.split("/")
        return int(round(float(a) / float(b)))
    except (ValueError, ZeroDivisionError):
        return 0


def pick_fps(spec, P):
    """The output frame rate. "auto" (the default) is the rate most of the generated clips have, so no
    frame is repeated or dropped: 24 fps clips cut into a 30 fps file stutter on every fifth frame."""
    f = spec.get("fps", "auto")
    if f != "auto":
        return int(f)
    rates = [clip_rate(P(s["clip"])) for s in spec["shots"] if "clip" in s and not s.get("real")]
    rates = [r for r in rates if 20 <= r <= 60]
    return max(set(rates), key=rates.count) if rates else 30


# Every shot becomes two files that are exactly N frames and N/fps seconds long: a silent video and a
# wav. Joined end to end they stay in step, and the soundtrack has no holes. (Joining mp4s that carry
# AAC sound leaves a gap wherever a shot was silent, and players stall on it.)
VENC = ["-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
# Every part must come out with the same pixel format, range, colour tags and pixel shape. A still made
# from a PNG is full-range and untagged; left that way, ffmpeg rebuilds its filters at each still when
# the parts are read back, and anything that counts frames starts again from zero.
SAME = "scale=in_range=auto:out_range=tv,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709,setsar=1"
AFMT = "aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo"


def silence(dst, secs):
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-af", f"atrim=end_sample={int(round(secs * 48000))}", "-c:a", "pcm_s16le", dst])


def sound(dst, src, a, b, secs, speed=1.0):
    """secs of sound from src[a:b], padded with silence, with a 12 ms fade at each end so cuts do not click."""
    af = f"atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS"
    if abs(speed - 1) > 0.01:
        af += f",atempo={max(0.5, min(2.0, speed)):.4f}"
    af += (f",{AFMT},apad,atrim=end_sample={int(round(secs * 48000))},afade=t=in:d=0.012,"
           f"afade=t=out:st={max(0.0, secs - 0.012):.3f}:d=0.012")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vn", "-af", af, "-c:a", "pcm_s16le", dst])


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec_path, out = sys.argv[1], sys.argv[2]
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found. Install ffmpeg (macOS: brew install ffmpeg).")
    base = os.path.dirname(os.path.abspath(spec_path))
    spec = json.load(open(spec_path))
    P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    W, H = spec.get("size", [1080, 1920])
    fps = pick_fps(spec, P)
    tmp = tempfile.mkdtemp(prefix="rfs-")
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    vf_base = f"{fit},fps={fps},{SAME}"
    whip = lambda s: ",gblur=sigma=90:sigmaV=1:steps=2:enable='lt(t,0.2)'" if s.get("whip") else ""
    shots = list(spec["shots"])
    ec = spec.get("end_card")
    if ec:  # the old way to add a closing picture: the same as a last still that does not move
        shots.append({"image": ec["image"], "dur": float(ec.get("dur", 3)), "move": "none", "end": True})
    frames_of = lambda secs: max(1, int(round(float(secs) * fps)))

    # Pass 1: every shot except the rewinds, which are cut from the shots after them.
    vid, wav, nfr, keep = {}, {}, {}, {}
    for n, s in enumerate(shots):
        v, a = os.path.join(tmp, f"v{n:03d}.mp4"), os.path.join(tmp, f"a{n:03d}.wav")
        if s.get("rewind"):
            nfr[n] = frames_of(s.get("dur", 1.6))
            continue
        if "image" in s or "card" in s:
            N = frames_of(s.get("dur", 1.5))
            img = P(s["image"]) if "image" in s else text_card(s, (W, H), tmp, n)
            move = s.get("move", "in" if "image" in s else "none")
            if move == "none":
                vf = vf_base
            else:
                z = "1+0.06*on/%d" % N if move == "in" else "1.06-0.06*on/%d" % N
                vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                      f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s={W}x{H}:fps={fps},"
                      f"{SAME}")
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(fps), "-i", img,
                 "-vf", vf + whip(s), "-frames:v", str(N), *VENC, v])
            keep[n] = False
        else:
            src = P(s["clip"])
            have = duration(src)
            t0, t1 = s.get("trim", [0.0, have])
            t1 = min(t1, have)
            span = t1 - t0
            N = frames_of(s.get("dur", span))
            speed = span / (N / fps)
            punch = min(1.5, max(1.0, float(s.get("punch", 1.0))))
            zoom = f",crop=iw/{punch:.3f}:ih/{punch:.3f},scale={W}:{H}" if punch > 1.0 else ""
            vf = (f"trim={t0:.3f}:{t1:.3f},setpts=(PTS-STARTPTS)/{speed:.5f},{fit}{zoom},"
                  f"tpad=stop_mode=clone:stop_duration=1,fps={fps},{SAME}" + whip(s))
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf, "-frames:v", str(N), *VENC, v])
            if speed < 0.8:
                print(f"warning: shot {n + 1} slowed to {speed:.2f}x; generate a longer clip instead")
            keep[n] = bool(s.get("audio", not s.get("real")) and has_audio(src))
            if keep[n]:
                sound(a, src, t0, t1, N / fps, speed)
        snd = s.get("sound")
        if snd:  # another clip's sound under this shot: a line carried over a cutaway
            ssrc = P(snd["clip"])
            sa, sb = snd.get("trim", [0.0, duration(ssrc)])
            sound(a, ssrc, sa, sb, N / fps)
            keep[n] = True
        if not keep[n]:
            silence(a, N / fps)
        vid[n], wav[n], nfr[n] = v, a, N

    # Pass 2: the rewinds. Flashes of later shots, latest first, each played backwards with a colour split.
    for n, s in enumerate(shots):
        if not s.get("rewind"):
            continue
        opt = s["rewind"] if isinstance(s["rewind"], dict) else {}
        N = nfr[n]
        pick = s.get("from") or opt.get("from")
        if pick:
            src_idx = [int(i) - 1 for i in pick]
        else:
            later = [i for i in range(n + 1, len(shots)) if i in vid and not shots[i].get("real")
                     and not shots[i].get("end") and "card" not in shots[i] and nfr[i] >= fps * 0.3
                     and not (i == len(shots) - 1 and "image" in shots[i])]   # not the closing picture
            k = min(int(opt.get("flashes", s.get("flashes", 8))), len(later), N)
            if k == 0:
                sys.exit(f"shot {n + 1}: a rewind needs animated shots after it to flash back through")
            src_idx = [later[round(j * (len(later) - 1) / max(1, k - 1))] for j in range(k)][::-1]
        bad = [i + 1 for i in src_idx if i not in vid]
        if bad:
            sys.exit(f"shot {n + 1}: rewind \"from\" names shots that are not clips or stills: {bad}")
        k = len(src_idx)
        counts = [N // k + (1 if j < N % k else 0) for j in range(k)]
        flashes = []
        for j, (i, c) in enumerate(zip(src_idx, counts)):
            if c == 0:
                continue
            take = min(2 * c, nfr[i])                        # twice the frames, played back at double speed
            first = max(0, (nfr[i] - take) // 2)
            shift = 10 + 6 * (j % 3)
            f = os.path.join(tmp, f"rw_{n:03d}_{j:02d}.mp4")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid[i], "-vf",
                 f"trim=start_frame={first}:end_frame={first + take},setpts=PTS-STARTPTS,reverse,"
                 f"setpts=PTS/{take / c:.4f},fps={fps},rgbashift=rh=-{shift}:bh={shift}:gv={shift // 2},"
                 f"eq=saturation=1.3:contrast=1.08,tmix=frames=2:weights='1 1',"
                 f"tpad=stop_mode=clone:stop_duration=1,{SAME}", "-frames:v", str(c), *VENC, f])
            flashes.append(f)
        lst = os.path.join(tmp, f"rw_{n:03d}.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in flashes))
        vid[n] = os.path.join(tmp, f"v{n:03d}.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid[n]])
        wav[n] = os.path.join(tmp, f"a{n:03d}.wav")
        silence(wav[n], N / fps)
        keep[n] = False

    timed, sfx, t = [], [], 0.0
    for n, s in enumerate(shots):
        d = nfr[n] / fps
        speech = speech_window(wav[n], d) if keep[n] and s.get("say") else None
        timed.append({**s, "t0": t, "t1": t + d, "speech": speech})
        if s.get("rewind"):
            sfx.append({"file": sfx_file("rewind", tmp, d), "at": t, "volume": 0.5})
        if s.get("whip") and not s.get("sfx"):
            sfx.append({"name": "whoosh", "at": max(0.0, t - 0.12), "volume": 0.5})
        if s.get("sfx"):
            x = s["sfx"] if isinstance(s["sfx"], dict) else {"name": s["sfx"]}
            sfx.append({**x, "at": t + float(x.get("offset", 0.0))})
        t += d
    total = t

    vlst, alst = os.path.join(tmp, "v.txt"), os.path.join(tmp, "a.txt")
    open(vlst, "w").write("".join(f"file '{vid[n]}'\n" for n in range(len(shots))))
    open(alst, "w").write("".join(f"file '{wav[n]}'\n" for n in range(len(shots))))
    joined, dialog = os.path.join(tmp, "joined.mp4"), os.path.join(tmp, "dialog.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", vlst, "-c", "copy", joined])
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", alst, "-c:a", "pcm_s16le", dialog])

    # The sound is mixed to one wav first, measured, then levelled with a plain gain. (ffmpeg's one-pass
    # loudnorm drops stretches of audio when the mix has silences in it; the holes stall players.)
    inputs, mix, fc = ["-i", dialog], ["[0:a]"], []
    idx = 1
    vo = spec.get("voiceover")
    if vo:
        inputs += ["-i", P(vo["file"])]
        ms = int(float(vo.get("start", 0)) * 1000)
        fc.append(f"[{idx}:a]adelay={ms}|{ms},volume={vo.get('volume', 1.0)},{AFMT}[vo]")
        mix.append("[vo]"); idx += 1
    mu = spec.get("music")
    if mu:
        inputs += ["-stream_loop", "-1", "-i", P(mu["file"])]
        start = max(0.0, float(mu.get("start", 0.0)))
        v1 = float(mu.get("volume", 0.16))
        sw = mu.get("swell")
        if sw:  # louder from the swell on (an ending with no dialogue), eased over 0.6 s
            at, v2 = float(sw["at"]) - start, float(sw.get("volume", 0.6))
            vol = f"volume='{v1}+({v2}-{v1})*clip((t-{at:.3f})/0.6,0,1)':eval=frame"
        else:
            vol = f"volume={v1}"
        ms = int(start * 1000)
        skip = max(0.0, float(mu.get("from", 0.0)))          # where in the track to begin
        fade = max(0.0, total - 1.2)
        fc.append(f"[{idx}:a]atrim={skip:.3f}:{skip + max(0.1, total - start):.3f},asetpts=PTS-STARTPTS,{vol},"
                  f"afade=t=in:d=0.25,adelay={ms}|{ms},afade=t=out:st={fade:.3f}:d=1.2,{AFMT}[mu]")
        mix.append("[mu]"); idx += 1
    for k, x in enumerate(sfx + list(spec.get("sfx") or [])):
        at = float(x.get("at", 0.0))
        if at >= total:
            continue
        f = P(x["file"]) if x.get("file") else sfx_file(x.get("name", "whoosh"), tmp)
        inputs += ["-i", f]
        ms = int(max(0.0, at) * 1000)
        fc.append(f"[{idx}:a]volume={x.get('volume', 0.45)},adelay={ms}|{ms},{AFMT}[fx{k}]")
        mix.append(f"[fx{k}]"); idx += 1
    samples = int(round(total * 48000))
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,{AFMT},apad,"
              f"atrim=end_sample={samples}[mix]")
    mixed = os.path.join(tmp, "mix.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]",
         "-c:a", "pcm_s16le", mixed])
    lufs, gain = spec.get("loudness", -14), 0.0
    if lufs is not None:
        # The limiter below flattens sharp sounds (a can crack, a pour), so one gain step lands quiet (an ASMR cut
        # came out at -19.5 for -14). Measure the limited mix and top the gain up until it is within 0.5 LU.
        level = os.path.join(tmp, "level.wav")
        for _ in range(4):
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", mixed, "-af",
                 f"volume={gain:.2f}dB,alimiter=limit=0.84:level=0", "-c:a", "pcm_s16le", level])
            m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", level, "-af", "ebur128", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            found = re.findall(r"I:\s+(-?[0-9.]+) LUFS", m)
            if not found or float(found[-1]) <= -60 or abs(float(lufs) - float(found[-1])) < 0.5:
                break
            gain = max(-20.0, min(24.0, gain + float(lufs) - float(found[-1])))

    inputs = ["-i", joined, "-i", mixed]
    fc = [f"[0:v]fps={fps},{SAME}[v0]",         # the parts are already exact; this only guards the timing
          f"[1:a]volume={gain:.2f}dB,alimiter=limit=0.84:level=0,{AFMT}[aout]"]
    idx = 2
    vmap = "[v0]"
    items = [{"text": s["title"], "start": s["t0"], "end": s["t1"], "kind": "title"} for s in timed if s.get("title")]
    cap = spec.get("captions", {"mode": "subtitles"})
    if cap:
        mode = cap.get("mode", cap.get("style", "subtitles"))
        kind = {"lines": "line", "phrases": "phrase", "subtitles": "sub"}.get(mode, "pop")
        words = cap.get("words", "auto")
        if words != "auto":
            items += [{**w, "kind": w.get("kind", kind)} for w in words]
        elif mode == "lines":
            items += auto_lines(timed)
        elif mode in ("phrases", "subtitles"):
            items += auto_phrases(timed, kind)
        else:
            items += [{**w, "kind": "pop"} for w in auto_words(timed)]
    if items:
        track = caption_track(items, (W, H), fps, total, tmp)
        if track:
            inputs += ["-i", track]
            fc.append(f"[v0][{idx}:v]overlay=0:0:format=auto,format=yuv420p[vout]")
            vmap = "[vout]"; idx += 1

    # Even frame timing, a keyframe every two seconds and a capped bitrate: plays smoothly everywhere.
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", vmap, "-map", "[aout]", "-r", str(fps), "-fps_mode", "cfr",
         "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-g", str(fps * 2), "-maxrate", "10M", "-bufsize", "20M",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
         "-t", f"{total:.3f}", os.path.abspath(out)])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"done: {out} ({total:.1f}s, {len(shots)} shots, {W}x{H}, {fps} fps)")


if __name__ == "__main__":
    main()
