"""
Inference Script for Traffic Management Environment
===================================================
MANDATORY OpenEnv Format compliance. Evaluates Easy, Medium, and Hard tasks.
"""

import asyncio
import sys
import os
import re
import textwrap
import httpx
from typing import List, Optional
from openai import OpenAI

# Ensure local imports work correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Dynamic imports
try:
    from client import TrafficEnv
    from models import TrafficAction, TrafficObservation
except ImportError:
    from .client import TrafficEnv
    from .models import TrafficAction, TrafficObservation

API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY")
API_BASE_URL = os.getenv("API_BASE_URL") or "https://router.huggingface.co/v1"
MODEL_NAME = os.getenv("MODEL_NAME") or "Qwen/Qwen2.5-72B-Instruct"
BENCHMARK = os.getenv("TRAFFIC_BENCHMARK", "traffic-management")

MAX_STEPS = 20
TEMPERATURE = 0.2
MAX_TOKENS = 50
SUCCESS_SCORE_THRESHOLD = 0.3
MAX_EPISODE_REWARD = 1.0  # Normalized in this env

SYSTEM_PROMPT = textwrap.dedent(
    """
    You are an AI Traffic Manager controlling a 4-way intersection.
    Your goal is to maximize vehicle throughput and minimize waiting times.
    
    CRITICAL PENALTY: 
    If a vehicle waits more than 120s, you receive a massive -0.5 penalty (Starvation). You MUST avoid this.
    
    Phases:
    - 0: North-South Green (East-West Red)
    - 1: East-West Green (North-South Red)
    
    Decision Process:
    1. Analyze the Lane Waiting Counts. 
    2. Check for ambulances (Priority 1).
    3. Check for starvation risks (Check "Status Report" for wait times if provided).
    4. Provide your reasoning briefly.
    5. Final Decision MUST be in the format: PHASE=N
    
    Example:
    "I see 10 cars on North lane but an ambulance is on East lane. To avoid priority violation, I will switch. PHASE=1"
    """
).strip()

def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    error_val = error if error else "null"
    done_val = str(done).lower()
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )

def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}", flush=True)

def build_user_prompt(obs: TrafficObservation) -> str:
    counts = obs.lane_waiting_counts
    ambulance = "YES" if obs.ambulance_detected else "NO"
    return textwrap.dedent(
        f"""
        Intersection State:
        - Lane Waiting Counts: North={counts[0]}, South={counts[1]}, East={counts[2]}, West={counts[3]}
        - Ambulance Detected: {ambulance}
        - Status Report: {obs.status_report}
        
        Next Decision (PHASE=0 or PHASE=1)?
        """
    ).strip()

def parse_action(text: str) -> TrafficAction:
    """Parse LLM output into TrafficAction."""
    match = re.search(r'PHASE=(\d)', text.upper())
    phase = int(match.group(1)) if match else 0
    return TrafficAction(phase=phase)

async def run_task(client: OpenAI, task_name: str) -> float:
    """Run a single evaluation task (easy, medium, or hard)."""
    
    # Connection logic (using dynamic port detection)
    port = os.getenv("PORT") or os.getenv("APP_PORT") or "8000"
    base_url = os.getenv("ENVIRONMENT_URL") or f"http://localhost:{port}"
    
    # 1. Set the task difficulty via HTTP endpoint
    try:
        async with httpx.AsyncClient() as http_client:
            await http_client.post(f"{base_url}/reset/{task_name}", timeout=5.0)
    except Exception as e:
        print(f"[DEBUG] Failed to set task via endpoint: {e}", flush=True)

    log_start(task=task_name, env=BENCHMARK, model=MODEL_NAME)

    rewards: List[float] = []
    steps_taken = 0
    final_score = 0.0
    success = False

    async with TrafficEnv(base_url=base_url) as env:
        try:
            result = await env.reset()
            obs = result.observation

            for step in range(1, MAX_STEPS + 1):
                if result.done:
                    break

                user_prompt = build_user_prompt(obs)
                
                try:
                    completion = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=[
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=TEMPERATURE,
                        max_tokens=MAX_TOKENS,
                        stream=False,
                    )
                    raw_text = (completion.choices[0].message.content or "").strip()
                    # Clean up response
                    raw_text = raw_text.split("\n")[0].strip().strip("`").strip()
                except Exception as exc:
                    print(f"[DEBUG] Model failed: {exc}", flush=True)
                    raw_text = "PHASE=0"

                action = parse_action(raw_text)
                
                result = await env.step(action)
                obs = result.observation
                reward = round(result.reward or 0.0, 2)
                done = result.done

                rewards.append(reward)
                steps_taken = step
                
                log_step(step=step, action=f"phase={action.phase}", reward=reward, done=done, error=None)

                if done:
                    break

            # Final Score Logic (Simple average of normalized rewards for this env)
            final_score = sum(rewards) / len(rewards) if rewards else 0.0
            success = final_score >= SUCCESS_SCORE_THRESHOLD

        except Exception as e:
            print(f"[DEBUG] Task execution error: {e}", flush=True)

    log_end(success=success, steps=steps_taken, score=final_score, rewards=rewards)
    return final_score

async def main() -> None:
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    tasks = ["easy", "medium", "hard"]
    scores = {}

    for task_name in tasks:
        scores[task_name] = await run_task(client, task_name)
        print(flush=True)

    print("\n--- Final Evaluation Scores ---")
    for task, score in scores.items():
        print(f"  {task}: {score:.2%}")

if __name__ == "__main__":
    asyncio.run(main())
