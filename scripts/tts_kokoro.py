"""Synthesize Kokoro TTS narration for an episode and write Remotion props JSON."""

import argparse
import json
from pathlib import Path
from typing import Dict, List
import wave

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def _estimate_word_timings(text: str, start: float, duration: float) -> List[Dict]:
    words = text.strip().split()
    if not words:
        return []
    weights = [max(1, len(w)) for w in words]
    total_w = sum(weights)
    cursor = start
    timings: List[Dict] = []
    for word, wt in zip(words, weights):
        w_dur = duration * (wt / total_w)
        timings.append({"word": word, "start": round(cursor, 3), "end": round(cursor + w_dur, 3)})
        cursor += w_dur
    return timings


def build_episode_props(ep_path: Path, out_props_path: Path, use_kokoro: bool = True) -> dict:
    episode = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = str(episode.get("id", ep_path.stem))
    voice = str(episode.get("voice", "am_michael"))
    sample_rate = 24000
    gap_sec = 0.25

    pipeline = None
    if use_kokoro:
        try:
            from kokoro import KPipeline  # type: ignore

            lang_code = "b" if voice.startswith("b") else "a"
            pipeline = KPipeline(lang_code=lang_code)
        except Exception as exc:
            print(f"[tts] Kokoro unavailable ({exc}); keeping silent/timed track.")

    chunks: List[np.ndarray] = []
    updated_scenes: List[dict] = []
    cursor = 0.0

    for scene in episode.get("scenes", []):
        text = str(scene.get("voiceover", "")).strip()
        target_dur = max(1.5, float(scene.get("end", 0)) - float(scene.get("start", 0)))

        if pipeline is not None and text:
            parts = [np.asarray(audio, dtype=np.float32) for _, _, audio in pipeline(text, voice=voice, speed=1.06)]
            pcm = np.concatenate(parts) if parts else np.zeros(int(target_dur * sample_rate), dtype=np.float32)
            speech_dur = len(pcm) / sample_rate
        else:
            speech_dur = target_dur
            pcm = np.zeros(int(speech_dur * sample_rate), dtype=np.float32)

        scene_dur = max(speech_dur + gap_sec, 2.0)
        pad_samples = max(0, int(round(scene_dur * sample_rate)) - len(pcm))
        chunks.append(np.concatenate([pcm, np.zeros(pad_samples, dtype=np.float32)]))

        updated = dict(scene)
        updated["start"] = round(cursor, 3)
        updated["end"] = round(cursor + scene_dur, 3)
        updated["wordTimings"] = _estimate_word_timings(text, updated["start"], speech_dur)
        updated_scenes.append(updated)
        cursor += scene_dur

    if pipeline is not None and chunks:
        vo_dir = ROOT / "assets" / "voiceovers"
        vo_dir.mkdir(parents=True, exist_ok=True)
        wav_path = vo_dir / f"{ep_id}.wav"
        combined = np.clip(np.concatenate(chunks) * 32767.0, -32768, 32767).astype(np.int16)
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(combined.tobytes())
        episode["voiceoverAudio"] = f"voiceovers/{ep_id}.wav"
    else:
        episode["voiceoverAudio"] = None

    episode["scenes"] = updated_scenes
    episode["durationSec"] = round(cursor, 3)
    out_props_path.parent.mkdir(parents=True, exist_ok=True)
    out_props_path.write_text(json.dumps(episode, indent=2), encoding="utf-8")
    print(f"[tts] Prepared {out_props_path} ({episode['durationSec']}s)")
    return episode


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Kokoro audio and Remotion props")
    parser.add_argument("--ep", type=Path, required=True)
    parser.add_argument("--out-props", type=Path, required=True)
    parser.add_argument("--no-tts", action="store_true")
    args = parser.parse_args()
    build_episode_props(args.ep, args.out_props, use_kokoro=not args.no_tts)


if __name__ == "__main__":
    main()
