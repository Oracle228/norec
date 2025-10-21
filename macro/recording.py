from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Dict, Any
import json
import os


@dataclass
class Frame:
    dt_ms: float
    dx: float
    dy: float
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Recording:
    name: str
    frames: List[Frame]
    meta: Dict[str, Any] = field(default_factory=dict)

    def duration_ms(self) -> float:
        return sum(f.dt_ms for f in self.frames)


def load_json(path: str) -> Recording:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    frames = [Frame(float(fr["dt_ms"]), float(fr["dx"]), float(fr["dy"]), fr.get("meta", {})) for fr in data.get("frames", [])]
    return Recording(data.get("name", os.path.splitext(os.path.basename(path))[0]), frames, data.get("meta", {}))


def save_json(rec: Recording, path: str) -> None:
    data = {
        "name": rec.name,
        "frames": [{"dt_ms": f.dt_ms, "dx": f.dx, "dy": f.dy, "meta": f.meta} for f in rec.frames],
        "meta": rec.meta,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

