"""
Data models for the Traffic Management Environment.

Uses Pydantic BaseModel for robust serialization in FastAPI/Hugging Face.
Inherits from OpenEnv base classes for compliance.
"""

from pydantic import BaseModel, ConfigDict
from typing import List, Dict, Any, Union
from openenv_core import Action, Observation


class TrafficAction(BaseModel, Action):
    """Action for the Traffic Management environment - phase index."""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    phase: int = 0
    metadata: Dict[str, Any] = {}


class TrafficObservation(BaseModel, Observation):
    """Observation from the Traffic Management environment."""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    occupancy_grid: List[List[int]] = [[0]*10 for _ in range(10)]
    lane_waiting_counts: List[int] = [0, 0, 0, 0]
    ambulance_detected: bool = False
    status_report: str = ""
    
    # Mandatory OpenEnv Protocol Fields (explicitly redeclared for Pydantic v2)
    done: bool = False
    reward: float = 0.0
    metadata: Dict[str, Any] = {}
