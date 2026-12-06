# Today's News in One Image: Monday 7 December 2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/khaliefk/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/khaliefk/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A program that writes one newspaper-style front page (1024x1024 PNG) summing
up the world news of Monday 7 December 2026.

## Run

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` when set, otherwise to
`/output/entry.png`, plus a best-effort copy next to the script.

## How it works

Pure Python standard library, no third-party packages:

- a hand-built 5x7 bitmap font (regular and bold weights) so every headline,
  caption, and source line stays legible at full size;
- primitive drawing (rectangles, lines, circles, triangles) on a bytearray
  canvas for the front page and its small story scenes: a cracked padlock for
  the lead story, a Gaza skyline, a Balochistan mine, an IMF coin and
  document, a parliament dome, and French and Italian flags;
- a zlib/struct PNG encoder, deterministic across runs.

## The page

- Lead story: "AI cracks the math that locks the internet" (Anthropic and
  OpenAI joint statement; FBI alert I-120526-PSA; market reports, 7 Dec 2026),
  with the 5 December statement labelled as background.
- Markets panel: S&P 500, Nasdaq, Bitcoin, and the Federal Reserve decision
  date (OneTrader, 7 Dec 2026; Friday closes labelled background).
- Stories: Hamas chief killed in Gaza (BBC News, Reuters); mine attack in
  Balochistan (DW, Reuters); IMF deal for Ukraine (Reuters); EU carbon
  market vote (EU Observer); Le Pen meets Meloni in Rome (AFP).
- Briefs: Bank of Japan rate plan, El Nino outlook, Australia teen social
  media ban.

Every story names its source and is dated Monday 7 December 2026; older
material is labelled BACKGROUND on the page.

## License

MIT. See [LICENSE](LICENSE).
