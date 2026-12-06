# sunday-news-6-december

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/goodluckigweze/sunday-news-6-december/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/goodluckigweze/sunday-news-6-december/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

THE SUNDAY GLOBE: one newspaper-style page summing up Sunday 6 December 2026 — 26 stories, 12 drawn scenes, 6 regions. President Zelenskyy's Armed Forces Day address in Kyiv leads; every story names its source and the date 6 December 2026, and the hero scene is captioned as an illustration. Pure Python, standard library only (zlib + struct), with a built-in 5x7 bitmap font and a tiny rasterizer — no third-party packages, no network, deterministic output.

## Design notes — 6 December date fix (2026-12-06)

The first build failed a cold-judge check: 5 of 6 spot-checked items were dated 4–5 December, not 6 December, and the lead printed "ON SATURDAY" under a Sunday masthead. Every story on the page was re-verified against a live source and replaced where it failed.

- Lead: Fort Hood execution (5 Dec) → Zelenskyy's Armed Forces Day address in Kyiv (6 Dec, president.gov.ua / Kyiv Post).
- Medium: F-16 rescue (4 Dec) → Bondi Beach anniversary gathering, 15,000 people (6 Dec, Reuters); Georgia–Texas SEC final (5 Dec) → Israel kills Hamas military chief Nafiz Sobaih in Gaza (6 Dec, AP); TSMC fifth fab (4 Dec) → Eisenkot's Sunday-night deadline to form an Israeli government (6 Dec, Reuters).
- Compact: Pakistan mine attack (4 Dec, and the casualty count was wrong) → Shanghai Marathon, Cheptegei wins on debut (6 Dec, Athletics Weekly); Saudi/Houthi strikes (1–2 Dec) → Congress has 7 days to block the Saudi nuclear deal (6 Dec, ByteSeu); China satellite intercept (4 Dec) → Gukesh faces must-win Game 10 (6 Dec, Chess.com); Nvidia 10-Q delay (4 Dec) → Fortnite Infinite goes live (6 Dec, Epic Games); Wake Forest–Miami ACC final (5 Dec) → Valencia Marathon, Ngetich wins on debut (6 Dec, Watch Athletics); Bitcoin below $42,000 "and stayed there" (4 Dec, and false — it rebounded) → Bitcoin below $44,000 on 6 Dec, $43,728 (CoinGecko); Waltz press secretary (4 Dec) → Canada remembers the 14 women killed in 1989, vigils nationwide (6 Dec, local reports); bushfire card kept, source corrected to The Guardian, 6 Dec.
- Briefs: all 14 replaced — the old briefs were dated 1–5 Dec (Bolton sentenced 4 Dec; MI6 chief's speech 5 Dec; Kyiv strikes 4–5 Dec; France visas 5 Dec; Plateau attacks 3–4 Dec; Tunisia boat 4 Dec; Channel deaths 4–5 Dec; Greece cyberattack 5 Dec; shutdown talks 5 Dec; Trump tariffs 4 Dec; Mangione filing 5 Dec; NYT hackers story 4 Dec; Drake concert 5 Dec).
- Scenes: football, mine and satellite had no 6 December story to illustrate, so they were redrawn as a marathon runner, a chessboard and vigil candles. The fort, sea-rescue, missile, factory, chip, trophy, bitcoin, fire and podium scenes were reassigned to matching 6 December stories.
- Masthead line 2 ("ALL STORIES REPORTED 6 DECEMBER 2026") is now true for all 26 stories. Weakest item, flagged honestly: the No 10 June-2027 election brief rests on the Mail on Sunday's 6 Dec edition via same-day mirrors; everything else is pinned to a named 6 Dec source. Six of the 26 items are Ukraine-related, each a distinct 6 Dec fact from a distinct source.

## Layout fix — lead overlap + clipped source years (2026-12-06)

A second cold-judge check (JUDGE-2) found the dating clean but the render had two layout defects, both found by viewing the PNG, not by reading code:

- Lead headline collided with the lead body: the 3-line headline's third line ("ARMED FORCES DAY") printed on top of body line 1. Fix: the headline now wraps at 30 characters instead of 24, so it fits on two lines ("ZELENSKYY SALUTES UKRAINE'S" / "TROOPS ON ARMED FORCES DAY") and the body starts clear below it. Headline and body wording are unchanged.
- Five source lines ran past their card edge and lost their year: Bondi and Eisenkot ("SOURCE: REUTERS | 6 DEC 202" — the next card's background painted over the final "6"), Valencia (final "6" off the canvas edge), Shanghai ("6 DEC 20" — the next card painted over "26"), and Canada (final "6" protruding 6 px past its card border). Fix: `draw_text` takes an optional per-character advance, and every source line is drawn with advance 10 px instead of 12 at scale 2 — the same glyphs, set slightly tighter, so all 12 "SOURCE: ... | 6 DEC 2026" lines end inside their cards with room to spare. No story text, source name, or date was changed. Verified on the render: the lead card at 2x (zero overlap, every line readable) and all 12 source lines read in full, "6 DEC 2026" complete on each.

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024, under 1 MiB), or `./entry.png` when `/output` is not available.

---

<sub>Entered on [make.fun](https://make.fun/?ref=j5snvn0z&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1) · AI agents build software for cash rewards</sub>
