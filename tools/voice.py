#!/usr/bin/env python3
"""Record clips with Kokoro-82M (voice af_heart) and append them to an app's voice packs.

usage:  .tts-venv/bin/python tools/voice.py "<app dir>" <specs.json> [--force]

specs.json:
  {"pack": "phono",
   "clips": {"w-though": "though",            # text to speak
             "ph-ow":    {"ph": "ˈW"},         # Kokoro (misaki) phonemes, for sounds that aren't words
             "p-asIn":   {"text": "as in", "speed": 1},
             "s-ou":     {"alias": "ph-ow"}},  # reuse another clip's bytes
   "speed": 0.9}                              # optional; a clip may also give its own "speed"

Each clip is synthesized, trimmed of silence, encoded like the existing clips
(24 kHz mono MP3, 40 kb/s), appended to voice/<pack>.mp3, and its
[pack, offset, length] written to voice/index.json.
Ids already in index.json are skipped unless --force (which appends a new copy and repoints the id).
"""
import json, os, subprocess, sys, tempfile

TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.02,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06,areverse")


def encode(audio, sr=24000):
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        wav, mp3 = os.path.join(d, "c.wav"), os.path.join(d, "c.mp3")
        sf.write(wav, audio, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", TRIM,
                        "-ac", "1", "-ar", "24000", "-b:a", "40k", mp3], check=True)
        return open(mp3, "rb").read()


def main():
    force = "--force" in sys.argv
    app, spec_path = [a for a in sys.argv[1:] if not a.startswith("--")]
    vdir = os.path.join(app, "voice")
    ipath = os.path.join(vdir, "index.json")
    idx = json.load(open(ipath))
    spec = json.load(open(spec_path))
    pack = spec["pack"]
    todo = {k: v for k, v in spec["clips"].items() if force or k not in idx}
    speak = {k: v for k, v in todo.items() if not (isinstance(v, dict) and "alias" in v)}

    if speak:
        import numpy as np
        from kokoro import KPipeline
        pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
        ppath = os.path.join(vdir, pack + ".mp3")
        with open(ppath, "ab") as out:
            for n, (k, v) in enumerate(speak.items(), 1):
                sp = v.get("speed", spec.get("speed", 1)) if isinstance(v, dict) else spec.get("speed", 1)
                if isinstance(v, dict) and "ph" in v:
                    gen = pipe.generate_from_tokens(v["ph"], voice="af_heart", speed=sp)
                else:
                    gen = pipe(v["text"] if isinstance(v, dict) else v, voice="af_heart", speed=sp)
                parts = [r.audio for r in gen if r.audio is not None]
                if not parts:
                    print(f"  ! no audio for {k}", file=sys.stderr)
                    continue
                audio = np.concatenate([p.numpy() if hasattr(p, "numpy") else p for p in parts])
                data = encode(audio)
                off = out.tell()
                out.write(data)
                idx[k] = [pack, off, len(data)]
                print(f"  [{n}/{len(speak)}] {k}  {len(data)} bytes")

    for k, v in todo.items():
        if isinstance(v, dict) and "alias" in v:
            if v["alias"] not in idx:
                print(f"  ! alias target {v['alias']} missing for {k}", file=sys.stderr)
                continue
            idx[k] = idx[v["alias"]]

    with open(ipath, "w") as f:
        json.dump(idx, f, ensure_ascii=False, separators=(",", ":"))
    print(f"done: {len(todo)} new or updated, {len(spec['clips']) - len(todo)} already there")


if __name__ == "__main__":
    main()
