#!/usr/bin/env python3
"""Restore the benchmark JPGs from their .jpg.b64 text copies.

The images in this folder are stored as Base64 text (.jpg.b64) so the whole
skill can travel through text-only channels. Run this script once after
cloning/downloading to get the original .jpg files back, byte for byte:

    python3 restore_images.py
"""
import base64
from pathlib import Path

here = Path(__file__).parent
for b64 in sorted(here.glob("*.jpg.b64")):
    out = here / b64.name[: -len(".b64")]
    out.write_bytes(base64.b64decode(b64.read_text()))
    print(f"restored {out.name}")
