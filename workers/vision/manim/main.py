"""Render a partial rose by evaluating a ManimGL cubic Bézier path."""
import json
import math
import re
import sys

sys.path.insert(0, "/opt/prism")
import numpy as np
from manimlib.utils.bezier import bezier, partial_bezier_points
from manimlib.utils.rate_functions import smooth


def parameters():
    raw = sys.stdin.buffer.read(4097)
    if len(raw) > 4096:
        raise ValueError("JSON exceeds 4096 bytes")
    req = json.loads(raw) if raw.strip() else {}
    if not isinstance(req, dict) or set(req) - {"format", "phase", "petals", "color"}:
        raise ValueError("Use format, petals, phase or color only")
    fmt, color = req.get("format", "png"), req.get("color", "#FFB63D")
    n, phase = req.get("petals", 5), req.get("phase", 1.0)
    if type(n) is not int or n not in range(3, 20, 2):
        raise ValueError("petals must be an odd integer from 3 through 19")
    if type(phase) not in (int, float) or not 0 <= phase <= 1:
        raise ValueError("phase must be a finite number from 0 through 1")
    if not isinstance(color, str) or not re.fullmatch("#[a-fA-F0-9]{6}", color):
        raise ValueError("color must use #RRGGBB")
    if fmt not in ("points", "png"):
        raise ValueError("format must be points or png")
    return n, phase, fmt, color


def geometry(n, phase):
    # Hermite control handles are derived analytically. ManimGL evaluates the
    # cubic samples and splits the last segment at the animation playhead.
    segments, subdivisions = 384, 8
    angle = np.linspace(0, np.pi, segments + 1)
    radial = np.stack([np.cos(angle), np.sin(angle)], axis=1)
    tangent = np.stack([-np.sin(angle), np.cos(angle)], axis=1)
    radius = np.cos(n * angle)[:, None]
    anchors = radius * radial
    handles = (radius * tangent - n * np.sin(n * angle)[:, None] * radial) * (math.pi / (3 * segments))
    progress = min(1.0, max(0.0, smooth(phase))) * segments
    points = [anchors[0]]
    ts = np.linspace(0, 1, subdivisions + 1)[1:, None]
    for i in range(math.ceil(progress)):
        cp = [anchors[i], anchors[i] + handles[i], anchors[i + 1] - handles[i + 1], anchors[i + 1]]
        if progress - i < 1:
            cp = partial_bezier_points(cp, 0, progress - i)
        points.extend(bezier(cp)(ts))
    return np.clip(np.asarray(points), -1, 1)


def main():
    n, phase, fmt, color = parameters()
    points = geometry(n, phase)
    if fmt == "points":
        print(json.dumps({"points": points.round(8).tolist(), "petals": n, "phase": phase},
                         separators=(",", ":"), allow_nan=False))
        return
    sys.stdout.buffer.write(png(points, color))


def png(points, color):
    """Rasterize known geometry on transparency. No image decoders required."""
    import struct
    import zlib

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    # Stamp soft-edged circular brush tips at half-pixel intervals or finer.
    width, height = 1280, 720
    pixels = points * [304, -304] + [640, 360]
    alpha = np.zeros((height, width), dtype=np.uint8)

    def brush(samples, radius):
        size = int(radius + 1)
        offsets = np.arange(-size, size + 1)
        for block in range(0, len(samples), 512):
            loc = samples[block:block + 512]
            x, y = loc.T
            xx = np.floor(x).astype(int)[:, None] + offsets
            yy = np.floor(y).astype(int)[:, None] + offsets
            d = np.hypot((xx - x[:, None])[:, None, :], (yy - y[:, None])[:, :, None])
            opacity = (255 * np.clip(radius + 0.5 - d, 0, 1)).round().astype(np.uint8)
            np.maximum.at(alpha, (yy[:, :, None], xx[:, None, :]), opacity)

    if len(pixels) > 1:
        density = max(1, math.ceil(2 * np.linalg.norm(np.diff(pixels, axis=0), axis=1).max()))
        t = (np.arange(density) / density)[None, :, None]
        brush(((1 - t) * pixels[:-1, None] + t * pixels[1:, None]).reshape(-1, 2), 2.5)
    brush(pixels[-1:], 10)
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[alpha > 0, :3] = list(bytes.fromhex(color[1:]))
    rgba[:, :, 3] = alpha
    raw = b"".join(b"\0" + row.tobytes() for row in rgba)
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RecursionError) as exc:
        sys.exit(f"Invalid design input. {exc}")
