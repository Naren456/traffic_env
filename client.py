"""Traffic Management Environment Client."""

from typing import Dict
from openenv_core import EnvClient, State
from openenv_core.client_types import StepResult

try:
    from .models import TrafficAction, TrafficObservation
except (ImportError, ValueError):
    from models import TrafficAction, TrafficObservation


class TrafficEnv(EnvClient[TrafficAction, TrafficObservation, State]):
    """Client for the Traffic Management Environment."""

    def _step_payload(self, action: TrafficAction) -> Dict:
        return {"phase": action.phase}

    def _parse_result(self, payload: Dict) -> StepResult[TrafficObservation]:
        obs_data = payload.get("observation", {})
        observation = TrafficObservation(
            occupancy_grid=obs_data.get("occupancy_grid", [[0]*10 for _ in range(10)]),
            lane_waiting_counts=obs_data.get("lane_waiting_counts", [0, 0, 0, 0]),
            ambulance_detected=obs_data.get("ambulance_detected", False),
            status_report=obs_data.get("status_report", ""),
            reward=payload.get("reward", 0.0),
            done=payload.get("done", False),
            metadata=obs_data.get("metadata", {}),
        )
        return StepResult(
            observation=observation,
            reward=payload.get("reward", 0.0),
            done=payload.get("done", False),
        )

    def _parse_state(self, payload: Dict) -> State:
        return State(
            episode_id=payload.get("episode_id"),
            step_count=payload.get("step_count", 0),
        )
