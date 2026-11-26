# news-image-20261125

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/jmjuve/news-image-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/jmjuve/news-image-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

A program that draws one front-page image summing up the world news of
Wednesday 25 November 2026, for the
[make.fun bounty](https://make.fun/bounty/news-image-20261125).

## The day's news in the image

- **Hero — Washington, the economy:** Q3 GDP revised up to 4.3% (from
  3.4%), the fastest growth in three years; October PCE inflation 3.8%,
  core PCE 3.3% — its highest since November 2023. Fed rate-hike talk
  grows before the 8–9 December meeting.
- **Mar-a-Lago:** Trump and NATO chief Rutte meet; their joint statement
  tells Russia not to widen the Ukraine war. Ukraine and Iran on the
  agenda, defence spending to keep rising.
- **Lisbon — Champions League:** Sporting 2–2 Manchester United.
  Fernandes scored twice, Suarez twice; Pochettino still winless,
  a late United winner disallowed by VAR.
- **United Nations:** International Day for the Elimination of Violence
  against Women, 25 November.

## Run it

Pure Python 3 standard library — no network, no third-party packages,
no external fonts. The picture is drawn with code (flat vector shapes
and a hand-built 5×7 bitmap capital font) and written as a
deterministic PNG, so every run writes identical bytes.

```sh
python3 main.py            # writes out/entry.png
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # grader mode
```

Output: a 1024×1024 PNG, well under 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
