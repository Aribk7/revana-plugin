---
name: revana-ugc-ad
description: Selfie Cam (Revana). Make a 12-20 second vertical UGC-style phone review ad - one creator-style person films themselves on their phone front camera, holds the product up, says the hook, the one claim and a verdict, jump-cut like a real TikTok review, every line spoken in the clips, the real label on camera, subtitles, -14 LUFS. Claude writes the three lines from the user's real review or claim, casts an invented creator, draws one selfie first frame with the product, generates the talking clips on Revana (Seedance 2.5 with sound, Nano Banana 2) and cuts the ad. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "a UGC ad", "a TikTok-style review", "someone talking about my product to camera", "a creator ad", "a selfie video ad", or pastes a phone review and says "make me one".
---

# Selfie Cam, the Revana UGC phone review ad

The most-run video format on Meta and TikTok: a person, their phone, your product, three lines. Hook in the
first second, the one thing it does, a verdict. Three 4-second clips from one selfie frame, cut with a
jump-cut zoom so it reads as a real phone take.

Read `references/look.md` (the phone look, the creator, every prompt) before you write anything.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard -> API keys -> Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600), or use `REVANA_API_KEY`. Never print it back.
2. `ffmpeg -version` and `python3 -c "import PIL"`. Install what is missing (`brew install ffmpeg`,
   `pip3 install pillow`). Without Pillow the cut has no subtitles.

## 1. The brief (ask, do not invent)

| What | Why |
|---|---|
| The product: name, what it does, 1-3 real photos | The label is copied from the photo |
| A real review, or the one claim the user stands behind | Line 2 is built from it, word for word |
| Who buys it (age, vibe, where they would film: kitchen, car, bathroom, desk) | Casts the creator and the room |
| Anything that must not be said | |

**Honesty rules (say them to the user):** this is a creator-style ad, not a real customer. Never write
"I'm a real customer", never invent a review, star rating or result. Use the user's real review text or
their own claim. Tell them to label the post as an ad (and as AI-made where the platform asks).

## 2. Write the three lines

Three lines, 5-9 words each (a 4 s clip holds about 9 words with a breath):

1. **The hook**, at once, no hello: a result or a confession with the product already in hand ("Okay, this
   fixed my four p.m. crash.").
2. **The one thing**, from the user's claim, tapping the label ("Yuzu, a little fizz, and no crash at four.").
3. **The verdict**, using it on camera, personal and specific ("Honestly? I keep a pack in my car now.").

Talk like a person on their phone, not ad copy: no "introducing", no "game-changer", no price, no "link in
bio" in the clip (the post caption carries the link).

Write `script.md` (the creator: age, look, voice, the room; one row per clip: the line, the action). Copy
`assets/edit.template.json` to `edit.json`, fill it, and run `python3 scripts/check.py edit.json`.
**Show the user `script.md` and get a yes before generating.**

## 3. Creator, product, first frame (one image)

- **Product:** upload their photo (`python3 scripts/revana.py upload photo.jpg`); the frame passes it in
  `image_urls` and the prompt names the words on the label.
- **Creator:** an invented adult, described word for word the same in every prompt. Never a real
  influencer, never a real person's likeness, never someone who looks under 18.
- **First frame:** one 9:16 selfie frame (`nano-banana-2`, $0.03): arm's-length front-camera angle, real
  room, natural light, the product held next to the face, label to camera. All three clips start from it.

Put the product (if needed) and the frame in `plan-frames.json` (shape in `assets/plan.template.json`), run
`python3 scripts/check.py plan-frames.json`, then `python3 scripts/revana.py batch plan-frames.json .`
Look at the frame: real skin, a believable room, the label right letter for letter, no phone in the shot.
Show the user. A frame costs $0.03 to redo; a clip $0.44.

## 4. Clips (Seedance 2.5, sound on)

One clip per line, 4 s, 9:16, `audio: true`, from the selfie frame (`image_url`). Each prompt: the look
line, "Consistent with the first frame.", the action, the line in quotes with how it is said,
`The speaker is <Name>, <voice>.` (word for word the same every time), `One speaker only, clear lip sync.`,
"Handheld, the camera bobs slightly with her arm", the sound ("phone-mic voice, quiet kitchen"), and "No
music. No on-screen text, no subtitles, no logos except the product's own label."

Put them in `plan-clips.json`, run `python3 scripts/check.py plan-clips.json`, then
`python3 scripts/revana.py batch plan-clips.json .` It quotes every job, prints the total and asks before
spending. **Show the user the total and get a yes.** Re-running is safe: finished files are skipped and
nothing is billed twice.

| | 480p draft | 720p |
|---|---|---|
| 3 clips x 4 s | $1.32 | $3.00 |
| 1 frame | $0.03 | $0.03 |
| All in | **about $1.35** | **about $3.05** |

A clip takes 3-15 minutes: run the batch in the background and say it is rendering.

## 5. Cut

`python3 scripts/assemble.py edit.json final.mp4`.

- `python3 scripts/trims.py clips/` prints where the voice is in each clip. Start each shot a few frames
  before its line and cut right after it: UGC has no air between lines.
- The middle shot gets `"punch": 1.25` (a jump-cut zoom). That one cut is what makes it read as a phone
  review and not a commercial.
- Subtitles `"mode": "subtitles"`, timed to the voice. A wrong word is fixed in `say`, never by
  regenerating. No music: the room tone is the realism.
- Then `python3 scripts/check.py final.mp4 --edit edit.json`, and a frame sheet
  (`ffmpeg -i final.mp4 -vf "fps=2,scale=144:-1,tile=8x5" -frames:v 1 sheet.jpg`). Look for a face that
  changed between clips, a melted label, a subtitle over the mouth.

## 6. Hand-off

Give the user `final.mp4`, its length, what it cost (the drop in `revana.py balance`, or the sum of
`generation.cost_usd` in the `*.json` files beside the outputs), and a caption in the creator's voice plus
three hashtags, with #ad. Offer a 720p re-render, a second creator, or a different room. Never post anything.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Invented creators only: no real influencer, celebrity or private person. Adults only.
- No invented reviews, ratings, results or claims: the user's words or nothing. Label it as an ad.
- A failed generation is free and says why: change the prompt, do not resend it.
