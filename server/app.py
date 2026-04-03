import os

"""
FastAPI application for the Traffic Management Environment.

Endpoints:
    - POST /reset: Reset the environment
    - POST /step: Execute an action
    - GET /state: Get current environment state
    - GET /schema: Get action/observation schemas
    - WS /ws: WebSocket endpoint for persistent sessions

Usage:
    uvicorn server.app:app --host 0.0.0.0 --port 8000
"""

from openenv_core import create_app

try:
    from ..models import TrafficAction, TrafficObservation
    from .traffic_environment import TrafficManagementEnvironment
except (ImportError, ModuleNotFoundError, SystemError):
    from models import TrafficAction, TrafficObservation
    from server.traffic_environment import TrafficManagementEnvironment


# Create the app — openenv-core v0.2.2+ expects the environment class for multi-session support
app = create_app(
    TrafficManagementEnvironment,
    TrafficAction,
    TrafficObservation,
    env_name="traffic_management",
)

# Task-specific endpoints (set env var, next /reset picks it up)
@app.post("/reset/easy")
async def reset_easy():
    os.environ["CURRENT_TASK"] = "easy"
    return {"status": "task set to easy"}

@app.post("/reset/medium")
async def reset_medium():
    os.environ["CURRENT_TASK"] = "medium"
    return {"status": "task set to medium"}

@app.post("/reset/hard")
async def reset_hard():
    os.environ["CURRENT_TASK"] = "hard"
    return {"status": "task set to hard"}


def main(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()
