# Revana plugin for Claude Code

Every free skill from [revana.si/skills](https://revana.si/skills) plus the Revana MCP server, in one install.
Revana runs 140+ video, image, music and voice models on one account: every job starts on the cheapest provider
and falls back automatically, and failed generations are free.

## Install

In a terminal:

```bash
claude plugin marketplace add Aribk7/revana-plugin && claude plugin install revana@revana
```

Or inside Claude Code:

```
/plugin marketplace add Aribk7/revana-plugin
/plugin install revana@revana
```

Then start a new Claude Code session. Get new skills later with `/plugin marketplace update revana` then
`/plugin update revana@revana`.

## What it adds

- **Crunch** (`revana-asmr-ad`): Close-up sounds of your product. No words. https://revana.si/skills/asmr-ad
- **Hero Shot** (`revana-product-hero`): Macro light and slow reveals, like a launch film. https://revana.si/skills/product-hero
- **Offer Board** (`revana-offer-board`): Six static ads from one photo: offer, review, listicle, versus. https://revana.si/skills/offer-board
- **Selfie Cam** (`revana-ugc-ad`): A real-looking customer reviews it on their phone. https://revana.si/skills/ugc-ad
- **Hot Mic** (`revana-podcast-ad`): Two podcast hosts talk up your product, mid-show. https://revana.si/skills/podcast-ad
- **Studio 3D** (`revana-3d-ad`): Your product as the hero of a 3D animated short. https://revana.si/skills/3d-ad
- **Cliffhanger** (`revana-drama-ad`): Streaming-drama ads people watch to the end. https://revana.si/skills/drama-ad
- **Origin Story** (`revana-viral-reel`): Your founder story, told like the 3.7M-view reel. https://revana.si/skills/viral-reel
- **revana**: Claude prices a video with a free quote, asks before spending, makes it with Seedance 2.5 and
  returns the download link. For the other 200+ models over REST, see https://revana.si/docs.
- **MCP server** `https://revana.si/api/mcp`: list models and prices, free quotes, Seedance 2.5 video and
  Nemesis clip restaging, download links. It signs in to your Revana account with OAuth the first time you use
  it (`/mcp`, choose revana). Works in Claude, ChatGPT, Cursor and Codex too: https://revana.si/mcp

The video skills call the Revana API with your key (revana.si -> Dashboard -> API keys); each one asks for it the
first time, saves it to `~/.config/revana/api_key`, quotes the price and asks before spending.

Prices: https://revana.si/pricing. API reference: https://revana.si/docs. Generated from skills/ in the Revana
repo by scripts/build-revana-skills.mjs; do not edit the skill folders here by hand.
