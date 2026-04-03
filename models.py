"""
Data models for the Traffic Management Environment.

Defines the action (phase selection) and observation (grid + lane status) schemas.
"""

from dataclasses import dataclass, field
from typing import List
from openenv_core import Action, Observation


@dataclass(kw_only=True)
class TrafficAction(Action):
    """Action for the Traffic Management environment - phase index."""
    phase: int = 0


@dataclass(kw_only=True)
@dataclass(kw_only=True)
class TrafficObservation(Observation):
    """Observation from the Traffic Management environment."""
    occupancy_grid: List[List[int]] = field(default_factory=lambda: [[0]*10 for _ in range(10)])
    lane_waiting_counts: List[int] = field(default_factory=lambda: [0, 0, 0, 0])
    ambulance_detected: bool = False
    status_report: str = ""
    # Explicitly redeclare inherited fields to ensure robust __init__ behavior
    done: bool = False
    reward: float = 0.0
    metadata: dict = field(default_factory=dict)
