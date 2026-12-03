# Offer Board: the Revana static ads skill

A Claude skill that makes six static ads for one product in one batch: an offer-first banner, a real review
card, a listicle, an us-vs-them comparison, benefit callouts and a problem/solution sticky note. The real
label is copied from your photo and the headlines are set exactly (Nano Banana Pro on Revana). 4:5 for the
feed, about $0.24 for all six.

## Install (Claude Code)

Paste this into Claude Code:

> Install the Claude skill in ~/Downloads/revana-offer-board.zip: unzip it into ~/.claude/skills/ so the
> folder is ~/.claude/skills/revana-offer-board, check Pillow is installed (install it if not), then run
> `python3 ~/.claude/skills/revana-offer-board/scripts/revana.py check`.

Or by hand: `unzip revana-offer-board.zip -d ~/.claude/skills/`

## Your Revana key

Go to https://revana.si, sign in, open Dashboard -> API keys -> Create key, and add credit. Then paste the
key to Claude when it asks, or:

    mkdir -p ~/.config/revana && echo YOUR_KEY > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key

## Use it

Ask Claude: "make me static ads for my product". It asks for the photo, the offer, a few facts and one real
review, shows you the six headlines and the price, and spends only after you say yes.

## What is inside

- `SKILL.md`: the steps
- `references/look.md`: the six formats, the type rules and every prompt
- `assets/plan.template.json`, `assets/example-plan.json`: the six jobs, to fill in, and the example's
- `scripts/revana.py`: quotes, runs and downloads the jobs (safe to re-run, never bills twice)
- `scripts/check.py`: checks the plan before spending and the pictures after (and makes a contact sheet)
