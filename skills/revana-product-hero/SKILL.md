---
name: revana-product-hero
description: Hero Shot (Revana). Make a 10-12 second vertical product hero spot - macro texture, a light sweep across the label, a slow-motion splash or burst, the product turning to camera on a dark set, then a brand line - like a launch film, no words, sound design made in the clip, -14 LUFS. Claude reads the product photo, writes the four beats, draws one hero still with the exact label (Nano Banana Pro), generates one multi-shot Seedance 2.5 clip with sound and cuts it with an end card. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "a product hero video", "a commercial for my product", "a launch video", "a slow-motion product shot", "a macro product ad", or pastes a product spot and says "make me one".
---

# Hero Shot, the Revana product hero spot

No people, no words: your product as the star of a 10-second launch film. Four beats in one clip (macro
detail, a light sweep, slow-motion motion, the hero turn), then the brand line on an end card. It is the
cheapest video in the library and the one that sits on a product page as well as in a feed.

Read `references/look.md` (the studio look, the beats per product type, every prompt) first.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard -> API keys -> Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600), or use `REVANA_API_KEY`. Never print it back.
2. `ffmpeg -version` and `python3 -c "import PIL"`. Install what is missing (`brew install ffmpeg`,
   `pip3 install pillow`). Without Pillow the end card has no title.

## 1. The brief (ask, do not invent)

| What | Why |
|---|---|
| The product: name, 1-3 real photos, the label clear | The hero still copies the label letter for letter |
| What it is made of or what goes in it (fruit, water, steel, leather, cream) | The motion beat: splash, pour, swirl, sparks |
| The brand line (3-6 words) | The end card |
| The set colour (dark, white, a brand colour) | |

## 2. The four beats

| Beat | What | Ideas by product |
|---|---|---|
| 1 | Extreme macro of a surface | drops on a can, grain of leather, a bead of serum |
| 2 | A strip of light sweeps across the label | the same for every product |
| 3 | Slow-motion motion around it | a splash (drinks), a powder burst (beauty), sparks (tech), petals (fragrance) |
| 4 | The hero: it turns to camera on the set, label sharp | |

All four go into one 10 s clip as "Shot 1 ... Shot 4", a hard cut every 2.5 s. Then the hero still as a
1.5 s end card with the brand line. Write `script.md` (the four beats, the line), copy
`assets/edit.template.json` to `edit.json`, fill it, and run `python3 scripts/check.py edit.json`. **Show
the user `script.md` and get a yes before generating.**

## 3. The hero still (one image)

Upload their photo (`python3 scripts/revana.py upload photo.jpg`). One 9:16 still on `nano-banana-pro`
($0.04; it holds small label text best): the product on the set, studio light, the label copied word for
word. It is the clip's first frame and the end card. Put it in `plan-frames.json` (shape in
`assets/plan.template.json`), run `python3 scripts/check.py plan-frames.json`, then
`python3 scripts/revana.py batch plan-frames.json .` Check the label letter for letter. Show the user.

## 4. The clip (Seedance 2.5, sound on)

One 10 s clip, 9:16, `audio: true`, from the hero still. The prompt: the look line, "Consistent with the first
frame.", "Four shots, a hard cut every 2.5 seconds:" and the four beats, the product line, "No dialogue.",
the sound ("deep whoosh on each cut, a splash, a low hum"), and "No music. No on-screen text, no subtitles, no
logos except the product's own label." Run `python3 scripts/check.py plan-clips.json`, then
`python3 scripts/revana.py batch plan-clips.json .` **Show the user the total and get a yes.**

| | 480p draft | 720p |
|---|---|---|
| 1 clip x 10 s | $1.10 | $2.50 |
| 1 hero still | $0.04 | $0.04 |
| All in | **about $1.15** | **about $2.55** |

## 5. Cut

`python3 scripts/assemble.py edit.json final.mp4`: the clip, then the hero still as `"image"` with
`"move": "in"`, `"dur": 1.5` and the brand line as `"title"`. Trim the first beat if Seedance holds it too
long. No captions, no music unless the user asks (`"music_asked": true`). Then
`python3 scripts/check.py final.mp4 --edit edit.json` and a frame sheet
(`ffmpeg -i final.mp4 -vf "fps=4,scale=144:-1,tile=8x6" -frames:v 1 sheet.jpg`). Look for a label that
melts during the turn and a product that changes shape in the splash. Fix with a new seed of the clip, not
the still.

## 6. Hand-off

Give the user `final.mp4`, its length, what it cost (the sum of `generation.cost_usd` in the `*.json` files),
and two uses: the feed ad and a silent loop for the product page. Offer 720p or 1080p, or a second set
colour. Never post anything.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Their own product and brand only, no other logos. No claims in the brand line the user did not give.
- A failed generation is free and says why: change the prompt, do not resend it.
