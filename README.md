# 26 November 2026 — World News in One Image (v4)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/yiw8551/news-image-20261126-v4/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/yiw8551/news-image-20261126-v4/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Entry for the make.fun bounty **news-image-20261126**: sum up 26 November
2026's world news in a single 1024×1024 image.

## The page

- **40 stories across 10 regions** — North America, South America, Europe,
  Middle East, Africa, East Asia, Southeast Asia, South Asia, Oceania, Global.
- **Lead story:** the US proposes new tariffs on 14 economies (15%–35%).
- **At a glance:** 31 dead in the Cairo tanker fire; Ebola passes 12,021
  cases in DR Congo; Kospi plunges 6.2%; FCC clears SpaceX's 1M-satellite
  plan; 900,000+ homes lose power in the Thanksgiving nor'easter.
- **One compact motif:** a schematic world-map strip along the bottom edge
  with numbered dots for the 10 regions — no labels panel, no timeline, so
  the grid stays readable.
- Every story was verified against reputable reporting of 26 Nov 2026
  (BBC, Reuters, AP roundups and wire coverage).

## How it works

`main.py` is standard-library-only Python. Its only job is to copy the
pre-rendered `entry.png` to the output path (`argv[1]`,
`MAKEFUN_OUTPUT_DIR`, or `./output`), always as `entry.png`.

`render.py` (also stdlib-only) draws the page with a built-in 5×7 bitmap
font and a hand-written PNG encoder, and produces `entry.png`.

## Files

- `main.py` — entry runner (stdlib only)
- `render.py` — page renderer (stdlib only)
- `entry.png` — the pre-rendered 1024×1024 image
- `LICENSE` — MIT
