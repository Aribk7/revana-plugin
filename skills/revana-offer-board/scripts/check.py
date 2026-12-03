#!/usr/bin/env python3
"""Check an Offer Board plan before spending, or the finished images after.

  check.py plan.json           the six image jobs: formats, headlines, product picture, claims
  check.py --images out/       the finished pictures: six of them, the right shape; writes out/sheet.jpg

Exits 1 when something must be fixed. Uses only the standard library (Pillow for --images)."""
import json
import os
import re
import sys

FORMATS = {
    "offer": "offer-first banner: the offer is the headline",
    "review": "review card: one real customer review, stars, the product",
    "listicle": "listicle: 3-5 numbered reasons",
    "versus": "us vs them: the product against a generic alternative",
    "benefits": "benefit callouts: the product with 3-4 arrows to what it does",
    "problem": "problem/solution or sticky note: the pain in their words, the product as the answer",
}
MODELS = {"nano-banana-pro", "nano-banana-2"}
SHAPES = {"4:5", "1:1", "9:16"}
BANNED = ["clinically", "cure", "guaranteed", "doctor", "miracle", "fda", "lose weight", "#1 rated",
          "best in the world", "real customer"]
MAX_WORDS = 9            # a headline is read in under a second
fails = []


def bad(msg):
    fails.append(msg)
    print("FIX  " + msg)


def ok(msg):
    print("ok   " + msg)


def quoted(text):
    return re.findall(r'"([^"]+)"', text) + re.findall(r"“([^”]+)”", text)


def check_plan(path):
    plan = json.load(open(path))
    jobs = plan.get("jobs", [])
    rivals = [r.lower() for r in plan.get("competitors", [])]
    reviews = plan.get("reviews", [])
    if len(jobs) != 6:
        bad(f"{len(jobs)} jobs: an Offer Board is six pictures, one per format")
    seen = set()
    for j in jobs:
        name, fmt = j.get("name", "?"), j.get("format")
        req = j.get("request", {})
        inp = req.get("input", {})
        p = inp.get("prompt", "")
        if fmt not in FORMATS:
            bad(f"{name}: format {fmt!r} is not one of {', '.join(FORMATS)}")
        elif fmt in seen and len(jobs) <= 6:
            bad(f"{name}: format {fmt} twice; six different formats test six different angles")
        seen.add(fmt)
        if "<" in json.dumps(j):
            bad(f"{name}: a <placeholder> is left in")
        if req.get("model") not in MODELS:
            bad(f"{name}: model {req.get('model')!r}; use nano-banana-pro (best text) or nano-banana-2")
        if inp.get("aspect_ratio") not in SHAPES:
            bad(f"{name}: aspect_ratio {inp.get('aspect_ratio')!r}; feeds want 4:5 (or 1:1, 9:16 for stories)")
        if not inp.get("image_urls"):
            bad(f"{name}: no product picture in image_urls; the label is copied from it")
        heads = quoted(p)
        if not heads:
            bad(f"{name}: no headline in \"quotes\"; the picture model only sets words it is given in quotes")
        for h in heads[:1]:
            if fmt != "review" and len(h.split()) > MAX_WORDS:
                bad(f"{name}: headline \"{h}\" is {len(h.split())} words; keep it to {MAX_WORDS}")
        low = p.lower()
        for w in BANNED:
            if w in low:
                bad(f"{name}: claim {w!r}; say what the product does, not a claim you cannot back")
        for r in rivals:
            if r and r in low:
                bad(f"{name}: names the competitor {r!r}; compare against a generic one (\"regular soda\")")
        if fmt == "review":
            if not reviews:
                bad(f"{name}: a review card needs the user's real review in plan \"reviews\" (never write one)")
            elif any(len(h.split()) > 25 for h in heads[:1]):
                bad(f"{name}: the review is over 25 words; pick a shorter one or a sentence of it")
            elif not any(r.get("text", "").strip('" ').lower()[:30] in low for r in reviews):
                bad(f"{name}: the review on the card is not one of plan \"reviews\" word for word")
        if "no watermark" not in low:
            bad(f"{name}: end the prompt with \"No watermark.\"")
    if len(seen) == 6:
        ok("six formats: " + ", ".join(sorted(seen)))
    n = sum(1 for j in jobs if j.get("request", {}).get("model") == "nano-banana-pro")
    print(f"note: {n} x nano-banana-pro (about $0.04 each) + {len(jobs) - n} x nano-banana-2 ($0.03). "
          "revana.py batch quotes the real total.")


def check_images(d):
    try:
        from PIL import Image
    except ImportError:
        bad("Pillow is missing: pip3 install pillow")
        return
    files = sorted(f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
                   and not f.startswith("sheet"))
    if len(files) < 6:
        bad(f"{len(files)} pictures in {d}; expected six")
    ims = []
    for f in files:
        im = Image.open(os.path.join(d, f)).convert("RGB")
        w, h = im.size
        r = w / h
        if min(w, h) < 900:
            bad(f"{f}: {w}x{h} is small; ask for 1K or more")
        if not any(abs(r - a) < 0.03 for a in (4 / 5, 1.0, 9 / 16)):
            bad(f"{f}: {w}x{h} is not 4:5, 1:1 or 9:16")
        ims.append(im)
    if ims:
        tw = 360
        th = max(int(tw * im.size[1] / im.size[0]) for im in ims)
        cols = 3
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * th + (rows + 1) * 12), (245, 245, 242))
        for i, im in enumerate(ims):
            t = im.resize((tw, int(tw * im.size[1] / im.size[0])))
            sheet.paste(t, (12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 12)))
        out = os.path.join(d, "sheet.jpg")
        sheet.save(out, quality=88)
        ok(f"{len(ims)} pictures, contact sheet {out}")
    print("Now read every word on every picture yourself: the model can misspell. Re-run only a bad one.")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--images":
        check_images(a[1])
    else:
        check_plan(a[0])
    print()
    if fails:
        print(f"{len(fails)} thing(s) to fix")
        sys.exit(1)
    print("all checks pass")


if __name__ == "__main__":
    main()
