# Studio 3D: the Revana 3D animated ad skill

A Claude skill that makes a 15-20 second vertical 3D animated ad for your product, in the look of a
big-studio animated feature: one lovable original character with a small bad moment, your product as the
turn, a world that bursts into colour, the lines spoken in the clips and your real label in the hero shot.
Claude writes the story, designs the character, draws the first frames with your product in them, animates
them on Revana (Seedance 2.5 with sound, Nano Banana) and cuts the ad with subtitles.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-3d-ad.zip: unzip it into ~/.claude/skills/ so the folder
> is ~/.claude/skills/revana-3d-ad, check ffmpeg and Pillow are installed (install them if not), then run
> `python3 ~/.claude/skills/revana-3d-ad/scripts/revana.py check`.

Or by hand: `unzip revana-3d-ad.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make a 3D animated ad for my product". It asks for the product photo and
the feeling you want, pitches a story, shows you the script, the frames and the price, and spends only after
you say yes. About $1.80 for a 480p draft of a 15 s ad, about $3.90 at 720p.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the look and every prompt (character, product, first frames, clips)
- `assets/plan.template.json`, `assets/edit.template.json`: the Revana jobs and the cut, to fill in
- `assets/example-plan-clips.json`, `assets/example-edit.json`: the exact clips and cut of the example ad
- `scripts/revana.py`: quotes, runs and downloads the jobs (safe to re-run, never bills twice)
- `scripts/trims.py`, `scripts/assemble.py`, `scripts/check.py`: find the lines, cut the ad, check it
