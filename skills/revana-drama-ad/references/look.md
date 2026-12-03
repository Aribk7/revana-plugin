# The house look, and every prompt

All calls go to `https://api.revana.si/v1/generations` through `scripts/revana.py`. API reference:
https://revana.si/llms.txt. Live models, options and prices: `GET https://api.revana.si/v1/models`.

## The look (the quality bar)

Cinematic narrative realism, not a phone look and not a commercial:

- **Image:** photoreal, like a premium streaming drama shot on a cinema camera with fast primes (50-85mm,
  T1.5-T2). Very shallow depth of field: sharp eyes, backgrounds melting into large soft round bokeh.
- **Light:** motivated, soft, low contrast. Warm tungsten practicals (pendants, shop windows, string
  lights, candles) against cool overcast daylight. Soft window key on faces, a warm rim behind. Rain on
  glass, falling snow or steam are signature textures.
- **Grade:** muted, slightly desaturated. Warm skin, teal-grey exteriors, lifted rich blacks, no HDR punch.
- **People:** specific, lived-in faces with real texture (pores, fine lines, freckles). Understated
  performances. Eyelines to the other person just off-lens; only a line said to the viewer looks in.
- **Camera:** locked off or a very slow push or drift. One tracking shot per ad at most. No handheld shake,
  no snap zooms. Hard cuts.

## The house-look line (opens every clip prompt)

> Premium streaming drama, shot on a cinema camera with a fast prime lens, very shallow depth of field,
> warm tungsten practicals against cool daylight, muted naturalistic grade, real skin texture,
> understated performances, locked-off or a very slow push.

Then the place's light, in the same words every time that place comes back:

> Snowy city street at dusk, warm shop windows and string lights, soft falling snow.

And it closes with:

> No music. No on-screen text, no subtitles, no logos except the product's own label.

## Character turnaround (nano-banana-pro, 1:1, 2K)

```json
{"model": "nano-banana-pro",
 "input": {"prompt": "A photoreal cinematic talent reference sheet for a premium dramatized ad: one real, relatable person, lived-in and unretouched, on a seamless neutral grey background, as a square turnaround of four views with thin clean dividers: full body from the back and full body from the front, standing neutrally, on the left; a front head-and-shoulders close-up at the upper right; an exact 90-degree side profile at the lower right. MINA: a 27-year-old woman, slim, light olive skin with visible pores and a few freckles, long straight black hair with a centre part, clear rimless glasses, cream boucle coat over a white knit, pearl stud earrings. The same person, face, skin, hair, outfit and accessories in every view; true-to-life anatomy and hands. Lighting: a soft large key like window light, gentle fill, a faint rim. Avoid: CGI, 3D render, cartoon, plastic or waxy skin, beauty filter, glamour, any celebrity's or real person's likeness, extra fingers, a second person, background scenery, props, text, logos.",
           "aspect_ratio": "1:1", "resolution": "2K"}}
```

Name the age (18 or over), build, skin tone and texture, face, hair and the exact wardrobe with its
colours. Make the people easy to tell apart at a glance (hair, coat colour, silhouette). A before and
after is two sheets: make the after first, then the before with the after in `image_urls` and "the SAME
person as the reference, but ..." and push the before hard, so the difference reads on a phone.

If the product is worn (glasses, a bag, a watch), put the uploaded product photo in `image_urls` and say
"wearing the product from the reference photo, exactly as it is".

## Place hero plate (nano-banana-pro, 16:9, 2K)

```json
{"model": "nano-banana-pro",
 "input": {"prompt": "A photoreal cinematic environment still from a premium streaming drama: the hero view of a real, specific, lived-in place, from eye level at a side angle on a 28mm lens with no distortion. A narrow city street at dusk after fresh snow: a stone bridge railing on the left, bare trees wrapped in warm string lights, a row of small shops with warm lit windows on the right, a snow-covered pavement with footprints and a clear path down the middle where two people would stand. Warm tungsten practicals against cool blue-grey dusk, soft falling snow, a muted slightly desaturated grade, lifted rich blacks, soft round bokeh in the distant lights. Empty: no people. Avoid: CGI, 3D render, archviz, showroom staging, flat light, HDR, crushed blacks, phone-camera or fisheye look, people, text, logos, readable signs.",
           "aspect_ratio": "16:9", "resolution": "2K"}}
```

