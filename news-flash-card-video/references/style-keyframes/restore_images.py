#!/usr/bin/env python3
"""Restore style-keyframe JPGs from .jpg.b64 text files (GitHub text-only push channel)."""
from pathlib import Path
import base64
for b64 in sorted(Path(__file__).parent.glob("*.jpg.b64")):
    out = b64.with_suffix("")
    out.write_bytes(base64.b64decode(b64.read_text()))
    print(out.name, out.stat().st_size)
