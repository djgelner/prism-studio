"""Prism ImageQuantize adapter. Distributed under the included GNU GPL v3."""
import io
import sys
import numpy as np
import torch
from PIL import Image
from vendor import Quantize


def main(args):
    colors = int(args[0]) if args else 16
    mode = args[1] if len(args) > 1 else "bayer-4"
    if len(args) > 2 or not 2 <= colors <= 256 or mode not in (
        "none", "floyd-steinberg", "bayer-2", "bayer-4", "bayer-8", "bayer-16"
    ):
        raise ValueError("Expected 2–256 colors and a supported dither mode")
    cap = 32 * 1024**2
    data = sys.stdin.buffer.read(cap+1)
    if len(data) > cap:
        raise ValueError("PNG input exceeds 32 MiB")
    with Image.open(io.BytesIO(data), formats=["PNG"]) as source:
        if source.width * source.height > 8_294_400 or max(source.size) > 8192 or source.is_animated:
            raise ValueError("Expected one still frame up to 8,294,400 pixels, 8192 per side")
        has_alpha = "A" in source.getbands() or "transparency" in source.info
        frame = np.array(source.convert("RGBA" if has_alpha else "RGB"))
    with torch.inference_mode():
        batch = torch.from_numpy(frame).unsqueeze(0).float().div_(255)
        output = Quantize.execute(batch, colors, mode)[0]
        pixels = output.mul(255).round().byte().numpy()
    Image.fromarray(pixels).save(sys.stdout.buffer, "PNG")


try:
    main(sys.argv[1:])
except (ValueError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
    sys.exit(f"ImageQuantize input rejected. {exc}")