## Product reference (nano-banana-pro, 1:1, 2K)

```json
{"model": "nano-banana-pro",
 "input": {"prompt": "A product reference: this exact product from the reference photos, whole, in a three-quarter view, true to life in material, colour, proportions and scale, the label and logo exactly as in the photos, letter for letter, nothing cropped or hidden, no people, on seamless light-to-mid neutral grey in soft even product-studio light with a subtle edge light and a faint contact shadow. No invented text, no extra logos.",
           "image_urls": ["<uploaded product photo 1>", "<uploaded product photo 2>"], "aspect_ratio": "1:1", "resolution": "2K"}}
```

Check the label at full size. A wrong letter on the payoff shot is what people screenshot.

## First frame (nano-banana-pro, 9:16, 2K)

```json
{"model": "nano-banana-pro",
 "input": {"prompt": "Premium streaming drama frame, vertical 9:16, cinema camera, 85mm, very shallow depth of field. CLOSE-UP of MINA (the woman from the first reference sheet, same face, hair, glasses and cream coat), snow on her hair and lenses, mouth open in disbelief, looking just off-lens to the right. Background: the snowy street from the place reference, melted into warm bokeh. Warm practicals behind, cool soft daylight on her face, muted grade. Her face in the middle third; nothing important in the top 15% or the bottom 20%. No text anywhere.",
           "image_urls": ["<mina sheet>", "<street plate>", "<product reference>"], "aspect_ratio": "9:16", "resolution": "2K"}}
```

Shot words that work: "wide establishing through the shop window", "medium two-shot", "dirty
over-the-shoulder, his soft shoulder in the left foreground", "close-up", "insert, hands only", "product
close-up, the label crisp, shallow focus", "low angle from the pavement".

## Clip (seedance-2.5, 9:16, from the first frame, sound on)

```json
{"model": "seedance-2.5",
 "input": {"prompt": "Premium streaming drama, shot on a cinema camera with a fast prime lens, very shallow depth of field, warm tungsten practicals against cool daylight, muted naturalistic grade, real skin texture, understated performances, locked-off or a very slow push. Snowy city street at dusk, warm shop windows and string lights, soft falling snow. Consistent with the first frame. Mina wipes snow off her glasses, looks up at him and says, flat and unimpressed: \"Seriously?\" The speaker is Mina, a woman in her late twenties with a low, dry, slightly husky voice and a neutral American accent. One speaker only, clear lip sync. Locked-off close-up, a very slow push. Sound: snow crunching, distant street murmur. No music. No on-screen text, no subtitles, no logos except the product's own label.",
           "image_url": "<uploaded first frame>",
           "duration": 5, "resolution": "720p", "aspect_ratio": "9:16", "audio": true}}
```

- **One speaker per clip.** A second voice in the same clip comes out in the wrong mouth.
- The voice description is written once per character in `script.md` and pasted word for word.
- A silent clip (a reaction, an insert, the throw) still has `audio: true` for the room tone and effects,
  and says "No dialogue." instead of a line.
- A clip with no first frame (`image_urls` with the sheets, the plate and the product) can hold a short
  timed shot list: `[0:00-0:02.5] WIDE: ... / cut / [0:02.5-0:05] CLOSE-UP: ...`. Never put `image_url`
  in the same request.
- 4-6 s is enough for one line and the beat after it. Longer clips cost more and drift.

## Music (only if asked)

```json
{"model": "suno-v6",
 "input": {"prompt": "Sparse, tender piano and soft strings, a slow pulse, wintry and a little playful, no drums, no vocals.",
           "instrumental": true}}
```

Two tracks come back ($0.08). Sit it at 0.10-0.15 under the lines; it should be felt, not heard.
