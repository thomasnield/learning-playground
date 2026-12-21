# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Two learning-game apps for kindergarten and first grade, built the same way:

- `Phonics playground/`: letter sounds, blending, spelling, sight words and sentences. See its `CLAUDE.md`.
- `Number playground/`: counting to 120, adding and taking away, make 10, comparing, number patterns, tens and ones, shapes. See its `CLAUDE.md`.

Each app is one static `index.html` with all its CSS, data and JS inline, plus prerecorded audio in `voice/`. There is no build step, no package manager, no linter and no tests, and there is no shared code. The two pages are separate copies of the same framework, so **a fix to shared plumbing (audio, navigation, review, rewards) usually belongs in both files**.

## Running

Serve the app's folder over HTTP. Opening `file://` breaks `fetch('voice/...')`, and the page then falls back to device speech:

```
cd "Number playground" && python3 -m http.server 8000   # http://localhost:8000/#add
```

The URL hash selects a view (`#home`, `#grown`, or a game id). Audio stays off until the first pointerdown or keydown, because of browser autoplay rules. Both pages were first built as Claude artifacts: `window.claude?.hot` (snapshot/ready) is optional hot-reload glue, and `start()` runs without it.

## Shared architecture

- **Layout:** each game is a `<section class="pan" id="p-<id>">` with its own `<style>` block just before it. `body[data-view]` toggles between the home header/cards and the sticky top bar. Theming uses `light-dark()` and custom properties (`--pink`, `--blue`, …), and the `C` array cycles through those colors.
- **Content data:** all content is in the single `const D={...}` JSON literal at the top of the script.
- **Navigation:** the `GAMES` array is the source of truth for the home cards, titles and `VIEWS`. `go()`/`show()` set the hash, unhide `#p-<id>`, then call `ENTER[id](speak)`. Each game registers `ENTER.<id>`. On first entry this usually calls its `xNew()`.
- **Per-game pattern:** each game has a short prefix shared by its DOM ids and state: `xCur` (current item), `xNew(speak)`, plus a delegated click handler on the choices container. A correct answer calls `good(activity, key)`, then schedules the next item with `setTimeout`, guarded by `S.tab===<id>`. A wrong answer calls `miss(key)`.
- **Progress and review:** state `S` is saved in `localStorage` under a key ending in `-v1`. `S.miss[key]` drives spaced review: `pickW()` weights items by `1+3*min(misses,4)`. Review keys are typed strings (`type:value`). On the grown-ups page, `label()` turns them into readable text, so add a branch there for any new key type. `levels()` saves each game's level choice in `S.lv`. A star arrives with each correct answer, and every 10 stars there's a fanfare and a toast.
- **Audio:** clips are packed into a few MP3 files in `voice/`. `voice/index.json` maps each clip id to `[pack, byteOffset, byteLength]`. `load(id)` slices that byte range and decodes it with Web Audio. `play(...ids)` plays clips one after another; a number in the arguments adds a pause in ms. It returns each clip's start time. Packs are fetched on the first tap.
- **Missing clips fall back to device speech.** If any clip in a `play()` call is missing from `index.json`, the whole call uses `speechSynthesis` with text from `txt(id)`. So new content still works but sounds different. The repo has no script that generates or packs the clips. Voices come from the Kokoro-82M TTS model (voice `af_heart`); the phonics letter sounds come from Open Letter Sounds (CC0). New clips have to be appended to a pack, with their offsets written into `index.json`.
