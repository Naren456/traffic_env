"""
Traffic Management Environment — Pure-Python Simulator.

Replaces CityFlow with a lightweight, deterministic traffic model so the
environment can run anywhere without C++ / cmake dependencies.
"""

import os
import json
import random
import math
from uuid import uuid4
from typing import Dict, List

from openenv_core import Environment, State

try:
    from ..models import TrafficAction, TrafficObservation
except (ImportError, SystemError):
    from models import TrafficAction, TrafficObservation


# ---------------------------------------------------------------------------
#  Lightweight Traffic Simulator (replaces CityFlow)
# ---------------------------------------------------------------------------

class _Vehicle:
    __slots__ = ("vid", "lane", "pos", "speed", "wait_time", "is_emergency")

    def __init__(self, vid: str, lane: int, is_emergency: bool = False):
        self.vid = vid
        self.lane = lane
        self.pos: float = 0.0
        self.speed: float = 0.0
        self.wait_time: int = 0
        self.is_emergency = is_emergency


class TrafficSim:
    """
    4-lane intersection simulator.
    Lanes: 0=North, 1=South, 2=East, 3=West
    Phase mapping:
      0 → N-S green   (lanes 0,1 move)
      1 → E-W green   (lanes 2,3 move)
    """

    ROAD_LENGTH = 200.0   # metres
    MAX_SPEED = 11.11     # m/s  (~40 km/h)
    SPAWN_JITTER = 0.3

    def __init__(self, spawn_rates: List[float], seed: int = 42):
        """
        spawn_rates: vehicles/second for [N, S, E, W] lanes.
        """
        self.spawn_rates = spawn_rates
        self.rng = random.Random(seed)
        self.vehicles: List[_Vehicle] = []
        self.finished: int = 0
        self.sim_time: int = 0
        self._vid_counter = 0
        self.current_phase = 0

    def reset(self, spawn_rates: List[float] | None = None):
        if spawn_rates is not None:
            self.spawn_rates = spawn_rates
        self.vehicles.clear()
        self.finished = 0
        self.sim_time = 0
        self._vid_counter = 0
        self.current_phase = 0

    def set_phase(self, phase: int):
        self.current_phase = phase % 2   # only 2 valid phases

    def step(self):
        """Advance simulation by 1 second."""
        self.sim_time += 1

        # --- spawn new vehicles ---
        for lane_idx, rate in enumerate(self.spawn_rates):
            if self.rng.random() < rate:
                is_emg = self.rng.random() < 0.02  # 2 % ambulance chance
                self._vid_counter += 1
                self.vehicles.append(
                    _Vehicle(f"v_{self._vid_counter}", lane_idx, is_emg)
                )

        # --- move / wait ---
        green_lanes = {0, 1} if self.current_phase == 0 else {2, 3}
        survivors: List[_Vehicle] = []
        for v in self.vehicles:
            if v.lane in green_lanes:
                v.speed = self.MAX_SPEED
                v.pos += v.speed
                v.wait_time = 0
            else:
                v.speed = 0.0
                v.wait_time += 1

            if v.pos >= self.ROAD_LENGTH:
                self.finished += 1  # vehicle exits
            else:
                survivors.append(v)
        self.vehicles = survivors

    # --- query helpers ---
    def get_vehicle_count(self) -> int:
        return len(self.vehicles)

    def get_finished_count(self) -> int:
        return self.finished

    def get_speeds(self) -> Dict[str, float]:
        return {v.vid: v.speed for v in self.vehicles}

    def get_lane_waiting(self) -> List[int]:
        counts = [0, 0, 0, 0]
        for v in self.vehicles:
            if v.speed < 0.1:
                counts[v.lane] += 1
        return counts

    def has_ambulance(self) -> bool:
        return any(v.is_emergency for v in self.vehicles)

    def build_occupancy_grid(self, size: int = 10) -> List[List[int]]:
        grid = [[0] * size for _ in range(size)]
        for v in self.vehicles:
            pos_idx = min(int(v.pos / self.ROAD_LENGTH * size), size - 1)
            
            if v.lane == 0:     # North -> South
                row, col = pos_idx, 4
            elif v.lane == 1:   # South -> North
                row, col = (size - 1) - pos_idx, 5
            elif v.lane == 2:   # East -> West
                row, col = 4, (size - 1) - pos_idx
            else:               # West -> East (Lane 3)
                row, col = 5, pos_idx
                
            val = 2 if v.is_emergency else 1
            grid[row][col] = max(grid[row][col], val)
        return grid


