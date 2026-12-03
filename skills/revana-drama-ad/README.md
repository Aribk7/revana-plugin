# Cliffhanger: the Revana drama ad skill

A Claude skill that makes a 20-35 second vertical drama ad for your product: real-looking people in a short
scene, shot and graded like a premium streaming show, a cut every 2-3 seconds, the lines spoken in the clips,
a cold open, a twist and the product as the payoff. The format of the cinematic "AI drama" brand ads that get
2-5M views. Claude writes the scene, draws the cast, the places and the product, generates the shots on
Revana (Seedance 2.5 with sound, Nano Banana Pro) and cuts the ad with subtitles.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-drama-ad.zip: unzip it into ~/.claude/skills/ so the
> folder is ~/.claude/skills/revana-drama-ad, check ffmpeg and Pillow are installed (install them if not),
> then run `python3 ~/.claude/skills/revana-drama-ad/scripts/revana.py check`.

Or by hand: `unzip revana-drama-ad.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

Revana is the cheapest place to run Seedance 2.5. One prepaid balance covers video, images and music.

## Use it

Ask Claude: "make a drama ad for my product". It asks for the product (photos or the product page), who
buys it and the feeling you want, pitches a scene, shows you the script and the price, and spends only
after you say yes. About $5 for a 480p draft of a 28 s ad, about $11 at 720p.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the house look and every prompt (cast sheets, places, product, first frames, clips)
- `references/shots.md`: the 12-shot sequence, shot-reverse-shot, the pace, frame safety
- `references/showcase.md`: the 5.57M-view reference ad, beat by beat
- `assets/edit.template.json`, `assets/plan.template.json`: the cut and the Revana jobs, to fill in
- `scripts/revana.py` (generate: quotes first, never bills twice), `scripts/trims.py` (where the line is in
  each clip), `scripts/assemble.py` (cut: subtitles, carried-over lines, -14 LUFS), `scripts/check.py`
  (the house rules on a plan, a cut or the finished file)
