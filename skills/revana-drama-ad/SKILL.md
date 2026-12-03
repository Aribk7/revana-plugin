---
name: revana-drama-ad
description: Cliffhanger (Revana). Make a 20-35 second vertical drama ad for a product, shot and cut like a premium streaming show - real-looking people, warm practicals against cool window light, a muted grade, a hard cut every 2-3 seconds, the lines spoken in the clips, a cold open, a twist and the product as the payoff. The format of the cinematic "AI drama" brand ads that get 2-5M views on Instagram. Claude writes the scene, draws the cast, the places and the product, generates the shots on Revana (Seedance 2.5 with sound, Nano Banana Pro) and cuts the ad with subtitles at -14 LUFS. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "a drama ad", "a cinematic ad for my product", "an AI short drama for my brand", "a mini series ad", "a K-drama style ad", "a dialogue scene that sells X", or pastes one of those reels and says "make me one for my product".
---

# Cliffhanger, the Revana drama ad

A short scene with real-looking people that sells a product without looking like an ad: someone gets hit,
caught, embarrassed or surprised in the first second, a second person makes it worse, a twist turns it, and
the product is how it ends. It is shot like a premium streaming drama and cut every 2-3 seconds.

The reference is a speculative eyewear campaign by @socialxtraordinaire (29.6 s, 5.57M views):
https://www.instagram.com/reel/DfPvYd8q1FF/. `references/showcase.md` has it shot by shot. Copy its
structure and its pace, never its lines, people or brands.

Read `references/look.md` (the house look, and every prompt) and `references/shots.md` (the 12-shot
sequence and how a scene between two people is covered) before you write anything.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard -> API keys -> Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600), or use `REVANA_API_KEY`. Never print it back,
   never put it in a file in the project. Revana is the cheapest place to run Seedance 2.5, and one key
   pays for the video, the images and (if asked) the music.
2. `ffmpeg -version` and `python3 -c "import PIL"`. Install what is missing (`brew install ffmpeg`,
   `pip3 install pillow`). Without Pillow the cut has no subtitles.

## 1. The brief (ask, do not invent)

| What | Why |
|---|---|
| The product: name, what it does, 2-5 real photos or the product page | The product's look comes from its photos; a made-up label ruins the payoff |
| Who buys it (age, taste) and the platform | Sets the cast and the place |
| The feeling the ad should leave: funny, romantic, tense, petty | Picks the twist |
| Length (default 25-30 s) and anything that must or must not be said | |
| Logos and claims they can use | A health or money claim needs their wording, not yours |

If the user has no idea for the scene, pitch three in one line each, built on the shape below, and let
them pick. Never put a real person's face or name in it, and never use a brand that is not the user's
unless they say it is a spec piece; then say so in the caption ("spec ad, not affiliated").

## 2. Write the scene

The shape of every one of these (about 28 s, 12-16 shots, 6-9 lines):

1. **Cold open (0-3 s)** on the strongest frame: the hit, the spill, the slap, the catch. No wide, no
   logo, no title. The product is already in the picture, worn or held, but nobody mentions it.
2. **The accusation (3-12 s)**: two people, shot-reverse-shot, short lines ("seriously?" "that wasn't me.").
   Each line 1-8 words. Hold a reaction with no line at least once.
3. **The twist (12-20 s)**: a third person, or a reveal that flips who was wrong (the culprit is grandma;
   the "ex" is his sister; the stain was the point). One tracking shot or a whip at most.
4. **The payoff (20-28 s)**: the product does the turn (she takes the glasses off to look again; the lip
   balm is what he notices; the bag is what she came back for). A product close-up with the label crisp,
   then the closing line on the two of them. Optional end card: product photo, name, one line.

Write `script.md` (title, cast with ages and voices, places, then one row per shot: time, shot size from
the 12-shot sequence, what we see, who speaks and the line). Then copy `assets/edit.template.json` to the
project as `edit.json`, fill it, and run `python3 scripts/check.py edit.json`. Mark product shots with
`"product": true`. **Show the user `script.md` and get a yes before generating anything.**

Rules for the lines: people talk like people (half sentences, interruptions), nobody explains the
product, nobody says its name more than once, and the last line is a callback, not a slogan.

## 3. Cast, places, product (images)

Every person is an original adult, 18 or older: a story about a teenager casts a young adult. No real
person's likeness, however the brief puts it ("someone like ..." means the vibe: age, energy, styling).

- **Cast:** one 4-view turnaround per person (and per version, for a before and after), `nano-banana-pro`
  1:1 2K (`gpt-image-2` if the user prefers). Prompts in `references/look.md`.
- **Places:** one hero plate per location, 16:9, no people. A different angle on the same place is its own
  plate (`Street`, `Street_shop`).
- **Product:** upload the user's photos (`revana.py upload photo.jpg`) and make one clean reference from
  them; the label copied letter for letter.
- **First frames:** one 9:16 frame per clip, made from the sheets, the plate and the product
  (`image_urls`), framed as the shot list says.

