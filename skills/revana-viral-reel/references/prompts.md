# Prompts for the shots

All calls go to `https://api.revana.si/v1/generations` through `scripts/revana.py`. API reference:
https://revana.si/llms.txt. Live models and options: `GET https://api.revana.si/v1/models`.

## The look line

Start every image and clip prompt with the same sentence, so 44 pictures look like one film:

> 3D animated feature film style, stylised characters with big expressive eyes, soft subsurface skin
> shading, shallow depth of field, cinematic light.

Then the light for the scene, the same words every time that scene comes back:

| Scene | Light |
|---|---|
| The buyer's boardroom (acts A, H) | cold blue-grey daylight, dark glass and black stone, overcast skyline |
| Childhood home (acts C to F) | warm golden afternoon light, cream walls, wood; at the computer, the screen lights his face |
| The office (acts F, G, I) | warm late-afternoon sun through big windows, beige walls, the logo on the far wall |
| The better boardroom (act J) | golden sunset through floor-to-ceiling windows, warm wood table |

## Character sheets (nano-banana-pro)

One sheet per person per age. Upload the person's photos first (`revana.py upload photo.jpg`).

```json
{"model": "nano-banana-pro",
 "input": {"prompt": "<look line> Character reference sheet of HERO: the same person as in the photos turned into a 3D animated character, keep the face shape, hair, brows and skin tone. Late 20s, <hair>, <beard>, wearing <the signature outfit>. Front view and three-quarter view side by side, full body, plain light grey background.",
           "image_urls": ["<photo 1>", "<photo 2>"], "aspect_ratio": "16:9", "resolution": "2K"}}
```

YOUNG HERO: the same prompt with "as a 12-year-old boy, the same hair and the same <signature outfit>",
and the adult sheet added to `image_urls`. BUYER, PARENT and PARTNER get invented looks unless the real
people agreed to appear; make them easy to tell apart at a glance (the original: a bald man with a grey
moustache in a navy three-piece suit; a grey-haired father in a blue polo; a man in a black blazer).
ALLY 1 and ALLY 2 differ by hair and shirt colour (red hair and green shirt; dark curls and blue shirt).

## First frames and stills (nano-banana-pro, 9:16)

```json
{"model": "nano-banana-pro",
 "input": {"prompt": "<look line> <scene light>. Vertical frame. Over the shoulder of HERO (from the reference sheet, back of his head and one shoulder, soft, on the left edge): BUYER (from the reference sheet) sits across a black stone boardroom table, both hands flat on it, a black pen lying between them, leaning forward with a confident half smile. Medium shot, eye level. No text anywhere.",
           "image_urls": ["<hero sheet>", "<buyer sheet>"], "aspect_ratio": "9:16", "resolution": "2K"}}
```

Framing words that match the original: "extreme close-up, the face fills the frame" (shots 3, 5, 35,
44), "two-shot in profile" (8), "high wide from a corner of the ceiling" (28, 32, 40), "low angle from
the table top" (39), "insert, hands only" (15-17, 19-21, 38, 48).

Props with words on them are stills or first frames, and the only place text is allowed. Spell it out
and keep it short:

- The contract (shots 2, 48): `a printed page titled "ACQUISITION AGREEMENT" with "$38,000,000" in bold`.
- The two prices (13): `an old beige CRT monitor showing a shopping page: the same phone twice, one tagged "$20", one "$40"`.
- The plan (34): `a dark wall screen reading "POST-ACQUISITION PLAN", "1 CUT COSTS", "2 SQUEEZE PROFITS"`.
- The offer email (41): `an open laptop showing an email titled "Acquisition offer"`.
- The logo: describe the company's real logo, or upload it and add it to `image_urls`.

Check each one; redo any with a wrong digit. A wrong number on the contract is the first thing a viewer
freezes on.

## Clips (seedance-2.5)

