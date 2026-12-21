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
- **Missing clips fall back to device speech.** If any clip in a `play()` call is missing from `index.json`, the whole call uses `speechSynthesis` with text from `txt(id)`. So new content still works but sounds different. Voices come from the Kokoro-82M TTS model (voice `af_heart`); the phonics letter sounds (`s-*`) come from Open Letter Sounds (CC0).
- **Advancing after a right answer:** `play()` returns `st.end`, the time in ms when the last clip finishes. `after(playPromise, stillValid, next, fallbackMs)` moves on once the audio ends. Use it instead of a fixed `setTimeout`, which cuts off the spoken answer. The Number playground uses it everywhere; in the Phonics playground only Flash cards uses it so far.

## Recording new clips

Kokoro is installed in `.tts-venv/` at the repo root, which git ignores. To rebuild it: `uv venv --python 3.12 .tts-venv`, then install `kokoro soundfile "torch<2.10"` and the spaCy `en_core_web_sm` wheel, and `brew install espeak-ng`. torch 2.10 and later breaks spaCy's `curated_transformers`.

- `tools/voice.py "<app dir>" spec.json` synthesizes clips, trims silence, encodes them like the existing ones (24 kHz mono MP3, 40 kb/s), appends them to `voice/<pack>.mp3` and writes `index.json`. A spec entry can be text, `{"ph": "<misaki phonemes>"}` for sounds that aren't words, or `{"alias": "<id>"}` to reuse another clip's bytes. Ids already present are skipped, and packs are only ever appended to.
- `python3 tools/phonics_spec.py > spec.json` reads `D` from the Phonics playground's `index.html` and writes a spec for every clip it needs but lacks: phonogram sounds and key words, the 4-/5-letter words and their prompts, and `D.PH` phrases. After changing phonics content, run it and then `voice.py`. When it reports 0 clips to record, the content is fully voiced.
