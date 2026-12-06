"""
Headless dubbing pipeline (Phases 1-2): video -> audio -> stems -> transcript -> translation.

Usage:
    python pipeline.py input.mp4 --src en --tgt km --tone movie

Requires: ffmpeg, demucs (pip), faster-whisper (pip), anthropic (pip) or any LLM client.
Output: work/<name>/segments.json  (editable timestamped lines, original + translated)
"""
import argparse
import json
import subprocess
from pathlib import Path

LANG_NAMES = {"en": "English", "zh": "Mandarin Chinese", "km": "Khmer"}
# Rough speaking rate (characters/sec) used to budget translated line length.
# Tune these per language by measuring real clips.
CHARS_PER_SEC = {"en": 15, "zh": 5, "km": 12}


def run(cmd):
    print(">>", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)


# ---------- Phase 1: media ----------
def extract_audio(video: Path, out_dir: Path):
    mono = out_dir / "speech_16k.wav"   # for ASR
    stereo = out_dir / "audio_stereo.wav"  # for stem separation / mixing
    run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", mono])
    run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "2", "-ar", "44100", stereo])
    return mono, stereo


def separate_stems(stereo: Path, out_dir: Path):
    # Demucs two-stem mode: vocals + no_vocals (music/SFX bed)
    run(["python", "-m", "demucs", "--two-stems=vocals", "-o", out_dir / "stems", stereo])
    base = out_dir / "stems" / "htdemucs" / stereo.stem
    return base / "vocals.wav", base / "no_vocals.wav"


# ---------- Phase 2: ASR ----------
def transcribe(wav: Path, lang: str):
    from faster_whisper import WhisperModel

    model = WhisperModel("large-v3", compute_type="int8")  # use "float16" on GPU
    segments, _ = model.transcribe(str(wav), language=lang, vad_filter=True)
    return [
        {"id": i, "start": round(s.start, 2), "end": round(s.end, 2),
         "text": s.text.strip(), "speaker": "SPEAKER_1"}
        for i, s in enumerate(segments)
    ]


# ---------- Phase 2: translation with timing budget ----------
def translate(segments, src: str, tgt: str, tone: str):
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    for seg in segments:
        duration = seg["end"] - seg["start"]
        budget = int(duration * CHARS_PER_SEC[tgt])
        prompt = (
            f"Translate this {LANG_NAMES[src]} dialogue line into natural spoken "
            f"{LANG_NAMES[tgt]}. Tone: {tone}. The line must be speakable in "
            f"{duration:.1f} seconds, so aim for at most about {budget} characters. "
            f"Keep meaning over literalness. Return only the translation.\n\n{seg['text']}"
        )
        resp = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        seg["translation"] = resp.content[0].text.strip()
        seg["char_budget"] = budget
        seg["over_budget"] = len(seg["translation"]) > budget * 1.2
    return segments


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--src", choices=LANG_NAMES, required=True)
    ap.add_argument("--tgt", choices=LANG_NAMES, required=True)
    ap.add_argument("--tone", default="casual", help="casual | movie | formal")
    args = ap.parse_args()

    out = Path("work") / args.video.stem
    out.mkdir(parents=True, exist_ok=True)

    mono, stereo = extract_audio(args.video, out)
    vocals, bed = separate_stems(stereo, out)
    segs = transcribe(vocals if vocals.exists() else mono, args.src)
    segs = translate(segs, args.src, args.tgt, args.tone)

    (out / "segments.json").write_text(json.dumps(segs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done. Music/SFX bed: {bed}\nSegments: {out / 'segments.json'}")
    flagged = [s["id"] for s in segs if s["over_budget"]]
    if flagged:
        print(f"Lines likely too long for their slot (shorten or speed up TTS): {flagged}")


if __name__ == "__main__":
    main()
