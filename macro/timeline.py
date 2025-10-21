from __future__ import annotations

from typing import List
from macro.recording import Recording, Frame


def normalize_duration(rec: Recording, target_ms: float) -> Recording:
    if rec.duration_ms() == 0:
        return rec
    scale = target_ms / rec.duration_ms()
    frames = [Frame(f.dt_ms * scale, f.dx, f.dy, f.meta) for f in rec.frames]
    return Recording(rec.name + ".norm", frames, rec.meta.copy())


def trim(rec: Recording, max_ms: float) -> Recording:
    acc = 0.0
    frames: List[Frame] = []
    for f in rec.frames:
        if acc + f.dt_ms > max_ms:
            break
        frames.append(f)
        acc += f.dt_ms
    return Recording(rec.name + ".trim", frames, rec.meta.copy())

