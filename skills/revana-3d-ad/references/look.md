# The 3D look, and every prompt

These are the prompts from the example run (a 12.5 s ad for a yuzu soda called KIKO, 3 clips, 5 cuts), with the parts you change
in <angle brackets>. They worked on the first try at 480p; keep their order and their wording.

## The look line (every frame and clip starts with it)

Frames:

    Stylized 3D animated feature-film look: soft rounded shapes, big expressive eyes, subsurface skin, warm
    bounce light, rich saturated colour, shallow depth of field.

Clips:

    Stylized 3D animated feature-film look, soft rounded shapes, expressive faces, warm bounce light, rich
    colour, smooth character animation.

Never a studio's, film's or character's name. The words above get the look without one.

## The character (word for word, every prompt)

    <Name>, a <30>-year-old <woman> cartoon character with <a messy dark bun>, <round glasses>, <freckles>
    and <an oversized mustard cardigan>

Three or four visual hooks, one of them a colour. Keep the character an adult. The colour of their clothes
should not be the product's colour: the product must stand out against them.

## The product (every frame)

    The can is exactly the <KIKO can> in the reference picture: <pastel yellow, green leaf, the word KIKO in
    bold black letters>.

Pass the product photo in `image_urls`. Name the words on the label. In the hero frame, say where the label
faces ("label to camera").

## First frames

Shot 1, the slump:

    <look> <character>, slumped over <a cluttered desk in a grey rainy office at 3pm>, <cheek squashed on her
    hand, eyes half closed>. The <product> stands <on the desk near her hand>. <product line> Vertical 9:16,
    medium shot, her face in the middle of the frame. No text other than the <can>'s label.

Shot 2, the turn:

    <look> Close-up: <character> <cracks open the can with both hands>, <a burst of fizz and tiny golden
    sparkles rising from it>, her eyes wide with surprise, <the grey office behind her starting to glow warm
    yellow>. <product line> Vertical 9:16, the <can> large and centred in the lower half. No other text.

Shot 3, the payoff:

    <look> The same <office> transformed: <sunlight, potted plants blooming, yellow paper birds in the air>.
    <character> <leans back in her chair, smiling, holding the can up next to her face, label to camera>.
    <product line> Vertical 9:16, medium close-up. No other text.

## Clips

    <clip look> Consistent with the first frame. <What happens, with the sound it makes>. <She> says <how>:
    "<line>" The speaker is <Name>, <a warm, slightly husky young woman's voice, playful and dry>. One speaker
    only, clear lip sync. <Slow push in | Camera tilts up with the sparkles | Gentle orbit to the right>.
    Sound: <rain on glass, office hum, a long sigh>. No music. No on-screen text, no subtitles, no logos
    except the <can>'s own label.

## What went wrong before, and the fix

- A label melts when the product moves fast or turns: keep the product still and facing the camera in the
  hero shot; let the character and the world move.
- A character changes between shots when the description changes: copy it, do not paraphrase.
- Lines longer than six words run out of clip and get cut off: keep them short.
