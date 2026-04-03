---
title: Traffic Management Environment
emoji: 🚦
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
app_port: 8000
tags:
  - openenv
  - reinforcement-learning
  - traffic-control
base_path: /web
---

# Traffic Management Environment

A high-fidelity, pure-Python traffic intersection simulation designed for Reinforcement Learning. Agents must manage a 4-way intersection by switching between North-South and East-West green phases to maximize vehicle throughput and minimize waiting times.

## 🚥 Environment Features

- **Pure-Python Simulator**: No external C++ dependencies (like CityFlow or SUMO), making it easy to deploy anywhere.
- **Dynamic Traffic**: Supports multiple traffic flow densities (Easy, Medium, Hard).
- **Rich Observations**: Includes a 10x10 occupancy grid, lane-specific waiting counts, and ambulance detection.
- **Reward System**: Penalty-based reward focusing on clearing vehicles and prioritizing emergency services.

## 🚀 Quick Start

The simplest way to interact with the environment is through the `TrafficEnv` client:

```python
from traffic_env import TrafficEnv, TrafficAction

# Connect to the environment (local or deployed)
env = TrafficEnv(base_url="http://localhost:8000")

# Reset the environment (Task: easy, medium, or hard)
obs = env.reset()
print(f"Initial Status: {obs.status_report}")

# Step with North-South Green (Phase 0)
result = env.step(TrafficAction(phase=0))
print(f"Cleared Cars: {result.observation.status_report}")
print(f"Reward: {result.reward}")

# Step with East-West Green (Phase 1)
result = env.step(TrafficAction(phase=1))
```

## 🛠️ Building & Deploying

### Building via Docker
```bash
# Build the image from root
docker build -t traffic-management:latest .

# Run the server
docker run -p 8000:8000 traffic-management:latest
```

### Deploying to Hugging Face
```bash
# Log in to HF (requires a WRITE token)
huggingface-cli login

# Push via OpenEnv CLI
openenv push --repo-id <your-username>/traffic_management
```

## 📊 Environment Details

### Action
**TrafficAction**
- `phase` (int): 
  - `0`: North-South Green / East-West Red
  - `1`: East-West Green / North-South Red

### Observation
**TrafficObservation**
- `occupancy_grid` (List[List[int]]): 10x10 grid representing vehicle positions.
- `lane_waiting_counts` (List[int]): Number of vehicles waiting in each of the 4 directions.
- `ambulance_detected` (bool): `True` if an emergency vehicle is in the intersection.
- `status_report` (str): Human-readable summary of the current step.

### Reward
The reward $R$ is calculated at each step based on:
- **Throughput**: Positive reward for vehicles successfully clearing the intersection.
- **Wait Penalty**: Small negative reward for every vehicle waiting in a lane.
- **Ambulance Priority**: Significant penalty if an ambulance is forced to wait.

## 📄 License
This project is licensed under the BSD 3-Clause License.
