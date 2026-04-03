"""
Gradio UI components for the Traffic Management Environment.
"""

import gradio as gr
from typing import List


def render_traffic_grid(grid: List[List[int]], ambulance_detected: bool) -> str:
    """
    Converts the 10x10 occupancy grid into a styled HTML table.
    0: Empty road
    1: Vehicle (🚗)
    2: Ambulance (🚑)
    """
    style = """
        <style>
            .traffic-container {
                display: flex;
                flex-direction: column;
                align-items: center;
                background-color: #1a1a1a;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.5);
                font-family: 'Inter', sans-serif;
                color: white;
            }
            .grid-table {
                border-collapse: separate;
                border-spacing: 4px;
                margin-top: 15px;
            }
            .grid-cell {
                width: 35px;
                height: 35px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 20px;
                border-radius: 4px;
                transition: all 0.3s ease;
            }
            .road { background-color: #333333; }
            .empty { background-color: #121212; border: 1px solid #222; }
            .car { background-color: #4a9eff; animation: pulse 2s infinite; }
            .ambulance { background-color: #ff4a4a; animation: pulse 0.5s infinite; }
            
            @keyframes pulse {
                0% { opacity: 0.8; }
                50% { opacity: 1; }
                100% { opacity: 0.8; }
            }
        </style>
    """
    
    html = f"{style}<div class='traffic-container'>"
    if ambulance_detected:
        html += "<h3 style='color: #ff4a4a; margin: 0;'>⚠️ EMERGENCY VEHICLE DETECTED ⚠️</h3>"
    else:
        html += "<h3 style='color: #4a9eff; margin: 0;'>Traffic Management System</h3>"
        
    html += "<table class='grid-table'>"
    
    # Render 10x10 grid — highlighting lanes 0, 2, 4, 6 as roads
    road_rows = {0, 2, 4, 6}
    for r in range(10):
        html += "<tr>"
        for c in range(10):
            val = grid[r][c]
            css_class = "empty"
            content = ""
            
            if val == 1:
                css_class = "car"
                content = "🚗"
            elif val == 2:
                css_class = "ambulance"
                content = "🚑"
            elif r in road_rows:
                css_class = "road"
            
            html += f"<td class='grid-cell {css_class}'>{content}</td>"
        html += "</tr>"
        
    html += "</table></div>"
    return html


def create_custom_interface(env, action_cls, observation_cls):
    """
    Creates a full Gradio Blocks interface for manual testing.
    """
    with gr.Blocks(theme=gr.themes.Soft(primary_hue="blue", neutral_hue="slate")) as ui:
        with gr.Row():
            with gr.Column(scale=3):
                grid_display = gr.HTML(label="Intersection Grid")
                status_box = gr.Textbox(label="System Status", interactive=False)
                
            with gr.Column(scale=1):
                gr.Markdown("### Traffic Controls")
                phase_btn_0 = gr.Button("North-South Green (Phase 0)", variant="primary")
                phase_btn_1 = gr.Button("East-West Green (Phase 1)", variant="primary")
                reset_btn = gr.Button("Reset Environment", variant="secondary")
                
                gr.Markdown("### Rewards")
                reward_display = gr.Number(label="Current Reward", precision=3)
                done_display = gr.Checkbox(label="Episode Done", interactive=False)

        # Logic
        def do_reset():
            obs = env.reset()
            # Perform 3 initial steps to populate the intersection for the UI
            try:
                from traffic_env.models import TrafficAction
            except ImportError:
                from models import TrafficAction
            for _ in range(3):
                obs = env.step(TrafficAction(phase=0, metadata={}))
            return render_traffic_grid(obs.occupancy_grid, obs.ambulance_detected), obs.status_report, obs.reward, obs.done

        def do_step(phase):
            try:
                from traffic_env.models import TrafficAction
            except ImportError:
                from models import TrafficAction
            obs = env.step(TrafficAction(phase=phase, metadata={}))
            return render_traffic_grid(obs.occupancy_grid, obs.ambulance_detected), obs.status_report, obs.reward, obs.done

        reset_btn.click(do_reset, outputs=[grid_display, status_box, reward_display, done_display])
        phase_btn_0.click(lambda: do_step(0), outputs=[grid_display, status_box, reward_display, done_display])
        phase_btn_1.click(lambda: do_step(1), outputs=[grid_display, status_box, reward_display, done_display])
        
        # Initial load
        ui.load(do_reset, outputs=[grid_display, status_box, reward_display, done_display])

    return ui
