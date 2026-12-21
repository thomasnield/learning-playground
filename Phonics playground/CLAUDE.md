# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

The shared architecture (layout, navigation, review, audio) is in `../CLAUDE.md`. This file covers only what is specific to Phonics playground.

## Specifics

- **Games** (`GAMES`): `letters`, `match`, `detective`, `rhyme`, `families`, `blend`, `spell`, `magic`, `sight`, `read`, `flash`. State prefixes: `m`, `d`, `r`, `f`, `b`, `p`, `g`, `s`, `rd`, `fc`. Each game uses its own `xLock` flag to block clicks after a correct answer.
- **Flash cards (`flash`):** the child reads the word aloud, can tap a letter to hear its sound, then flips the card to hear the word and see its picture, and taps "I read it!" (a star) or "Practice again" (`S.miss` goes up, with no oops sound). The decks in `FC` are built from existing lists (CVC, BLENDS, DIGW, MAGIC, SIGHT), so everything uses clips that are already recorded. In magic-e words the vowel tile plays the letter name and the final e is silent. Review keys are shared with the other games (`word:`, `sight:`), so flash cards count toward sight words known.
- **Data in `D`:** `LET`, `DIG`, `VT` (letters, digraphs, vowel teams), `MORE`, `FAM` (word families; an empty emoji means the word has no picture), `RIME`, `KEYS`, `CVC`, `BLENDS`, `DIGW`, `MAGIC`, `SIGHT` (split into 3 sets of 12), `SENT`, `CONF` (letters that look alike, used as distractors in Big and little), and `PH` (phrases).
- **Storage key:** `phonics-playground-v1`. Family words found are kept in `S.found`.
- **Review keys:** `case:a`, `snd:b`, `word:cat`, `rhyme:hat`, `magic:cap`, `sight:the`, `sent:3`.
- **Mascot:** the purple owl `#owl` hops when a star is earned.

## Clip ids (`voice/index.json`)

| prefix | pack | meaning |
|---|---|---|
| `n-` | core | letter name (`n-a`, `n-sh`) |
| `s-` | core | letter or digraph sound |
| `p-` | core | phrase, keyed like `D.PH` |
| `fam-`, `r-` | core | "The -at family" and rime sound |
| `w-` | words | a word, with spaces turned into `-` by `wid()` (`w-yo-yo`) |
| `qf-` `qm-` `qe-` `qs-` `qw-` `qr-` | asks | first/middle/last-sound, spell, find-word and rhyme prompts |
| `sn-<i>` | sent | sentence `D.SENT[i]` |

Packs load in order: `core`, then `words`, `asks` and `sent`.
