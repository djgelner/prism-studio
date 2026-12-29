"""Offline ACE-Step settings preflight. No synthesis, sample data or service."""
import json
import math
import sys
import tempfile
from vendor import DataSampler, frame_count, main as cli


def unique(pairs):
    obj = {}
    for k,v in pairs:
        if k in obj:
            raise ValueError("Duplicate configuration field")
        obj[k] = v
    return obj


def preflight():
    if sys.argv[1:]:
        raise ValueError("Pass JSON on standard input only")
    text = sys.stdin.buffer.read(8193)
    if len(text) > 8192:
        raise ValueError("Input exceeds 8192 bytes")
    supplied = json.loads(text.decode("utf-8"), object_pairs_hook=unique)
    if type(supplied) is not dict or "audio_duration" not in supplied:
        raise ValueError("Provide audio_duration in seconds")
    fields = {"audio_duration": None, "format": "wav", "infer_step":60,
              "guidance_scale":15.0, "scheduler_type":"euler", "cfg_type":"apg"}
    if supplied.keys() - fields.keys():
        raise ValueError("Unsupported field. Use only "+", ".join(fields))
    fields.update(supplied)
    for key,low,high in (("audio_duration",0.1,240), ("guidance_scale",0,30), ("infer_step",1,200)):
        value=fields[key]
        if type(value) not in (int,float) or not low <= value <= high or not math.isfinite(value):
            raise ValueError(f"{key} must be {low} through {high}")
    if type(fields["infer_step"]) is not int:
        raise ValueError("infer_step must be an integer")
    for key, values in (("format",("mp3","ogg","flac","wav")), ("scheduler_type",("euler","heun","pingpong")),
                        ("cfg_type",("cfg","apg","cfg_star"))):
        if fields[key] not in values:
            raise ValueError(f"{key} must be one of {', '.join(values)}")
    # Run the original Click metadata parser, never the launch callback.
    with cli.make_context("acestep", []) as context:
        if context.params["share"] or context.params["server_name"] != "127.0.0.1":
            raise ValueError("Upstream sharing defaults changed")
    with tempfile.TemporaryDirectory() as tmp:
        with open(tmp+"/settings.json", "w", encoding="utf-8") as f:
            json.dump(fields, f, allow_nan=False)
        checked = DataSampler(tmp).sample()
        if checked != fields:
            raise ValueError("Parameter round trip failed")
    print(json.dumps({"valid": True, "settings":checked, "latent_frames":frame_count(checked["audio_duration"]),
                      "mode":"configuration only", "audio_generated":False}, allow_nan=False))


try:
    preflight()
except (ValueError, RecursionError) as exc:
    sys.exit(f"ACE-Step settings rejected. {exc}")
