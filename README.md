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

## 🧠 How to Train Your Model

This environment is designed for **Reinforcement Learning from Human Feedback (RLHF)** and **Group Relative Policy Optimization (GRPO)**.

### Training Workflow
1.  **Environment Deployment**: Deploy this space to Hugging Face (which provides the Reward Signal $R$).
2.  **Dataset Preparation**: Use the `TrafficObservation` grid as a text-based "Prompt" to the LLM.
3.  **Policy Optimization (GRPO)**:
    -   Generate multiple completions for the same traffic state.
    -   Calculate rewards using the `/step` endpoint.
    -   Update the model weights to favor actions that yield higher rewards (normalized against the group average).

### Example Training Logic (Simplified)
```python
# Use the GRPOTrainer from TRL
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[traffic_reward_func],
    args=training_args,
    train_dataset=dataset,
)
```

### Reward Signal Optimization
The environment provides a normalized reward (0 to 1). For optimal training:
-   **Phase 0/1 Choice**: The model should learn to prioritize lanes with higher `lane_waiting_counts`.
-   **Ambulance Priority**: Look for `ambulance_detected: True` and immediately switch to the corresponding phase.
-   **Stay Penalty**: The model loses a small amount of reward for every step, encouraging fast clearing of the intersection.

## ✅ Implementation Status
- [x] Pure-Python Simulator
- [x] Pydantic BaseModel for API stability
- [x] Gradio Visual UI
- [x] OpenEnv SDK Compliance
