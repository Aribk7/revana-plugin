---
name: revana-offer-board
description: Offer Board (Revana). Make six scroll-stopping static ads for one product in one go - an offer-first banner, a real review card, a listicle, an us-vs-them comparison, benefit callouts and a problem/solution sticky note - with the real product label and exact headline text (Nano Banana Pro), 4:5 for the feed, about $0.24 for all six. Needs one Revana API key; quotes the price and asks before spending. Use when someone asks for "static ads", "image ads", "ad creatives for Meta", "a few ad variations to test", "a banner with my offer", or "ads I can run today".
---

# Offer Board, six static ads from one product photo

Static images are about three quarters of the ads DTC brands run, and the offer-first banner has the highest
hit rate of any format in Motion's 2026 study of 578,000 Meta creatives. Listicles, us-vs-them and
before/after statics are in the same top ten. This skill makes one of each in a single batch, so the user
has six different angles to test by tonight.

Read `references/look.md` (the six formats, the type rules, every prompt) before you write anything.

## 0. Setup (first run only)

1. `python3 scripts/revana.py check` (paths are relative to this skill's folder). No key: tell the user to
   go to **https://revana.si**, sign in, open **Dashboard -> API keys -> Create key**, add credit, and paste
   the key. Save it to `~/.config/revana/api_key` (chmod 600), or use `REVANA_API_KEY`. Never print it back.
2. `python3 -c "import PIL"` (for the contact sheet). Install it if missing: `pip3 install pillow`.

## 1. The brief (ask, do not invent)

| What | Why |
|---|---|
| The product: name, 1-3 clean photos | The label is copied from the photo |
| The offer (a discount, a bundle, free shipping) | The offer banner. No offer: lead with the price or the main benefit |
| 3-5 true facts (what is in it, what it does, numbers) | The listicle, the callouts, the comparison |
| One real customer review, word for word, with a first name | The review card. **Never write a review** |
| The main competitor's name | Only so the checker keeps it off the pictures |
| Colours or fonts they use | |

## 2. Write the six

Copy `assets/plan.template.json` to `plan.json`. One job per format: `offer`, `review`, `listicle`,
`versus`, `benefits`, `problem`. Every headline goes in "double quotes" in the prompt (the model sets only
quoted words), at most 9 words; the review card carries the review exactly as the user gave it. The
comparison is always against a generic alternative ("regular soda", "a drugstore cleanser"), never a named
brand. Put the review in `"reviews"` and the rival's name in `"competitors"`.

Run `python3 scripts/check.py plan.json`. **Show the user the six headlines and get a yes.**

## 3. Make them

Upload their photo (`python3 scripts/revana.py upload photo.jpg`) and put the url in every job's
`image_urls`. Then `python3 scripts/revana.py batch plan.json .`: it quotes all six (about $0.24 on
`nano-banana-pro` at 1K, 4:5), asks, and runs them together. **Show the user the total and get a yes.**

| | 1K | 2K |
|---|---|---|
| 6 x nano-banana-pro | **about $0.24** | about $0.48 |

## 4. Check and hand off

`python3 scripts/check.py --images out/` checks shape and size and writes `out/sheet.jpg`. Then read every
word on every picture yourself, letter for letter, and compare the label to their photo. A misspelled one:
run only that job again with the word spelled out in the prompt ("spelled K-I-K-O").

Give the user the six files and the sheet, what it cost (the sum of `generation.cost_usd` in the `*.json`
files), and a test plan: all six in one ad set, the same budget, kill the bottom three after 3 days. Offer a
second round on the winning format. Never post anything.

## Rules

- Never spend without the user's yes on a total. Never print or log the API key.
- Never invent a review, a rating, a number of customers or a price. Never name or show a competitor.
- No health or results claims the user did not give with proof. Their own product and logo only.
- A failed generation is free and says why: change the prompt.