Put them in `plan-images.json` (`assets/plan.template.json` shows the shape), run
`python3 scripts/check.py plan-images.json`, then `python3 scripts/revana.py batch plan-images.json .`.
Images are $0.04 each (Nano Banana Pro 2K). Upload each result you will reference later
(`revana.py upload stills/x.png`) and use that URL.

Look at every image before it moves: the same face in every frame, the same clothes, the product right
(shape, colour, every letter), adult faces, no stray text, nothing important in the top 15% or the
bottom 20% (the app's buttons and the subtitles land there). Show the user the cast and the product
before any clip renders.

## 4. Clips (Seedance 2.5, sound on)

One clip per line or beat, 4-6 s, 9:16, `audio: true`, from its first frame (`image_url`). Each clip is
cut down to 1.5-3 s in the edit, and one clip often gives two cuts (the line, then the listener).

- **One speaker per clip**, and say it: `The speaker is Mina, <voice description>. One speaker only.`
  The voice description is word for word the same every time that person talks, or the voice changes.
- The line goes in the prompt in quotes, with who says it to whom and how ("says flatly, not looking up").
- Open with the house-look line, end with "No music. No on-screen text, no subtitles." (`references/look.md`).
- **A first frame (`image_url`) cannot be combined with reference images, video or audio.** For a shot
  with no first frame (a camera move the frame would fight), pass the sheets and the plate in
  `image_urls` instead and describe the opening frame in words.
- Sound: the line, room tone and effects (snow underfoot, cutlery, rain on glass). No music by default.

Put them in `plan-clips.json`, run `python3 scripts/check.py plan-clips.json`, then
`python3 scripts/revana.py batch plan-clips.json .` It quotes every job, prints the total and the
balance, and asks before spending. **Show the user that total and get a yes before the first paid run.**
Re-running is safe: finished files are skipped and nothing is billed twice.

Prices (the batch quote is the real number): Seedance 2.5 from a first frame with sound bills
**$0.25/s at 720p** and **$0.11/s at 480p**. A typical 28 s ad is 8 clips of 5 s:

| | 480p draft | 720p |
|---|---|---|
| 8 clips x 5 s | about $4.40 | about $10 |
| ~14 images (cast, places, product, first frames) | about $0.60 | about $0.60 |
| All in | **about $5** | **about $11** |

Offer the 480p draft first when the user is unsure; the edit is the same. A clip takes 3-10 minutes, up
to 20 on a busy day: run the batch in the background, say it is rendering, and run the same command
again if it is cut off (it downloads what finished without charging again).

## 5. Cut

`python3 scripts/assemble.py edit.json final.mp4` (the format is at the top of the script).

- `python3 scripts/trims.py clips/` prints where the sound is in every clip. **Seedance starts a line
  0.5-1.7 s into a clip:** trim that lead-in, start the shot a few frames before the first word. Keep
  every shot 1.5-3 s; a line that runs longer carries on over the listener's face (`"sound"`).
- The cold open lands in the first second: an impact (`"sfx": "hit"`) or the first word.
- Subtitles are `"mode": "subtitles"`: small lowercase lines, low-centre, timed from each shot's own
  speech. Fix a wrong word in `say`, never by regenerating.
- The mix is normalised to **-14 LUFS** (`"loudness": -14`). No music unless the user asked; then one
  quiet `suno-v6` instrumental ($0.08) at 0.10-0.15 under the lines.
- Leave `"fps"` out: the cut takes the clips' own 24 fps.
- Then `python3 scripts/check.py final.mp4 --edit edit.json`: length, cut rate, loudness, cuts where the
  plan put them, even frame timing, a soundtrack with no holes.
- Watch it the closest way you can: a sheet of frames
  (`ffmpeg -i final.mp4 -vf "fps=2,scale=144:-1,tile=10x6" -frames:v 1 sheet.jpg`), the level of every
  shot (`ffmpeg -ss T -t D -i final.mp4 -vn -af volumedetect -f null -`), and a transcript compared with
  the script if you can make one. Look for a face that drifted, a subtitle over a mouth, a clipped first
  word, a shot at -91 dB. The cut is free: fix and cut again. Regenerate a clip only when the edit cannot
  save it, and quote it first.

## 6. Hand-off

Give the user `final.mp4`, its length, what it cost (the drop in `revana.py balance` from the start, or the sum of
`generation.cost_usd` in the `*.json` files beside the outputs) and a caption in the reference's shape: a title that tells a story (`PART I - <the twist as a
line>`), one line about the product, three hashtags. Offer a PART II: the same cast and places, a new
twist, only the new clips to pay for. Never post anything yourself.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Adults only. Original people only: no celebrity, influencer or real person's look or name.
- Real brands only when they are the user's own, or a spec piece the user labels as one.
- Prompts say "premium streaming drama" and "cinema camera", never a show's, studio's or director's name.
- A failed generation is free and says why: change the prompt, do not resend it.
