# Brainy daily – topics log

| Ep | Date | Topic | File |
|---|---|---|---|
| 001 | 2026-12-01 | One night without sleep | videos/ep001-sleepless-night.mp4 |
| 002 | 2026-12-01 | Caffeine hour by hour | videos/ep002-caffeine.mp4 |
| 003 | 2026-12-01 | Gut = second brain (enteric nervous system, vagus nerve) | videos/ep003-gut-second-brain.mp4 |
| 004 | 2026-12-01 | Daily steps: 7,000 vs 10,000 (Lancet Public Health 2025) | videos/ep004-steps.mp4 |
| 005 | 2026-12-01 | Hangry is real (PLOS One 2022) | videos/ep005-hangry.mp4 |
| 006 | 2026-12-01 | Music chills and dopamine (McGill, Nature Neuroscience 2011) | videos/ep006-music-chills.mp4 |
| 007 | 2026-12-02 | Knuckle cracking does not cause arthritis (Unger 1998; deWeber JABFM 2011; Kawchuk PLOS One 2015) | videos/ep007-knuckle-cracking.mp4 |
| 008 | 2026-12-02 | Sugar rush is a myth (Mantantzis et al., Neurosci Biobehav Rev 2019; Hoover & Milich 1994) | videos/ep008-sugar-rush-myth.mp4 |
| 009 | 2026-12-02 | Cold water: dopamine +250% (Sramek et al., Eur J Appl Physiol 2000); cold showers -29% sick days (Buijze et al., PLOS One 2016) | videos/ep009-cold-water-dopamine.mp4 |

New episodes: studio/engine.py + studio/epNNN/ep.py (set EP_DIR with voice.wav + words.tsv).

## Learnings
- 2026-12-02 (stats of 12-01): myth-buster + number hook held best (steps "You DON'T need 10,000": 10.1 s avg, 50% at 2 s, 30% at 5 s); "your body after X" got the most views (no-sleep: 211 views, 2 shares). Abstract topics (gut, caffeine timeline) lost 65-73% by 3 s -> from ep007: myth-buster "your body" topics + thumbnail-first hook (engine.thumb_open: huge stacked claim + close-up Brainy at frame 0). TTS drops the last sentence: end script with "...question? Comment below!" so the question survives.
