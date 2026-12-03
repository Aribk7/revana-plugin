# Origin Story: the Revana viral reel skill

A Claude skill that remakes one specific reel with your story: the 64-second animated founder short that
opens on "$38 million. Ready to sign?", rewinds to childhood, and ends on real footage (3.7M views).
The original was taken apart shot by shot with rea-video; the skill holds its 55 shots, their lengths,
the caption style and the sound as a template, and Claude fills it with your story, generates the shots
on Revana (Seedance 2.5, Nano Banana Pro, Suno) and cuts the video.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-viral-reel.zip: unzip it into ~/.claude/skills/ so
> the folder is ~/.claude/skills/revana-viral-reel, check ffmpeg and Pillow are installed (install
> them if not), then run `python3 ~/.claude/skills/revana-viral-reel/scripts/revana.py check`.

Or by hand: `unzip revana-viral-reel.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste
the key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make my founder story as an animated reel". It asks for the story (the offer you turned
down, where it started, the better deal), photos of you and five short real clips for the ending. It
shows you the script and the price and spends only after you say yes. About $14 for a 480p draft, about
$41 for the full version at 720p.

## What is inside

- `SKILL.md`: the steps
- `references/blueprint.md`: all 55 shots, slot by slot
- `references/breakdown.md`: what was measured on the original, and how to do the same to another reel
- `references/prompts.md`: prompts for characters, stills, clips and music
- `assets/edit.template.json`: the original's timing as an edit to fill in
- `scripts/revana.py` (generate), `scripts/trims.py` (where the line is in each clip),
  `scripts/assemble.py` (cut: rewind, whip, captions, sound), `scripts/check.py` (compare a plan or a
  finished file with the original's numbers, and check it will play smoothly)
