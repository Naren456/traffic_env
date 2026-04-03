"""
Data models for the Traffic Management Environment.

Uses Pydantic Dataclasses for robust serialization in FastAPI/Hugging Face
while maintaining MRO compatibility with OpenEnv base classes.
"""

from typing import List, Dict, Any
from pydantic.dataclasses import dataclass
from openenv_core import Action, Observation


@dataclass(kw_only=True)
class TrafficAction(Action):
    """Action for the Traffic Management environment - phase index."""
    phase: int = 0
    metadata: Dict[str, Any] = None  # type: ignore

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass(kw_only=True)
class TrafficObservation(Observation):
    """Observation from the Traffic Management environment."""
    occupancy_grid: List[List[int]] = None  # type: ignore
    lane_waiting_counts: List[int] = None  # type: ignore
    ambulance_detected: bool = False
    status_report: str = ""
    
    # Mandatory OpenEnv Fields
    done: bool = False
    reward: float = 0.0
    metadata: Dict[str, Any] = None  # type: ignore

    def __post_init__(self):
        if self.occupancy_grid is None:
            self.occupancy_grid = [[0]*10 for _ in range(10)]
        if self.lane_waiting_counts is None:
            self.lane_waiting_counts = [0, 0, 0, 0]
        if self.metadata is None:
            self.metadata = {}
