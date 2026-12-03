# Selfie Cam: the Revana UGC phone review ad skill

A Claude skill that makes a 12-20 second vertical phone-review ad: a creator-style person films themselves
on their front camera, holds your product up and says three lines (the hook, the one thing it does, a
verdict), jump-cut like a real TikTok review, with subtitles. Claude writes the lines from your real review
or claim, casts the creator, draws one selfie frame with your product, generates the talking clips on Revana
(Seedance 2.5 with sound, Nano Banana 2) and cuts the ad.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-ugc-ad.zip: unzip it into ~/.claude/skills/ so the folder
> is ~/.claude/skills/revana-ugc-ad, check ffmpeg and Pillow are installed (install them if not), then run
> `python3 ~/.claude/skills/revana-ugc-ad/scripts/revana.py check`.

Or by hand: `unzip revana-ugc-ad.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make a UGC ad for my product". It asks for the product photo and a real review or claim, writes
the three lines, shows you the script, the creator and the price, and spends only after you say yes. About
$1.35 for a 480p draft, about $3.05 at 720p. It is a creator-style ad, not a real customer: post it as an ad.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the phone look, the creator and every prompt
- `assets/plan.template.json`, `assets/edit.template.json`: the Revana jobs and the cut, to fill in
- `assets/example-plan.json`, `assets/example-edit.json`: the exact frame, clips and cut of the example ad
- `scripts/revana.py`: quotes, runs and downloads the jobs (safe to re-run, never bills twice)
- `scripts/trims.py`, `scripts/assemble.py`, `scripts/check.py`: find the lines, cut the ad, check it
