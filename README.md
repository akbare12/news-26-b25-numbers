# news-26-b25-numbers — The World in One Day (26 November 2026)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b25-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b25-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
50 stories across 23 countries and regions, in a single 1024×1024 front page.

## Layout V23 (numbers-only)

- Masthead + a two-line DATE CHECK (events from 25 Nov or earlier are
  named as deliberately excluded, never presented as 26 Nov news).
- Hero 1 as a short full-width banner: the Macy's 100th Thanksgiving
  Parade postponed by the storm — the first weather postponement ever.
- Left column, stacked: Hero 2 (IRGC claims two tankers hit by mines in
  the Strait of Hormuz) over Hero 3 (Trump tariffs: global markets rebound).
- Right column: a 5×2 grid of ten mini-cards (Gaza, Kyiv, Bogor,
  Jerusalem, Pyongyang, Washington, London, Moscow, Bangkok, Cologne)
  over a world map with numbered pins on the true places.
- A three-column ALSO band with 37 more stories, a thin timeline strip,
  and a footer with sources.
- Every hero carries a full-sentence "WHY IT MATTERS:" line with its
  own significance angle, placed above the stat bar with a clear gap.
- Every hero, card and ALSO item carries a literal tag:
  `[C]` confirmed, `[R]` reported, `[CL]` claim.

## How it is built

- `gen.py` (Pillow) renders `entry.png` at build time. Every string is
  measured with PIL font metrics and hard-asserted to fit its real
  column width; there is no silent truncation, and no text sits on top
  of scene art — each scene is drawn on its own layer the size of its
  box and then pasted.
- `main.py` is standard library only (`os`/`shutil`): it copies
  `entry.png` to `os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', 'out'), 'entry.png')`.
  It runs with no network and writes identical bytes on every run.

## Verification

- `python3 gen.py` renders `entry.png` (1024×1024, under 1 MiB) and
  prints its SHA-256. Current render (27 Nov 2026):
  `entry.png` — 208372 bytes, SHA-256
  `bed4cf6153a6dbdba69bc4e079c5aceb05234b345fde207fd63dcb43c20fcc53`.
- Stdlib-venv simulation (a fresh venv without Pillow, different cwd,
  empty output dir, read-only repo copy): `main.py` exits 0 and the
  output SHA-256 matches `entry.png` (`bed4cf61…fcc53`).

## License

MIT — see [LICENSE](LICENSE).
