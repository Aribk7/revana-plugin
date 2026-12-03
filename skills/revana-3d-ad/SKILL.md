---
name: revana-3d-ad
description: Studio 3D (Revana). Make a 12-25 second vertical 3D animated ad for a product, in the look of a big-studio animated feature - one lovable cartoon character, a tiny story (a bad moment, the product, the world turns bright), the lines spoken in the clips, the product's real label on screen. Claude writes the story, designs the character, draws the first frames with the product in them, animates them on Revana (Seedance 2.5 with sound, Nano Banana) and cuts the ad with subtitles at -14 LUFS. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "a Pixar-style ad", "a 3D animated ad", "a cartoon ad for my product", "an animated mascot ad", "make my product into a Disney-style short", or pastes one of those reels and says "make me one".
---

# Studio 3D, the Revana 3D animated ad

A 15-20 second animated short that sells a product the way family films sell a feeling: one character with a
small, relatable problem, the product as the moment things turn, and a world that changes colour with them.
Three to five shots, two or three short lines, the product's real label in the hero shot.

Read `references/look.md` (the look, the character sheet, every prompt) before you write anything.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard -> API keys -> Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600), or use `REVANA_API_KEY`. Never print it back.
2. `ffmpeg -version` and `python3 -c "import PIL"`. Install what is missing (`brew install ffmpeg`,
   `pip3 install pillow`). Without Pillow the cut has no subtitles.

## 1. The brief (ask, do not invent)

| What | Why |
|---|---|
| The product: name, what it does, 1-3 real photos (a clean packshot is best) | The label is copied from the photo; an invented label ruins the hero shot |
| Who it is for and the one feeling it gives (energy, calm, confidence, relief) | Picks the character's problem |
| The character, if they have one (a mascot, a type of person); else you design one | |
| Length (default 15-20 s) and anything that must or must not be said | |

If they have no idea, pitch three stories in one line each on the shape below and let them pick.

## 2. Write the story

The shape (15-20 s, 3-5 shots, 2-3 lines, each line 2-6 words):

1. **The slump (0-5 s)**: the character in their small bad moment, the world grey or cluttered, the product
   already in frame but ignored. One dry line to themselves ("Three o'clock. Again.").
2. **The turn (5-10 s)**: the character uses the product (opens, sprays, puts on, presses) and something
   magical but physical happens: sparkles, colour flooding the room, plants blooming, paper birds. The
   reaction is the joke ("Oh. Oh, hello.").
3. **The payoff (10-18 s)**: the changed world, the character happy, the product held up with the label to
   camera, and the last line a small callback, never a slogan ("Yuzu. Who knew."). Optional end card.

Write `script.md` (the story in two sentences, the character with age and voice, one row per shot: what we
see, the line, the sound). Copy `assets/edit.template.json` to `edit.json`, fill it, and run
`python3 scripts/check.py edit.json`. **Show the user `script.md` and get a yes before generating.**

## 3. Character, product, first frames (images)

- **Product:** upload their photo (`python3 scripts/revana.py upload photo.jpg`). Every frame passes it in
  `image_urls` and the prompt says the label is exactly the one in the reference, naming the words on it.
- **Character:** an adult (18+), original, described the same way word for word in every prompt (age, hair,
  one signature piece of clothing, glasses or not). No famous character, no studio's character.
- **First frames:** one 9:16 frame per shot, `nano-banana-2` (fast, $0.03) or `nano-banana-pro` 2K ($0.04)
  for the hero shot, with the product photo in `image_urls`. Prompts in `references/look.md`.

Put them in `plan-frames.json` (shape in `assets/plan.template.json`), run
`python3 scripts/check.py plan-frames.json`, then `python3 scripts/revana.py batch plan-frames.json .`

Look at every frame before it moves: the same character in each (hair, glasses, clothes), the label right
letter for letter, nothing important in the top 15% or bottom 20%. Show the user the frames. A wrong frame
costs $0.03 to redo; a wrong clip costs $0.55. Fix it here.

## 4. Clips (Seedance 2.5, sound on)

One clip per shot, 5 s, 9:16, `audio: true`, from its first frame (`image_url`, uploaded with
`revana.py upload`). Each prompt: the look line, "Consistent with the first frame.", the action, the line in
quotes with how it is said, `The speaker is <Name>, <voice>.` (word for word the same every time),
`One speaker only, clear lip sync.`, the camera move, the sound (the pop, the fizz, the shimmer), and
"No music. No on-screen text, no subtitles, no logos except the product's own label."

A first frame (`image_url`) cannot be combined with reference images. Put them in `plan-clips.json`, run
`python3 scripts/check.py plan-clips.json`, then `python3 scripts/revana.py batch plan-clips.json .` It
quotes every job, prints the total and asks before spending. **Show the user the total and get a yes.**
Re-running is safe: finished files are skipped and nothing is billed twice.

Prices (the batch quote is the real number): Seedance 2.5 from a first frame with sound is **$0.11/s at
480p** and **$0.25/s at 720p**.

| | 480p draft | 720p |
|---|---|---|
| 3 clips x 5 s | $1.65 | $3.75 |
| 3-4 frames | $0.12 | $0.12 |
| All in | **about $1.80** | **about $3.90** |

Offer the 480p draft first; the edit is the same. A clip takes 3-15 minutes: run the batch in the
background and say it is rendering.

## 5. Cut

`python3 scripts/assemble.py edit.json final.mp4`.

- `python3 scripts/trims.py clips/` prints where the sound is in each clip. Seedance starts a line 1-2 s in:
  each shot starts a few frames before its sound and ends a beat after the reaction. Keep 1.5-4 s a shot;
  one 5 s clip often gives two cuts (the action, then the line). Put `"punch": 1.25` on the second one: it
  crops in, so the cut reads as a cut and not one long hold (the checker counts a hold over 4.5 s).
- The opening lands in the first second: start on the action or the sigh, never on a still frame.
- Subtitles `"mode": "subtitles"`, timed from each shot's own sound. Fix a word in `say`, never by
  regenerating.
- Music: none by default (the clips carry the room and the effects). If the user wants a score, one
  `suno-v6` instrumental (whimsical, light orchestral, $0.08) under the lines at 0.10-0.15 and
  `"music_asked": true`.
- Then `python3 scripts/check.py final.mp4 --edit edit.json`, and look at it: a frame sheet
  (`ffmpeg -i final.mp4 -vf "fps=2,scale=144:-1,tile=8x5" -frames:v 1 sheet.jpg`). Look for a face that
  drifted between shots, a label that melted, a subtitle over the can. The cut is free: fix it and cut again.

## 6. Hand-off

Give the user `final.mp4`, its length, what it cost (the drop in `revana.py balance`, or the sum of
`generation.cost_usd` in the `*.json` files beside the outputs), and a caption: one line of the story, one
line about the product, three hashtags. Offer a 720p re-render of the same plan, or a second episode with
the same character. Never post anything yourself.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Original characters only: no studio's, film's or franchise's character, and never a studio's or film's
  name in a prompt ("3D animated feature-film look", not a studio name).
- Adults only, even as cartoons. Real brands only when they are the user's own.
- A failed generation is free and says why: change the prompt, do not resend it.
