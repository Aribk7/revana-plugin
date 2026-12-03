---
name: revana-asmr-ad
description: Crunch (Revana). Make a 9-15 second vertical ASMR product ad - macro close-ups of the product being opened, poured, crunched, peeled or unwrapped, close-mic sound made in the clips, no words and no music, a brand line at the end, -14 LUFS. Claude picks the two most satisfying sounds the product makes, draws two macro first frames with the real label (Nano Banana 2), generates the clips on Revana (Seedance 2.5 with sound) and cuts the ad. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "an ASMR ad", "a satisfying product video", "close-up sounds of my product", "a crunch video", or pastes an ASMR clip and says "make me one".
---

# Crunch, the Revana ASMR product ad

No words, no music: the sound of your product, close. A can cracking, a pour over ice, a crisp bite, tape
peeling, a lid clicking. ASMR is one of the most durable AI-video genres because the sound does the selling
and the picture only has to be beautiful and close. Two macro clips, each built around one sound.

Read `references/look.md` (the macro look, sounds by product, every prompt) before you write anything.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard -> API keys -> Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600), or use `REVANA_API_KEY`. Never print it back.
2. `ffmpeg -version` and `python3 -c "import PIL"`. Install what is missing (`brew install ffmpeg`,
   `pip3 install pillow`). Without Pillow the end title is skipped.

## 1. The brief (ask, do not invent)

| What | Why |
|---|---|
| The product: name, 1-3 real photos | The label is copied from the photo |
| How it is opened and used (cracked, poured, bitten, peeled, pumped, unwrapped) | Each clip is one of these sounds |
| The brand line (2-5 words), if any | The end title |
| The set (dark marble, wood, linen, a kitchen counter) | |

## 2. Two sounds

Pick the two most satisfying sounds, in the order they happen: the opening, then the use (crack then pour,
unwrap then bite, peel then press). One clip each, 5 s. Hold each shot until its sound finishes: ASMR cuts
slower than any other format here (2.5-5 s a shot).

Write `script.md` (the set, the two sounds, the brand line), copy `assets/edit.template.json` to `edit.json`,
fill it, and run `python3 scripts/check.py edit.json`. **Show the user `script.md` and get a yes before
generating.**

## 3. Macro first frames (two images)

Upload their photo (`python3 scripts/revana.py upload photo.jpg`). Two 9:16 macro frames on `nano-banana-2`
($0.03 each): frame 1 the product closed, the label sharp; frame 2 the moment of use. Prompts in
`references/look.md`. Put them in `plan-frames.json` (shape in `assets/plan.template.json`), run
`python3 scripts/check.py plan-frames.json`, then `python3 scripts/revana.py batch plan-frames.json .` Check
the label letter for letter. Show the user.

## 4. Clips (Seedance 2.5, sound on, no words)

One clip per sound, 5 s, 9:16, `audio: true`, from its frame. Each prompt: the look line, "Consistent with
the first frame.", the one action, slowly, "No dialogue.", "Static camera, very slow push in", the sound
named exactly and "close-mic, crisp and loud, nothing else", and "No music. No on-screen text, no subtitles,
no logos except the product's own label." Run `python3 scripts/check.py plan-clips.json`, then
`python3 scripts/revana.py batch plan-clips.json .` **Show the user the total and get a yes.**

| | 480p draft | 720p |
|---|---|---|
| 2 clips x 5 s | $1.10 | $2.50 |
| 2 frames | $0.06 | $0.06 |
| All in | **about $1.16** | **about $2.56** |

## 5. Cut

`python3 scripts/assemble.py edit.json final.mp4`.

- `python3 scripts/trims.py clips/` shows where each sound is. Start shot 1 just before the first sound
  (mark it `"hook": true`) and let each sound ring out.
- The brand line as `"title"` on the last shot. `"captions": null`. No music, ever: it kills ASMR.
- Then `python3 scripts/check.py final.mp4 --edit edit.json`. Listen on headphones: the sound must be clean,
  with no voice, no music and no hum that Seedance added. If it did, re-run that clip with "nothing else" in
  the sound line (a failed or bad clip is not refunded once it succeeded, so check the prompt first).

## 6. Hand-off

Give the user `final.mp4`, its length, what it cost (the sum of `generation.cost_usd` in the `*.json` files),
and a caption ("sound on") plus three hashtags. Offer 720p or a third sound. Never post anything.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Their own product only, no other logos. No claims in the brand line the user did not give.
- No people's faces: hands only. A failed generation is free and says why: change the prompt.
