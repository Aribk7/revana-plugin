# The studio look, the hosts, and every prompt

These are the prompts from the example run (a 16 s ad for a yuzu soda called KIKO, 4 clips), with the parts you
change in <angle brackets>. They worked on the first try at 480p; keep their order and their wording.

## The look line

Frames (every frame starts with it):

    Real podcast studio, photorealistic, shot on a cinema camera, warm practical lamps, acoustic foam
    panels, soft key light, shallow depth of field, natural skin texture.

Clips (every clip starts with it):

    Photorealistic podcast studio, cinema camera, shallow depth of field, warm practical lamps, muted grade,
    natural skin texture.

## The hosts (word for word, every prompt)

    <Dev>, a <32>-year-old man with <a short beard>, <navy hoodie> and over-ear headphones
    <Maya>, a <29>-year-old woman with <curly shoulder-length hair>, <gold hoops> and a <cream sweater>,
    wearing over-ear headphones

Make them look different at a glance (hair, the colour of the top). Voices, word for word in every clip:

    The speaker is <Dev>, <a relaxed baritone male voice, quick and funny, American accent>.
    The speaker is <Maya>, <a bright, teasing female voice, American accent>.

## The product (every frame)

    The can is exactly the <KIKO can> in the reference picture: <pastel yellow, green leaf, the word KIKO in
    bold black letters>.

## First frames (one per host)

    <frame look> Medium close-up of <host A>, talking into a black studio microphone on a boom arm,
    <mid-laugh>, holding the <product>. <product line> Vertical 9:16, face in the upper-middle of the frame,
    the <can> visible at chest height. No other text.

    <frame look> Medium close-up of <host B>, leaning into a black studio microphone on a boom arm,
    <raising an eyebrow>, a <product> on the desk in front of her. <product line> Vertical 9:16, face in the
    upper-middle of the frame. No other text.

## Clips

    <clip look> Consistent with the first frame. <Host> leans into the microphone and says, <half laughing>:
    "<line>" The speaker is <Host>, <voice>. One speaker only, clear lip sync. Static camera<, slight
    handheld drift>. Sound: close-mic podcast voice, quiet room. No music. No on-screen text, no subtitles,
    no logos except the <can>'s own label.

The product shot (line 3) adds: "<Host> holds the <can> up toward the camera, label facing it" and
"Slow push in toward the <can>". The convert (line 4) adds the product being used on mic ("opens it with a
pop, takes a sip, pauses").

## What to watch for

- The other host's voice sometimes leaks into a clip: "One speaker only" and one host per frame keep it out.
- A line over about 12 words gets rushed or cut at 5 s. Split it, or cut it shorter.
- A label turned away from camera melts. Say "label facing the camera" in the frame and the clip.
