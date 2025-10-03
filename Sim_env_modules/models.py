from pydantic import BaseModel
from typing import Tuple

class RacetrackConfig(BaseModel):
    track_matrix: list[list[int]]
    finish_line_positions: list[tuple[int, int]]
    start_positions: list[tuple[int, int]]

UpdateState = Tuple[int, Tuple[int, int], bool]
Action = Tuple[int, int]
Position = Tuple[int, int]