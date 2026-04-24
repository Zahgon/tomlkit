from __future__ import annotations
import contextlib
import sys
PY38 = sys.version_info >= (3, 8)

def decode(string: str | bytes, encodings: list[str] | None=None) -> str:
    pass