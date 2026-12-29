"""Accept a single trusted local MP4. Output original Rea shot dictionaries."""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/opt/prism")
import cv2
import numpy as np
from rea_video.media import video_info
from rea_video.shots import build_track, detect_shots

LIMIT = 64 * 1024 * 1024


def main():
    cv2.setNumThreads(1)
    clip = Path("/tmp/input.mp4")
    data = sys.stdin.buffer.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("MP4 exceeds 64 MiB")
    if data[4:8] != b"ftyp":
        raise ValueError("Expected one MP4 on standard input")
    clip.write_bytes(data)
    del data
    info = video_info(str(clip))
    track = build_track(str(clip), info)
    shots = detect_shots(track)
    if not shots:
        raise ValueError("No frames found")
    payload = {"duration": round(info.duration, 6), "fps": info.fps, "frames": track.n,
               "timebase": "constant", "shots": [s.to_dict() for s in shots]}
    print(json.dumps(payload, default=np.generic.item, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OverflowError, OSError, cv2.error) as exc:
        sys.exit(f"Clip analysis failed. {exc}")
