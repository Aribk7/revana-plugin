# What was measured

The original (https://www.instagram.com/reels/DfDWvythYKc/, 1080x1920, 64.1 s, 175K likes) was taken
apart with rea-video (https://github.com/JuneYaooo/rea-video): cut detection, caption reading, voice and
music separation. Every shot was then looked at by eye and the dialogue transcribed from the separated
voice. Where the tool and the eye disagreed, the eye is what this skill uses, and it says so below.

## Pace

| | |
|---|---|
| Length | 64.1 s |
| Shots | 55 |
| Average shot | 1.17 s (median 1.12 s) |
| Shortest, longest | 0.20 s (a mouse click), 2.68 s (the buyer's plan) |
| Under 1 s / 1-2 s / over 2 s | 23 / 27 / 5 shots |
| Cuts per minute | 50.5 |
| Cuts on the music's beat | 4% (chance is 10%): the cuts follow the lines, not the music |

`scripts/check.py` holds these as targets: 55-75 s, 42-70 shots, 0.95-1.5 s average, nothing over 3.2 s.

## How each shot was made

| Kind | Shots | Seconds | Share |
|---|---|---|---|
| AI video in a 3D-cartoon look (image to video) | 40 | 48.3 | 75% |
| Stills with a push-in | 9 | 6.9 | 11% |
| Rewind (an edit of other shots) | 1 | 1.6 | 3% |
| Real phone footage | 5 | 7.2 | 11% |

rea-video without a vision model labelled five of the cartoon shots (1, 4, 10, 22, 34) "3D render" and
none of the last five as real footage. By eye: the cartoon shots are AI video, not a rendered 3D scene (small text on props is garbled,
background detail drifts, motion floats, and the source is 24 frames a second), and shots 51-55 are real
footage (real licence plates, real signage, handheld shake). The fused report still counts only two of
the five as real; the table above is the corrected count.

## Captions

- White bold sans capitals, a thin dark edge and a soft shadow. No box, no colour, no emoji.
- Rows are 3.3% of the frame height (about 58 px type on a 1080-wide frame), two rows at most.
- Centred at about 71% of the way down, always the same place.
- A phrase of two to five words at a time, changing as it is said: "WAIT." then "I CAN MAKE" then
  "MONEY FROM THIS!". About 30 phrases for 19 lines. (rea-video counted 45 text events; a third of
  them are words on props and the hero's shirt, which its text reader cannot tell from captions.)
- Punctuation kept, including "?!".
- Nothing over the real footage.

`assemble.py` reproduces this as `"captions": {"mode": "phrases"}`.

## Sound

- **Voices**: spoken on screen by the characters with lip sync, 19 lines, about a third of the running
  time. Seven speakers. rea-video guessed "voice-over" because the voice runs across cuts; the mouths
  move with the words, so it is dialogue, and three lines are laid over the next shot on purpose.
- **Music**: one instrumental bed, 172 beats a minute (or 86 felt in half time), A minor. It is not
  there for the cold open; it comes in on the rewind (about 6 s), changes section near 12, 30, 48 and
  57 s, and is cut off at full level on the last frame. Whether it is a library track or generated
  could not be told, and the style could not be heard by the tool: choose it, do not copy it.
- **Effects**: about 40 short sounds. 34 land on something appearing (a window, a logo, a document),
  the rest on cuts. Most are the sounds of the action itself: clicks, tape, a door, running feet.
- **Level**: quiet for a reel, -20 dBFS average. `assemble.py` mixes to -14 LUFS, the level the
  platforms play at.

## Look

- Shot sizes: 61% medium close-up, 23% close-up, 10% medium. Faces fill the frame.
- Camera: 68% of shots move, almost always a slow push-in; 27% are locked off.
- Light: soft and frontal, warm (3000-4000 K) at home and in the office, cold blue-grey in the buyer's
  boardroom, gold in the room where the good deal is signed. Backgrounds blurred.
- One hard rule: no text in the generated picture except on props, where it is the story (the number
  on the contract, the two prices, the plan on the wall, the offer email, the logo).

## The post

Caption: "Based on my own story 💸", then "Comment "STORE" to build yours in one click. For free.",
then three hashtags. The ask is in the caption, not in the video.

## Doing this to another reel

1. Install rea-video (needs ffmpeg and Python 3.10+):
   `pipx install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"`.
2. `rea-video decompose reel.mp4 -o out/reel --lang en`, then `rea-video summary out/reel/breakdown.json`.
3. Look at `out/reel/storyboard.jpg` and the per-shot sheets in `out/reel/shots/`, run
   `rea-video review out/reel`, fill in `review_answers.json` with what you see, and
   `rea-video apply-review out/reel --by Claude`. Without this step the AI / real / 3D calls are guesses.
4. Transcribe `out/reel/stems/vocals.wav` for the lines; `out/reel/packaging/subtitles.srt` has the
   caption timing.
5. Rewrite `references/blueprint.md` and `assets/edit.template.json` from the shot list, and the
   targets at the top of `scripts/check.py` from the summary. The scripts do not change.
