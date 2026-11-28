# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/135479sun-glitch/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/135479sun-glitch/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A one-image summary of Friday 27 November 2026's world news, built
for the make.fun `news-image-20261127` competition ("Sum up 27
November's world news in one image").

The concept is "FRIDAY, HOUR BY HOUR": the day as a newsroom's
day-log, organised by UTC time blocks (OVERNIGHT 00–06, MORNING
06–12, AFTERNOON 12–18, EVENING 18–24), every illustrated story
stamped with its UTC time or time block, and a 6-marker exact-time UTC
timeline under the numbers band. Fresh concept for this edition — 26
Nov was postcards, 25 Nov a ledger broadsheet, 24 Nov a wire feed, 23
Nov map-first. The density components are all present: masthead spec
strip, region chips, numbers band, 13 illustrated stories, exact-time
UTC timeline, locator map with 13 numbered pins, compact register
grouped by region, red-bordered DATE CHECK, full source footer.

## Run it

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`);
nothing is written beside the script. Requires Pillow and the DejaVu
fonts present on the system. No network access is used.

## The 40-story spec

- **40 stories**, all from the verified deduped pool in
  `../pool.md` (64 stories; no story from outside the pool).
- **9 regions**: Europe 8, Middle East 6, North America 6, East &
  SE Asia 7, South Asia 2, Africa 4, Latin America 3, Oceania 2,
  Global 2. Tally computed story-by-story from the data in
  `news.json`; it sums to 40.
- **13 illustrated stories** (3 large leads + 10 small cards), each
  with a bright PIL vector scene on a light background, an OFFICIAL /
  REPORTED / CLAIM tag, a UTC time stamp or time block, and 2 sources
  (single-source exclusives name their one source). A card without a
  picture does not count as featured.
- **Featured six** (10 genuinely independent ranking passes, see
  `../tally.md`): EU summit no-deal (10/10); Beijing stabilisation
  pledge, CSI Semiconductor +17.6% (9/10); US Black Friday rally
  (7/10); Mackenzie convicted, 123 deaths (6/10); Tehran vows to
  break the blockade (6/10); NZ hung parliament (4/10, tie-break).
- **UTC timeline**: exactly 6 markers, all exact HH:MM, zero "~",
  spanning the day (04:25–19:45).
- **Numbers band**: exactly 6 hard figures, each tied to a story.
- **DATE CHECK**: red-bordered, 11px, 3 lines; names 9 excluded
  stories with their true dates plus a "Not yet" line.
- **Labels**: only OFFICIAL / REPORTED / CLAIM, with a legend. Every
  claim is attributed inside the text ("IRGC claims…", "Houthi:
  cinema strike kills 11", "Bloomberg stresses NO evidence…").

## Files

- `main.py` — renders the page. Python 3.13, PIL only. Deterministic:
  fixed geometry, fixed fonts, no clock, no randomness, no network.
  Run twice and the output is byte-identical (verified: sha256
  `f64addad8cfc9c75868bb5d6d1d2d7f0ba9c331324a54522ffbb55716b983378`).
  DejaVu fonts only, every font load falls back to
  `ImageFont.load_default()`; output goes only to
  `$MAKEFUN_OUTPUT_DIR`.
- `entry.png` — the 1024×1024 render (221,579 bytes).
- `news.json` — the 40 stories as structured data (headline, summary,
  sources, tag, region, lat/lon, time).
- `verification.md` — date audit, region tally, coordinate
  verification, timeline times, numbers-band figures, DATE CHECK text,
  date flags.
- `LICENSE` — MIT (pre-existing, untouched).

## Date flags honoured

Pacific Archer's disabling was 26 Nov; the 27 Nov event is CENTCOM's
announcement — register only, flagged, and the DATE CHECK names the
26 Nov disabling. The Steelers and USWNT games were played Friday US
time and ended after 00:00 UTC Saturday — register only, flagged.
Pongkor's flood was 23 Nov; the 27 Nov hook is the completed
identification of the 13 recovered miners. Tokyo CPI is excluded
entirely: released 23:30 UTC 26 Nov, so it is a 26 Nov event by the
UTC-day rule.

---

<sub>Entered on [make.fun](https://make.fun/?ref=j1mbjvhv&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
