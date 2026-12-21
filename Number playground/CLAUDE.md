# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

The shared architecture (layout, navigation, review, audio) is in `../CLAUDE.md`. This file covers only what is specific to Number playground.

## Specifics

- **Games** (`GAMES`): `counter`, `howmany`, `add`, `subtract`, `addgrid`, `subgrid`, `make10`, `compare`, `missing`, `tens`, `shapes`. State prefixes: `c`, `h`, `a`, `u`, `xa`, `xs`, `t`, `m`, `n`, `o`, `s`. A 7th field in a `GAMES` entry makes its home card wide (`big2`).
- **Addition/subtraction grids:** one implementation drives both, configured by the `GRID` object (`addgrid`/`subgrid`). Rows are the first number and columns the second (0–9). In the subtraction grid, cells where the second number is bigger stay blank. Modes are Explore, where tapping a square reads it, and Fill it in, a quiz on the hidden squares. Filled squares are saved in `S.gd[id]` as `"a,b"` strings. Per-session state (`mode`, `sel`, `tgt`) is in `gst`. The grids reuse the `add:`/`sub:` review keys, so a miss here also comes back in Add it and Take away.
- **Advancing after a right answer:** `play()` returns `st.end`, the time in ms when the last clip finishes. `after(playPromise, stillValid, next, fallbackMs)` moves to the next question once the audio ends. Use it instead of a fixed `setTimeout`, which can cut off the spoken answer.
- **Shared helpers** (none of these exist in the phonics app):
  - `choices(el, getAns, onRight, onWrong)` handles number-choice clicks and keeps the lock in `el.dataset.lock`; `unlock(el)` clears it. The `compare` and `shapes` games still use their own handlers with `mLock`/`sLock`.
  - `near(ans, lo, hi)` builds the right answer plus two nearby wrong ones.
  - `optBtns()` renders the choice buttons.
  - `frames(n, emoji)` draws ten frames; `blocks(n)` draws base-ten blocks; `placeText()` gives the "hundreds, tens and ones" text.
  - `nw(n)` spells a number in words.
  - `shapeSVG()` draws the shapes inline.
- **Talking counter:** it has no quiz. It counts from 0 to `D.MAX` (120) by 1, 2, 5 or 10. It shows ten frames up to 20 and base-ten blocks above 20. The arrow and +/− keys work too. "Count for me" auto-counts on a `setInterval` (`auto`), and `show()` stops it with `stopAuto()` when you leave. Its state lives in `S.cn`, `S.step`, `S.obj` and `S.best` (highest number reached), and `start()` checks those values. The counter isn't counted in the grown-ups bars.
- **Data in `D`:** `OBJ` (things to count: plural name and emoji), `SHAPES`, `MAX`, `MP` (phrase text for device speech).
- **Storage key:** `number-playground-v1`. The reset button also clears `S.gd`, the filled grid squares.
- **Review keys:** `cnt:7`, `add:3+4`, `sub:9-2`, `make:6`, `cmp:<level>:more|less`, `seq:<level>`, `tens:47`, `shape:hexagon`.
- **Mascot:** `#bot` hops when a star is earned.

## Clip ids (`voice/index.json`)

| prefix | pack | meaning |
|---|---|---|
| `nu-<n>` | nums | numbers 0 to 120; build an id with `N(n)` |
| `m-` | talk | phrases (`m-plus`, `m-equals`, `m-yes`, `m-try`, `m-by5`, …), `m-hm-<object>` ("How many apples?") and `m-find-<shape>` |
| `sh-<shape>` | talk | shape names |

`tensSay(n)` puts together "4 tens, 7 ones" from number and phrase clips. Packs load in order: `nums`, then `talk`.
