---
name: revana-podcast-ad
description: Hot Mic (Revana). Make a 14-25 second vertical podcast-clip ad for a product - two real-looking hosts at studio microphones, cut like a viral podcast short, talking the product up the way hosts actually do (a confession, push-back, the product in one breath, a grudging yes), every line spoken in the clips, the real label on camera, subtitles, -14 LUFS. Claude writes the exchange, casts the two hosts, draws a first frame of each with the product in it, generates the talking clips on Revana (Seedance 2.5 with sound, Nano Banana) and cuts the ad. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "a podcast ad", "a podcast clip ad", "two people talking about my product", "a fake podcast clip", "a host-read style ad", or pastes one of those clips and says "make me one".
---

# Hot Mic, the Revana podcast clip ad

The ad that does not look like an ad: a 15-20 second clip from a podcast that does not exist, two hosts at
their microphones, one confesses something about their day, the other pushes back, the product comes up the
way it would in real talk, and the sceptic ends up won over. Four shots, alternating hosts, the label on
camera twice.

Read `references/look.md` (the studio look, the hosts, every prompt) before you write anything.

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
| The one claim worth saying out loud (no crash, no sugar, ships in a day) | The third line is built on it |
| Who buys it (age, vibe) | Casts the hosts |
| Anything that must not be said (health claims, competitors by name) | |

Never invent a claim the user did not give you: health, money and "clinically" claims come from them or
not at all.

## 2. Write the exchange

Four lines, alternating hosts, 4-12 words each, each one fitting in a 5 s clip with a breath before it:

1. **Host A, the hook**: a confession or a hot take, mid-conversation, no hello ("Okay, confession. I
   stopped drinking coffee after lunch.").
2. **Host B, the push-back**: teasing, specific, a little rude ("You? Mister four espressos? What
   happened?").
3. **Host A, the product in one breath**: holds it up, label to camera, names it and the one claim ("This.
   Yuzu, a little fizz, no crash at four.").
4. **Host B, the grudging yes**: tries it on mic, short ("Okay. That's annoyingly good.").

Real talk, not ad copy: no "introducing", no "game-changer", no price, no call to action. The caption the
user posts can carry the link.

Write `script.md` (the two hosts with age, look and voice; one row per shot: who, the line, the action).
Copy `assets/edit.template.json` to `edit.json`, fill it, and run `python3 scripts/check.py edit.json`.
**Show the user `script.md` and get a yes before generating.**

## 3. Hosts, product, first frames (images)

- **Product:** upload their photo (`python3 scripts/revana.py upload photo.jpg`); every frame passes it in
  `image_urls` and the prompt names the words on the label.
- **Hosts:** two invented adults who look different at a glance (hair, colour of top), each described word
  for word the same in every prompt. Never a real podcaster or a real person's likeness.
- **First frames:** one 9:16 frame per host (`nano-banana-2`, $0.03), a medium close-up at a boom-arm
  microphone, headphones on, the product in hand or on the desk. Two frames cover four clips: clips 1 and 3
  start from host A's frame, 2 and 4 from host B's. Prompts in `references/look.md`.

Put them in `plan-frames.json` (shape in `assets/plan.template.json`), run
`python3 scripts/check.py plan-frames.json`, then `python3 scripts/revana.py batch plan-frames.json .`
Look at both frames: real skin, the label right letter for letter, the face in the upper-middle (the
subtitles sit low). Show the user. A frame costs $0.03 to redo; a clip $0.55.

## 4. Clips (Seedance 2.5, sound on)

One clip per line, 5 s, 9:16, `audio: true`, from that host's first frame (`image_url`). Each prompt: the
look line, "Consistent with the first frame.", the action, the line in quotes with how it is said,
`The speaker is <Name>, <voice>.` (word for word the same for that host every time),
`One speaker only, clear lip sync.`, "Static camera" (podcast clips do not move much), the sound
("close-mic podcast voice, quiet room"), and "No music. No on-screen text, no subtitles, no logos except the
product's own label."

Put them in `plan-clips.json`, run `python3 scripts/check.py plan-clips.json`, then
`python3 scripts/revana.py batch plan-clips.json .` It quotes every job, prints the total and asks before
spending. **Show the user the total and get a yes.** Re-running is safe: finished files are skipped and
nothing is billed twice.

| | 480p draft | 720p |
|---|---|---|
| 4 clips x 5 s | $2.20 | $5.00 |
| 2 frames | $0.06 | $0.06 |
| All in | **about $2.30** | **about $5.10** |

A clip takes 3-15 minutes: run the batch in the background and say it is rendering.

## 5. Cut

`python3 scripts/assemble.py edit.json final.mp4`.

- `python3 scripts/trims.py clips/` prints where the voice is in each clip. Start each shot a few frames
  before its line and cut a beat after it: podcast clips feel fast because there is no air between lines.
  Seedance often puts a laugh or a sip before the line: keep the sip (it sells the product), cut the laugh.
  `"punch": 1.2` crops in on a shot when two cuts come from the same clip.
- Subtitles `"mode": "subtitles"`, one line at a time, timed to the clip's own voice. A wrong word is fixed
  in `say`, never by regenerating.
- No music: a podcast has none. Keep the room tone.
- Then `python3 scripts/check.py final.mp4 --edit edit.json`, and a frame sheet
  (`ffmpeg -i final.mp4 -vf "fps=2,scale=144:-1,tile=8x5" -frames:v 1 sheet.jpg`). Look for a host whose
  face changed between their two shots, a melted label, a subtitle over a mouth.

## 6. Hand-off

Give the user `final.mp4`, its length, what it cost (the drop in `revana.py balance`, or the sum of
`generation.cost_usd` in the `*.json` files beside the outputs), and a caption written like a podcast clip
post ("we did not expect this one"), plus three hashtags. Offer a 720p re-render or a second episode with the
same hosts. Never post anything yourself.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Invented hosts only: no real podcaster, celebrity or private person, no "as seen on" a real show.
- Adults only. Real brands only when they are the user's own. No claims the user did not give you.
- A failed generation is free and says why: change the prompt, do not resend it.
