"""Prism's restricted constant-rate MP4 adapter for Rea Video's build_track."""
from dataclasses import dataclass
import cv2


@dataclass
class VideoInfo:
    fps: float
    duration: float
    frames: int
    height: int
    width: int


def open_clip(path):
    cap = cv2.VideoCapture(path, cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    if not cap.isOpened():
        raise ValueError("MP4 decoder could not open the clip")
    return cap


def video_info(path):
    cap = open_clip(path)
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if not (1 <= fps <= 60.01 and 2 <= n <= 3600 and n / fps <= 120.01):
            raise ValueError("Use a constant-rate MP4 up to 120 s, 3600 frames, 1–60 fps")
        if not (min(width, height) >= 32 and max(width, height) <= 4096
                and width * height <= 8_294_400 and 0.25 <= width / height <= 4):
            raise ValueError("Use a standard aspect ratio from 1:4 to 4:1 up to UHD")
        return VideoInfo(fps, n / fps, n, height, width)
    finally:
        cap.release()


def iter_frames(path, info, thumb_width):
    cap = open_clip(path)
    try:
        size = (thumb_width, round(thumb_width * info.height / info.width))
        for _ in range(info.frames):
            ok, frame = cap.read()
            if not ok:
                raise ValueError("MP4 stream ended before the declared frame count")
            yield cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
        if cap.grab():
            raise ValueError("Unexpected frames after the declared end")
    finally:
        cap.release()


def frame_timing(path, frames, fps):
    # Constant frame rate only. Rea's timebase is frame / fps when times=None.
    return None, frames / fps
