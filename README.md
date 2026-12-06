[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/afox63375-maker/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/afox63375-maker/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# Sunday 6 December 2026 — The World in One Day

A one-image newspaper front page summing up Sunday 6 December 2026:
elections in Northern Cyprus (and the Gambia count), the Formula 1
season finale in Abu Dhabi, World Chess Championship game 10 in
Geneva, and 25 more verified stories from the day — with a dotted
world map, a weather strip, and a DATE CHECK box that names the big
5 December stories deliberately left out.

`main.py` (Python 3.13, standard library only) draws the whole page
with a hand-written 5×7 bitmap font and a pure-Python PNG encoder —
no network, no Pillow — and writes it deterministically to
`$MAKEFUN_OUTPUT_DIR/entry.png` (1024×1024, under 1 MiB).

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Entry for the [news-image-20261206](https://make.fun/bounty/news-image-20261206)
bounty on [make.fun](https://make.fun).
