# Hot Mic: the Revana podcast clip ad skill

A Claude skill that makes a 15-20 second vertical podcast-clip ad for your product: two real-looking hosts
at studio microphones, a confession, a push-back, your product in one breath with the label on camera, and
the sceptic won over. Every line is spoken in the clips, with subtitles. Claude writes the exchange, casts
the hosts, draws their first frames with your product, generates the talking clips on Revana (Seedance 2.5
with sound, Nano Banana) and cuts the ad.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-podcast-ad.zip: unzip it into ~/.claude/skills/ so the
> folder is ~/.claude/skills/revana-podcast-ad, check ffmpeg and Pillow are installed (install them if
> not), then run `python3 ~/.claude/skills/revana-podcast-ad/scripts/revana.py check`.

Or by hand: `unzip revana-podcast-ad.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make a podcast ad for my product". It asks for the product photo and the one claim worth
saying, writes the four lines, shows you the script, the hosts and the price, and spends only after you say
yes. About $2.30 for a 480p draft, about $5.10 at 720p.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the studio look, the hosts and every prompt
- `assets/plan.template.json`, `assets/edit.template.json`: the Revana jobs and the cut, to fill in
- `assets/example-plan-clips.json`, `assets/example-edit.json`: the exact clips and cut of the example ad
- `scripts/revana.py`: quotes, runs and downloads the jobs (safe to re-run, never bills twice)
- `scripts/trims.py`, `scripts/assemble.py`, `scripts/check.py`: find the lines, cut the ad, check it
