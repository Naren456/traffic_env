"""
Data models for the Traffic Management Environment.

UNIVERSAL VERSION: Dynamically handles differences between local and
Hugging Face environments (OpenEnv v0.1.x vs v0.2.x+).
Ensures no MRO or PydanticUserErrors occur regardless of base class type.
"""

from typing import List, Dict, Any, Type, Union
from pydantic import BaseModel, ConfigDict
from openenv_core import Action, Observation

# --- Universal Model Logic ---
def _wrap_env_model(base_cls: Type):
    """Dynamically determines the best way to extend the OpenEnv base class."""
    # Check if the base class is already a Pydantic BaseModel
    if issubclass(base_cls, BaseModel):
        # Already a Pydantic model - just return as is
        return base_cls
    else:
        # It's a standard dataclass - wrap it using Pydantic's dataclass support
        from pydantic.dataclasses import dataclass
        return dataclass(kw_only=True)(base_cls)

@_wrap_env_model
class TrafficAction(Action):
    """Action for the Traffic Management environment - phase index."""
    phase: int = 0
    metadata: Dict[str, Any] = None  # type: ignore

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@_wrap_env_model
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