```json
{"model": "seedance-2.5",
 "input": {"prompt": "The speaker is BUYER, a man in his sixties with a smooth, confident, low voice. One speaker only. <look line> Consistent with the first frame. He slides the pen an inch forward and says: \"Thirty-eight million dollars. Ready to sign?\" Slow push-in. Quiet room tone. No music. Keep faces and clothes exactly as in the first frame. No text, no subtitles.",
           "image_url": "<first frame url>", "duration": 5, "resolution": "720p", "aspect_ratio": "9:16", "audio": true}}
```

- Open with who speaks and what the voice is like, in the same words in every clip that character
  speaks in. That is what keeps seven voices apart across 19 lines.
- The line in double quotes. Numbers as words ("thirty-eight million"), names spelled as they sound.
- One action over time ("smug, eyes closed; then his eyes snap open and he shouts").
- Name the camera: slow push-in for almost everything, static for the two-shot, a fast run toward
  camera for shots 29 and 41.
- Name the sound and say "No music": the track comes from Suno.
- Always end with "No text, no subtitles". Captions come from the edit.
- A reaction clip (a2, c1, h5) has no line: say "He does not speak" and set `"audio": false` in the
  edit if its sound adds nothing.
- Two beats from one clip: d3 is `"Wait. I can make money from this." Then he breaks into a proud
  smile.` at 6 s. g4 is `everyone leaps up cheering; then they settle back to work.` at 5 s.
- Inserts (d4, d5, d6, h6, j4) are 4 s of one small action, hands only. Cut two or three from each.
- The time-lapse (f3): "people and cardboard boxes rush in and out in fast motion, motion blur, the
  room filling up; the camera does not move".
- `image_url` (an exact first frame) cannot be combined with `image_urls` in one request.

## plan.json

```json
{"project": "viral-reel",
 "jobs": [
   {"name": "a1", "out": "clips/a1.mp4", "request": {"model": "seedance-2.5", "input": {"...": "..."}}},
   {"name": "music", "out": "audio/music.mp3", "request": {"model": "suno-v6", "input": {"prompt": "...", "style": "...", "instrumental": true}}}
 ]}
```

Run it in three plans and look at the results between them: sheets, then stills and first frames, then
clips. A wrong sheet makes 35 wrong clips.

## Music (suno-v6)

The original's bed is fast (172 beats a minute, felt at 86), in A minor, and builds in four steps. The
style is the user's to pick; this is a safe default:

```json
{"model": "suno-v6",
 "input": {"prompt": "Instrumental. Starts sparse and tense with a ticking pulse, builds through driving drums and strings, opens into a big triumphant finish in the last ten seconds.",
           "style": "cinematic hip hop, orchestral, 86 bpm half-time, A minor, uplifting", "instrumental": true}}
```

In the edit: `"start"` on the rewind, `"volume": 0.16` under the dialogue, `"swell"` to 0.6 at the first
real shot.

## What goes wrong before the clip

- An invented adult comes out as a child on the sheet unless you say "adult, 27, grown-up proportions,
  adult height". Add "no labels": the sheet model likes to print the character's name in a corner.
- A screen described as "glowing orange" comes out as a flat slab of whatever colour it likes (yellow),
  fills a third of the frame, and the captions land on it. Do not point an open laptop at the camera in
  a moving shot. Have the character carry it closed or with the lid to camera, and show what is on the
  screen in a still right after, where the text can be exact.
- A logo on a screen or a wall: upload the real file and pass it in `image_urls` with "exactly as in
  the reference image". Described from memory it comes out close but wrong.
- "Sceptical" on a face lit from below reads as menace. Light reaction shots from the front.

## When a clip comes back wrong

- Face drifted: regenerate the first frame closer and add "keep the face exactly as in the first frame".
- The wrong person talks: one speaker per clip, the listener's back to camera or out of frame.
- The line is garbled: shorter, simpler words, numbers as words.
- Text appeared: "No text, no subtitles, no captions" at the end.
- The hero's shirt changed: name the outfit in every prompt, not only on the sheet.
- `content_policy` (free): reword. No studio names, no real person without their own photos.
