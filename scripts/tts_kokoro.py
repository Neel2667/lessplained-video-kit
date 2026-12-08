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


def _load_synth(voice: str):
    """Return a callable text -> float32 pcm @24kHz, or None when no backend works.

    Preference order:
    1. kokoro (KPipeline) — needs HuggingFace weights at runtime.
    2. kokoro_onnx — offline ONNX model + voices npz (works without HF).
    """
    try:
        from kokoro import KPipeline  # type: ignore

        lang_code = "b" if voice.startswith("b") else "a"
        pipeline = KPipeline(lang_code=lang_code)

        def synth_kp(text: str) -> np.ndarray:
            parts = [np.asarray(a, dtype=np.float32) for _, _, a in pipeline(text, voice=voice, speed=1.06)]
            return np.concatenate(parts) if parts else np.zeros(24000, dtype=np.float32)

        print(f"[tts] Backend: kokoro KPipeline ({voice})")
        return synth_kp
    except Exception as exc:
        print(f"[tts] KPipeline unavailable ({exc}); trying kokoro_onnx.")

    try:
        from kokoro_onnx import Kokoro, EspeakConfig  # type: ignore
        import espeakng_loader  # type: ignore

        model_path = ROOT / "out" / "models" / "kokoro-q8.onnx"
        if not model_path.exists():
            model_path = ROOT / "out" / "models" / "kokoro-fp16.onnx"
        voices_path = ROOT / "out" / "models" / "kokoro-voices.npz"
        if not model_path.exists() or not voices_path.exists():
            raise FileNotFoundError(f"missing {model_path} or {voices_path}")

        kokoro = Kokoro(
            str(model_path),
            str(voices_path),
            espeak_config=EspeakConfig(
                lib_path=str(espeakng_loader.get_library_path()),
                data_path=str(espeakng_loader.get_data_path()),
            ),
        )

        def synth_onnx(text: str) -> np.ndarray:
            audio, sr = kokoro.create(text, voice=voice, speed=1.06)
            if sr != 24000:  # defensive: pipeline contract is 24 kHz mono
                idx = np.linspace(0, len(audio) - 1, int(len(audio) * 24000 / sr)).astype(np.int64)
                audio = audio[idx]
            return np.asarray(audio, dtype=np.float32)

        print(f"[tts] Backend: kokoro_onnx ({voice}, {model_path.name})")
        return synth_onnx
    except Exception as exc:
        print(f"[tts] kokoro_onnx unavailable ({exc}); keeping silent/timed track.")
        return None


def build_episode_props(ep_path: Path, out_props_path: Path, use_kokoro: bool = True) -> dict:
    episode = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = str(episode.get("id", ep_path.stem))
    voice = str(episode.get("voice", "am_michael"))
    sample_rate = 24000
    gap_sec = 0.25

    synth = None
    if use_kokoro:
        synth = _load_synth(voice)

    pcms: List[np.ndarray] = []
    speech_durs: List[float] = []
    scene_texts: List[str] = []

    for scene in episode.get("scenes", []):
        text = str(scene.get("voiceover", "")).strip()
        target_dur = max(1.5, float(scene.get("end", 0)) - float(scene.get("start", 0)))

        if synth is not None and text:
            pcm = synth(text)
            if len(pcm) == 0:
                # kokoro_onnx/espeak occasionally returns empty audio for
                # punctuation-heavy sentences; retry with commas relaxed.
                for fallback in (text.replace(',', ''), text.replace(',', '.')):
                    pcm = synth(fallback)
                    if len(pcm) > 0:
                        print(f"[tts] comma-fallback synth for: {text[:48]!r}")
                        break
            if len(pcm) == 0:
                raise RuntimeError(f"TTS produced no audio for scene: {text[:80]!r}")
            speech_dur = len(pcm) / sample_rate
        else:
            speech_dur = target_dur
            pcm = np.zeros(int(speech_dur * sample_rate), dtype=np.float32)

        pcms.append(pcm)
        speech_durs.append(speech_dur)
        scene_texts.append(text)

    # Adapt the inter-scene gap so the episode lands exactly on its authored
    # durationSec (e.g. 60.0) instead of speech+fixed-gap overshoot.
    ep_target = float(episode.get("durationSec") or 0)
    if ep_target > 0 and pcms:
        cand = (ep_target - sum(speech_durs)) / len(pcms)
        if cand >= 0.05 and all(sd + cand >= 2.0 for sd in speech_durs):
            gap_sec = cand
        else:
            print(f"[tts] warning: cannot fit target {ep_target}s (gap would be {cand:.3f}s); using {gap_sec}s")

    chunks: List[np.ndarray] = []
    updated_scenes: List[dict] = []
    cursor = 0.0

    for scene, pcm, speech_dur, text in zip(episode.get("scenes", []), pcms, speech_durs, scene_texts):
        scene_dur = max(speech_dur + gap_sec, 2.0)
        pad_samples = max(0, int(round(scene_dur * sample_rate)) - len(pcm))
        chunks.append(np.concatenate([pcm, np.zeros(pad_samples, dtype=np.float32)]))

        updated = dict(scene)
        updated["start"] = round(cursor, 3)
        updated["end"] = round(cursor + scene_dur, 3)
        updated["wordTimings"] = _estimate_word_timings(text, updated["start"], speech_dur)
        updated_scenes.append(updated)
        cursor += scene_dur

    if synth is not None and chunks:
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
