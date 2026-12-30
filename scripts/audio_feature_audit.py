#!/usr/bin/env python3
"""Extract conservative signal features for music-audit workflows.
Requires numpy and soundfile. Optional librosa for estimates. It does not perform source separation,
ASR, LUFS metering, lyric alignment, or subjective quality scoring.
"""
import argparse, json, pathlib, sys
import numpy as np
import soundfile as sf

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("audio", help="Audio file path")
    ap.add_argument("--window", type=float, default=30.0)
    args = ap.parse_args()
    try:
        import librosa
    except Exception as exc:
        librosa = None
    try:
        data, sr = sf.read(args.audio, always_2d=True)
    except Exception as exc:
        print(json.dumps({"error": f"audio read failed: {exc}"}, ensure_ascii=True, allow_nan=False, indent=2))
        return 2
    x = data.astype(np.float32)
    mono = x.mean(axis=1)
    peak = float(np.max(np.abs(x))) if x.size else 0.0
    rms = float(np.sqrt(np.mean(x**2))) if x.size else 0.0
    duration = len(x) / sr if sr else 0.0
    result = {
        "file": pathlib.Path(args.audio).name,
        "duration_seconds": round(duration, 3),
        "sample_rate_hz": int(sr),
        "channels": int(data.shape[1]),
        "channel_layout": "mono" if data.shape[1] == 1 else "multi_channel_unverified_layout",
        "sample_peak_dbfs": round(20*np.log10(peak + 1e-12), 2),
        "rms_dbfs": round(20*np.log10(rms + 1e-12), 2),
        "metrics_note": "RMS and sample peak only; not LUFS or true peak.",
        "tempo_windows": [],
        "chroma_key_candidates": [],
        "spectral_centroid_hz": None,
        "limitations": [
            "Beat tracking is an estimate and may return half/double tempo.",
            "Chroma key candidates are heuristic, not verified key detection.",
            "Mixed audio does not permit reliable isolated voice/drum/bass claims.",
            "No ASR, source separation, LUFS or true-peak measurement is performed."
        ]
    }
    if not x.size or not np.isfinite(x).all():
        print(json.dumps({"error": "empty or invalid audio"}))
        return 2
    if peak == 0:
        result["sample_peak_dbfs"] = result["rms_dbfs"] = None
    if librosa is None or np.max(np.abs(mono)) < 1e-7 or duration < 1:
        result["limitations"].append("Skipped estimates: librosa unavailable, short audio or silent mono signal.")
    else:
        centroid = librosa.feature.spectral_centroid(y=mono, sr=sr)
        result["spectral_centroid_hz"] = round(float(np.mean(centroid)), 1)
        window = max(10.0, float(args.window))
        for start in np.arange(0, duration, window):
            seg = mono[int(start*sr):min(int((start+window)*sr), len(mono))]
            if len(seg) < sr*8:
                continue
            tempo = librosa.beat.beat_track(y=seg, sr=sr, units="frames")[0]
            result["tempo_windows"].append({
                "start_seconds": round(float(start), 2),
                "estimated_bpm": round(float(np.asarray(tempo).reshape(-1)[0]), 1)
            })
        harm = librosa.effects.harmonic(mono)
        chroma = librosa.feature.chroma_stft(y=harm, sr=sr).mean(axis=1)
        major = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
        minor = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
        names = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
        candidates = []
        for mode, profile in (("major", major), ("minor", minor)):
            for i, name in enumerate(names):
                score = float(np.corrcoef(chroma, np.roll(profile, i))[0,1])
                if np.isfinite(score): candidates.append({"key": name, "mode": mode, "correlation": round(score, 3)})
        result["chroma_key_candidates"] = sorted(candidates, key=lambda v: v["correlation"], reverse=True)[:4]
    print(json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
