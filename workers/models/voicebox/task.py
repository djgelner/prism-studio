"""Local Voicebox audio finishing. Stdin and stdout only."""
import io
import json
import sys
import wave
import numpy as np
from vendor import normalize_audio, quiet_cut_bounds, has_tts_runaway, trim_tts_output


def main(args):
    if len(args) > 1:
        raise ValueError("Choose one of a target RMS in dB, inspect, or trim")
    action = args[0] if args else "-20"
    limit = 32 * 1024**2
    data = sys.stdin.buffer.read(limit+1)
    if len(data) > limit:
        raise ValueError("WAV exceeds 32 MiB")
    with wave.open(io.BytesIO(data), "rb") as source:
        rate, channels, samples = source.getframerate(), source.getnchannels(), source.getnframes()
        if channels not in (1,2) or source.getsampwidth() != 2 or not 8000 <= rate <= 96000:
            raise ValueError("Supply mono or stereo PCM16 WAV at 8–96 kHz")
        if not 0 < samples <= rate*120:
            raise ValueError("Provide 0–120 seconds of nonempty audio")
        raw = source.readframes(samples)
        if len(raw) != samples*channels*2:
            raise ValueError("WAV data was truncated")
    signal = np.frombuffer(raw, dtype="<i2").reshape(-1,channels).astype(np.float32)/32768
    if action == "inspect":
        # RMS across channels avoids cancellation between stereo channels.
        level = np.sqrt((signal**2).mean(axis=1))
        cuts = quiet_cut_bounds(level, rate, window=12.0, search=1.5)
        report = {"sample_rate": rate, "channels": channels, "seconds": samples / rate,
                  "peak": float(np.abs(signal).max()), "rms": float(np.sqrt((signal**2).mean())),
                  "internal_gap_2s": bool(has_tts_runaway(level, sample_rate=rate)),
                  "suggested_cut_seconds": [round(end/rate,3) for _,end in cuts[:-1]]}
        print(json.dumps(report,allow_nan=False))
        return
    if action == "trim":
        if channels != 1:
            raise ValueError("Trim mode requires a mono track")
        out = trim_tts_output(signal[:,0], sample_rate=rate, max_internal_silence_ms=None)
    else:
        db = float(action)
        if not -48 <= db <= -6:
            raise ValueError("Choose an RMS target from -48 to -6 dBFS")
        # Limit gain before the upstream peak clamp to avoid flattening transients.
        peak = float(np.abs(signal).max())
        if peak:
            db = min(db, 20*np.log10(.85*float(np.sqrt((signal**2).mean()))/peak))
        out = normalize_audio(signal, target_db=db)
    with wave.open(sys.stdout.buffer, "wb") as dest:
        dest.setnchannels(channels)
        dest.setframerate(rate)
        dest.setsampwidth(2)
        dest.writeframes(np.rint(np.clip(out*32768,-32768,32767)).astype("<i2").tobytes())


try:
    main(sys.argv[1:])
except (wave.Error, OSError, EOFError, ValueError) as exc:
    sys.exit(f"Voicebox WAV rejected. {exc}")
