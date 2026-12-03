# Hero Shot: the Revana product hero spot skill

A Claude skill that makes a 10-12 second vertical product hero spot: macro texture, a light sweep across your
label, a slow-motion splash or burst, the product turning to camera, then your brand line. No people, no
words, sound design made in the clip. Claude draws one hero still with your exact label (Nano Banana Pro),
generates one multi-shot clip on Revana (Seedance 2.5 with sound) and cuts it with an end card.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-product-hero.zip: unzip it into ~/.claude/skills/ so the
> folder is ~/.claude/skills/revana-product-hero, check ffmpeg and Pillow are installed (install them if
> not), then run `python3 ~/.claude/skills/revana-product-hero/scripts/revana.py check`.

Or by hand: `unzip revana-product-hero.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make a hero shot of my product". It asks for the product photo and the brand line, writes the
four beats, shows you the still and the price, and spends only after you say yes. About $1.15 for a 480p
draft, about $2.55 at 720p.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the studio look, beats by product type and every prompt
- `assets/plan.template.json`, `assets/edit.template.json`: the Revana jobs and the cut, to fill in
- `assets/example-plan.json`, `assets/example-edit.json`: the exact still, clip and cut of the example
- `scripts/revana.py`: quotes, runs and downloads the jobs (safe to re-run, never bills twice)
- `scripts/trims.py`, `scripts/assemble.py`, `scripts/check.py`: cut the spot and check it
