from dataclasses import dataclass


@dataclass
class Result:
    segments: list           # list[Segment], in time order
    notes: list              # list[(time, explanation text)]
