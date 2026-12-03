# The six formats, the type rules, and every prompt

The example: six 4:5 ads for a yuzu soda called KIKO. Parts you change are in <angle brackets>.

## Type rules (every job)

- Every word on the picture is in "double quotes" in the prompt. Words not in quotes do not get set.
- Headline: 9 words at most. One idea. Big. The offer or the number first.
- End every prompt with: `Clean bold sans-serif type, spelled exactly as written, high contrast, nothing
  else written. No watermark.`
- The product line, in every prompt: `The <can> is exactly the <KIKO can> in the reference picture: <pastel
  yellow, a green leaf, the word KIKO in bold black letters>.`
- 4:5 at 1K for the feed. 9:16 only for stories.

## The six

| Format | What it is | Prompt shape |
|---|---|---|
| `offer` | The offer is the headline (highest hit rate on Meta) | product large, centre; top: "<offer>"; small: "<deadline>" |
| `review` | One real review, stars, a first name | white card over a soft product photo; "<review>", "<name>" |
| `listicle` | 3-5 numbered reasons | product right, list left: "<title>", "1. ...", "2. ..." |
| `versus` | Product vs a generic alternative | split: left grey "<Regular X>" with crosses, right bright with ticks |
| `benefits` | Arrows to what it does | product floating, 3-4 arrows with "<benefit>" labels, a title |
| `problem` | The pain in their words, the product as the answer | a sticky note "<pain question>", the product beside it |

## The example's offer prompt

    Square-on static ad, 4:5. The KIKO can large in the center on a sunny pastel yellow background with a
    few yuzu slices and ice. <product line> At the top in huge black letters: "Buy 2 packs, get 1 free".
    Small below it: "This week only". <type line>

The other five are in `assets/example-plan.json`.

## What to watch for

- Misspelled words: spell a hard word out ("the word KIKO, spelled K-I-K-O") and re-run only that one.
- A melted label: put the product larger and closer to the camera.
- Numbers on the versus and listicle cards must be the user's true numbers.
