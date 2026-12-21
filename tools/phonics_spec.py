#!/usr/bin/env python3
"""List the clips Phonics playground needs but doesn't have yet, as a spec for tools/voice.py.

usage:  python3 tools/phonics_spec.py > /tmp/spec.json
        .tts-venv/bin/python tools/voice.py "Phonics playground" /tmp/spec.json

It reads the D data object out of Phonics playground/index.html and covers:
phonogram sounds (ph-*) and key words, the 4- and 5-letter word levels
(word, "Can you spell" prompt, tile sounds) and the phrases in D.PH.
"""
import json, os, re, sys

APP = os.path.join(os.path.dirname(__file__), "..", "Phonics playground")

# phonogram sounds that aren't recorded letter sounds, as Kokoro (misaki) phonemes
PHON = {"ph-ah": "ˈɑ", "ph-uu": "ˈʊ", "ph-dh": "ð", "ph-ow": "ˈW", "ph-ar": "ˈɑɹ", "ph-oi": "ˈY",
        "ph-er": "ˈɜɹ", "ph-wor": "wˈɜɹ", "ph-ng": "ŋ", "ph-aw": "ˈɔ", "ph-or": "ˈɔɹ", "ph-ed": "ˈɛd",
        "ph-uf": "ˈʌf", "ph-of": "ˈɔf", "ph-zh": "ʒ"}
# tile sounds for phonogram tiles in Blend it / Spell it, reusing clips that say the same sound
TILE_ALIAS = {"s-ar": "ph-ar", "s-or": "ph-or", "s-ir": "ph-er", "s-er": "ph-er", "s-ur": "ph-er",
              "s-ng": "ph-ng", "s-ow": "ph-ow", "s-ou": "ph-ow", "s-qu": "s-q"}


def main():
    html = open(os.path.join(APP, "index.html"), encoding="utf-8").read()
    D = json.loads(re.search(r"const D=(\{.*?\});\n", html).group(1))
    idx = json.load(open(os.path.join(APP, "voice", "index.json")))
    wid = lambda w: w.lower().replace(" ", "-")
    clips = {}

    for pg, sounds in D.get("PG", []):
        for sid, word in sounds:
            if sid.startswith("ph-"):
                clips[sid] = {"ph": PHON[sid], "speed": 0.8}
            elif sid not in idx:
                sys.exit(f"phonogram {pg}: sound clip {sid} doesn't exist; add it to PHON as ph-*")
            clips["w-" + wid(word)] = word

    for lv in ("FOUR", "FIVE"):
        for tiles, _ in D.get(lv, []):
            w = "".join(tiles)
            clips["w-" + w] = w
            clips["qs-" + w] = f"Can you spell {w}?"
            for g in tiles:
                sid = "s-" + g
                if sid not in idx:
                    if sid not in TILE_ALIAS:
                        sys.exit(f"tile {g} in {w} has no sound clip; add it to TILE_ALIAS")
                    tgt = TILE_ALIAS[sid]
                    if tgt.startswith("ph-"):
                        clips[tgt] = {"ph": PHON[tgt], "speed": 0.8}
                    clips[sid] = {"alias": tgt}

    for k, text in D["PH"].items():
        clips["p-" + k] = text

    missing = {k: v for k, v in clips.items() if k not in idx}
    # aliases last, so their targets are recorded first
    missing = dict(sorted(missing.items(), key=lambda kv: isinstance(kv[1], dict) and "alias" in kv[1]))
    json.dump({"pack": "phono", "speed": 0.9, "clips": missing}, sys.stdout, ensure_ascii=False, indent=1)
    print(f"{len(missing)} clips to record", file=sys.stderr)


if __name__ == "__main__":
    main()
