---
name: revana-viral-reel
description: Origin Story (Revana). Remake the "$38 million. Ready to sign?" founder reel (3.7M views, 175K likes) with someone else's true story - a 64-second 3D-animated short that opens on the deal, rewinds to childhood, cuts every 1.2 seconds and ends on real footage. Built from a shot-by-shot rea-video breakdown of the original, so the 55 shots, their lengths, the rewind, the caption style and the sound are copied exactly and only the story changes. Uses one Revana API key (Seedance 2.5, Nano Banana Pro, Suno). Use when someone asks for "my founder story as an animated reel", "a video like Lior's 38 million reel", "the based on my own story format", "turn how I built or sold my company into a cartoon", or pastes that reel and says "make me this".
---

# Origin Story, the Revana viral reel

One reel, taken apart shot by shot with rea-video and rebuilt as a template. The user brings a true story
and a few real clips; you fill 55 slots, generate the shots on Revana, and cut them with
`scripts/assemble.py` to the original's timing. The original: https://www.instagram.com/reels/DfDWvythYKc/

Read `references/blueprint.md` before anything else. It is the whole video, slot by slot.
`references/breakdown.md` has what was measured (pace, captions, sound) and how to do the same to
another reel.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard → API keys → Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600). Never print it back.
2. `ffmpeg -version` and `python3 -c "import PIL"`. Install what is missing (`brew install ffmpeg`,
   `pip3 install pillow`). Without Pillow the cut has no captions, and `assemble.py` only says so in one
   line: if `python3` has no Pillow, run the scripts with a Python that does.

## 1. Get the story (ask, do not invent)

This format only works for a true story with a real ending on camera. Ask for what you cannot know:

| Slot | What you need | In the original |
|---|---|---|
| HERO | The founder: 3-5 clear photos, and one outfit to wear at every age | Black t-shirt with [BETA] on it |
| N1 and BUYER | The offer he turned down, and who made it | $38 million, an older man in a suit |
| The price of yes | What that buyer would have done, in two short steps | "Cut costs", "squeeze out the profits" |
| The trigger | The childhood no that started it, and the kid's answer | "You want a new phone? Buy it yourself!" "Fine! I will!" |
| The first hustle | The first thing he sold and the gap he spotted | The same phone at $20 and $40 |
| Too much | What broke, and the three-word fix that became the company | "I can't manage all this!" "I'll automate it." |
| COMPANY | Name and logo | AutoDS |
| ALLY 1, ALLY 2 | Two people who bring the news (photos if they are real) | Two co-founders |
| BIGNAME, N2, PARTNER | The better deal: who, how much, who shook his hand | Fiverr, $92,000,000 |
| REAL | 5 short vertical clips or photos that prove it, best one last | Billboard, car, jet steps, car door, car and jet |

If the story has no second offer, keep the shape and change the meaning: any "no" that led to a better
"yes" fits acts G to J (a job turned down, an investor refused, a first product killed). If there is no
real footage, say so plainly: the ending is what people comment on, and stills of AI characters do not
replace it. Offer a different skill (revana-viral-video) for stories that are not true.

## 2. Write the 55 shots

Copy `assets/edit.template.json` to the project as `edit.json` and write `script.md` beside it: the
blueprint's table with every `<...>` replaced. Rules that come from the original:

- Keep the order, the kind of each shot and its length. Change who, what and the words.
- 19 lines, 87 words in all, none over 10. Most are 2-6. Count them: `check.py` does.
- The first word is spoken at 0.0 s. No logo, no title, no "this is the story of".
- No narrator and no text cards. The time jump is the rewind; numbers live on props (a contract, a
  screen, a cheque) and in the lines.