# ---------------------------------------------------------------------------
#  Difficulty presets  (spawn rates per lane per second)
# ---------------------------------------------------------------------------
TASK_CONFIGS = {
    "easy":   [0.15, 0.15, 0.10, 0.10],
    "medium": [0.40, 0.20, 0.30, 0.15],
    "hard":   [0.60, 0.55, 0.50, 0.45],
}


# ---------------------------------------------------------------------------
#  OpenEnv Environment
# ---------------------------------------------------------------------------

class TrafficManagementEnvironment(Environment):
    """
    High-fidelity Traffic Management RL Environment.
    
    Example:
        >>> with TrafficEnv.from_env("Narendra78/traffic_management", token="<YOUR_HF_TOKEN>") as env:
        >>>     result = await env.step(TrafficAction(phase=0))
    """

    SUPPORTS_CONCURRENT_SESSIONS: bool = True

    def __init__(self):
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self.sim = TrafficSim(spawn_rates=TASK_CONFIGS["easy"])
        self.last_phase = 0
        self.vehicle_wait_times: Dict[str, int] = {}

    # ---- OpenEnv interface --------------------------------------------------

    def reset(self) -> TrafficObservation:
        task = os.getenv("CURRENT_TASK", "easy")
        rates = TASK_CONFIGS.get(task, TASK_CONFIGS["easy"])
        self.sim.reset(spawn_rates=rates)
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self.last_phase = 0
        self.vehicle_wait_times.clear()
        return self._obs(reward=0.0, done=False)

    def step(self, action: TrafficAction) -> TrafficObservation:  # type: ignore[override]
        self._state.step_count += 1
        target_phase = action.phase % 2

        # 1. Yellow buffer on phase change (3 s)
        penalty = 0.0
        if target_phase != self.last_phase:
            for _ in range(3):
                self.sim.step()          # yellow seconds
            penalty = 0.05
            self.last_phase = target_phase

        # 2. Green phase (7 s) → total 10 s per agent step
        self.sim.set_phase(target_phase)
        before = self.sim.get_finished_count()
        for _ in range(7):
            self.sim.step()
            self._track_waits()
        cleared = self.sim.get_finished_count() - before

        # 3. Reward
        reward = self._reward(cleared, penalty)

        # 4. Done?
        done = (self.sim.get_vehicle_count() == 0 and cleared == 0
                and self._state.step_count > 5)

        return self._obs(reward=reward, done=done)

    @property
    def state(self) -> State:
        return self._state

    # ---- internals ----------------------------------------------------------

    def _track_waits(self):
        for vid, spd in self.sim.get_speeds().items():
            if spd < 0.1:
                self.vehicle_wait_times[vid] = self.vehicle_wait_times.get(vid, 0) + 1
            else:
                self.vehicle_wait_times[vid] = 0

    def _reward(self, cleared: int, penalty: float) -> float:
        max_wait = max(self.vehicle_wait_times.values()) if self.vehicle_wait_times else 0
        starvation = 0.5 if max_wait > 120 else 0.0
        total_wait = sum(self.vehicle_wait_times.values())
        raw = cleared - total_wait * 0.001 - penalty - starvation
        return max(0.0, min(1.0, (raw + 2.0) / 10.0))

    def _obs(self, reward: float, done: bool) -> TrafficObservation:
        max_wait = max(self.vehicle_wait_times.values()) if self.vehicle_wait_times else 0
        starvation_msg = f"CRITICAL: Starvation on {max_wait}s!" if max_wait > 90 else "Lanes clear"
        
        status = (
            f"Phase: {self.last_phase}, Step: {self._state.step_count}, "
            f"Cars: {self.sim.get_vehicle_count()}, "
            f"Cleared: {self.sim.get_finished_count()}, "
            f"Max Wait: {max_wait}s"
        )
        
        return TrafficObservation(
            occupancy_grid=self.sim.build_occupancy_grid(),
            lane_waiting_counts=self.sim.get_lane_waiting(),
            ambulance_detected=self.sim.has_ambulance(),
            status_report=f"{status} | {starvation_msg}",
            reward=reward,
            done=done,
            metadata={"step": self._state.step_count, "max_wait": max_wait},
        )
