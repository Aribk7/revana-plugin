# Crunch: the Revana ASMR product ad skill

A Claude skill that makes a 9-15 second vertical ASMR ad: macro close-ups of your product being opened,
poured, crunched or unwrapped, with the close-mic sound made in the clip. No words, no music, a brand line at
the end. Claude draws two macro frames with your exact label (Nano Banana 2), generates the clips on Revana
(Seedance 2.5 with sound) and cuts the ad.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-asmr-ad.zip: unzip it into ~/.claude/skills/ so the folder
> is ~/.claude/skills/revana-asmr-ad, check ffmpeg and Pillow are installed (install them if not), then run
> `python3 ~/.claude/skills/revana-asmr-ad/scripts/revana.py check`.

Or by hand: `unzip revana-asmr-ad.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make an ASMR ad for my product". It asks for the product photo and how it is opened and used,
picks two sounds, shows you the frames and the price, and spends only after you say yes. About $1.16 for a
480p draft, about $2.56 at 720p.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the macro look, sounds by product and every prompt
- `assets/plan.template.json`, `assets/edit.template.json`: the Revana jobs and the cut, to fill in
- `assets/example-plan.json`, `assets/example-edit.json`: the exact frames, clips and cut of the example
- `scripts/revana.py`: quotes, runs and downloads the jobs (safe to re-run, never bills twice)
- `scripts/trims.py`, `scripts/assemble.py`, `scripts/check.py`: find the sounds, cut the ad, check it