- Three lines carry over the next shot (the listener's face): shots 7, 35 and 37 use `"sound"`.
- Shots 19-21 repeat shots 15-16 faster. Shot 41 repeats shot 29 with the other ally. Shot 38 (the pen
  pushed back) answers shot 1 (the pen pushed forward). Keep these echoes; they are why it feels written.
- The same outfit on the hero at 12 and at 30.

Then `python3 scripts/check.py edit.json`. It compares the plan with the original's numbers and fails on
anything off, including a `<...>` you forgot. Show the user `script.md` and get a yes before generating.

### A short version (20-30 s)

For an ad or a teaser, keep the pace and cut the acts (the table is in `references/blueprint.md`):
cold open on the problem at its worst, rewind, how it got that bad in inserts, the low point in two
lines, someone runs in with the answer, the answer on a screen, the payoff, a closing picture. About
22 shots, 8-10 lines, 35-40 words, 10-12 clips ($12 at 720p). Check it with
`python3 scripts/check.py edit.json --seconds 25`. A short version may end on an end card (the logo, the
address, one line) instead of real footage; say so to the user, because the real ending is what makes
the long one land.

## 3. Characters and stills

Read `references/prompts.md`. One character sheet per person per age with `nano-banana-pro`, from their
photos (`revana.py upload photo.jpg`, then the URL in `image_urls`). Then the 9 stills and a first frame
for each of the 35 clips, 9:16. Look at every image before it moves: right face, right outfit, the
number on the contract spelled right, no stray text.

## 4. Clips

35 Seedance 2.5 clips of 4-6 s, each cut down to 0.2-2.7 s in the edit. `references/blueprint.md` lists
them (a1 ... j6) with which shots each one feeds. Dialogue is spoken in the clip (`audio: true`), one
speaker per clip, the same voice description every time that character talks.

Put everything in `plan.json` and run `python3 scripts/revana.py batch plan.json .` It quotes every job,
prints the total and the balance, and asks before spending. **Show the user that total and get a yes
before the first paid run.** Re-running is safe: finished files are skipped, nothing is billed twice.

A clip takes 5 minutes on a quiet day and up to 20 on a busy one, whatever the estimate says. Run the
batch in the background and tell the user it is rendering. If the run is cut off, the clips still finish
on Revana: run the same command again and it downloads them without charging again.

What it costs, from Revana's list prices (the batch quote is the real number):

| Version | Clips | 480p | 720p |
|---|---|---|---|
| Full: every moving shot is a clip | 35 (about 155 s) | about $19 | about $41 |
| Lean: the 10 quietest moving shots become stills | 25 (about 110 s) | about $14 | about $30 |

Offer the lean 480p version as a draft when the user is unsure; the edit is the same either way.

## 5. Sound

- Lines and room sounds come out of the clips. Mute a clip (`"audio": false`) only when it has no line
  and its sound adds nothing.
- Music: one instrumental `suno-v6` track (see prompts.md). It starts on the rewind, sits under the
  dialogue at about 0.16, and rises to about 0.6 for the real ending, where nobody speaks.
- Effects: the rewind and the whip make their own. Add a `"hit"` on the shocked face and the door, a
  `"ding"` when the idea lands, a `"pop"` as the windows multiply. The original has about 40; most are
  the clips' own clicks, tape and footsteps.

## 6. Cut and check

`python3 scripts/assemble.py edit.json final.mp4` (the format is at the top of the script).

- `python3 scripts/trims.py clips/` prints where the sound is in every clip and a first `trim` for each.
  Seedance starts a line 0.6-3 s into a clip. Then look at the clip: keep the shot lengths from the
  template; move the trim window, do not stretch it. A line with a long pause in it is two shots from
  the same clip (a jump cut), not one long one.
- The first word has to land in the first half second. If the opening clip starts with an action and the
  line comes late, put the line's sound under the action with `"sound"` and cut to the speaker mid-line.
- Leave `"fps"` out: the cut takes the clips' own frame rate (24 for Seedance). Forcing 30 repeats every
  fifth frame and looks like the player lagging.
- Captions are `"mode": "phrases"`: white bold capitals, small, low in the frame, a phrase at a time.
  Do not make them bigger. The original's are 3.3% of the frame height and it did 3.7M views.
- Then `python3 scripts/check.py final.mp4 --edit edit.json`: length, cut rate, whether every cut in the
  picture is where the plan put it (a picture that has slid against its sound and captions fails
  here), and whether it will play smoothly (even frame timing, a soundtrack with no holes). A file
  that fails the last two stalls in players.
- Watch it before the user does. You cannot play it, so do what comes closest:
  - Picture: a sheet of five frames a second
    (`ffmpeg -ss 0 -t 9 -i final.mp4 -vf "fps=5,scale=168:-1,tile=15x3" -frames:v 1 sheet0.jpg`, then
    `-ss 9`, `-ss 18`...). Look for a face that drifted, a caption on a mouth or over a bright flat
    area where it cannot be read, a prop in the wrong colour, a shot that says nothing.
  - Sound: the level of every shot (`ffmpeg -ss T -t D -i final.mp4 -vn -af volumedetect -f null -`).
    A shot at -91 dB is dead air: give it its own sound back, a sound effect, or start the music earlier.
  - Words: transcribe the finished file if you can and compare with the script. A clipped first word
    means the trim starts too late.
  Fix what you find and cut again; the cut is free. Regenerate a shot only when the edit cannot save it,
  and tell the user what it costs.
- If rea-video is installed, run it on `final.mp4` and put its summary next to the numbers in
  `references/breakdown.md`: shots, cuts per minute, subtitle lines, where the voice sits.

## 7. Hand-off

Give the user the file, its length, the cost (sum of `cost_usd` in the `*.json` files beside the
outputs) and the post caption in the original's shape: `Based on my own story 💸`, a blank line,
`Comment "WORD" to <get one free thing>`, three hashtags. Never post anything yourself.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- True stories only, told by the person they happened to, with their photos and their say-so. Real
  companies appear when they are part of that person's own story; never put a real logo or a real
  person into something invented. Other real people (the buyer, the parent) get an invented look unless
  they agreed to be shown.
- Write "3D animated feature film look" in prompts, never a studio's name.
- This copies a structure, not a video: do not reuse the original's lines, names, numbers or footage.
- A failed generation is free and says why: change the prompt, do not resend it.
