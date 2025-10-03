from pydantic import BaseModel, Field
from Sim_env_modules.models import RacetrackConfig, Position, Action
from typing import Any

class AgentConfig(BaseModel):
    racetrack: Any  # This will be a Racetrack instance, not RacetrackConfig
    episodes: int
    discount_factor: float
    epsilon: float

State = tuple[Position, Action]