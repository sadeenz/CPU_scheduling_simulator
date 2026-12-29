from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Segment:
    pid: str | None          # None means the CPU is idle
    start: int
    end: int
