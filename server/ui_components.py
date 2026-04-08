"""
Gradio UI components for the Premium Traffic Management Environment.
"""

import gradio as gr
from typing import List


def render_traffic_map(grid: List[List[int]], ambulance_detected: bool, phase: int) -> str:
    """
    Converts the 10x10 occupancy grid into a high-fidelity SVG dashboard.
    0: Empty road
    1: Vehicle (Blue Glass)
    2: Ambulance (Pulsing Red)
    """
    viewbox_size = 600
    cell_size = viewbox_size // 10
    
    # SVG Style
    style = """
        <style>
            .traffic-dashboard {
                background: linear-gradient(135deg, #0f0f12 0%, #1a1a2e 100%);
                padding: 24px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                display: flex;
                flex-direction: column;
                align-items: center;
                box-shadow: 0 10px 40px rgba(0,0,0,0.6);
                font-family: 'Outfit', sans-serif;
                color: white;
            }
            .svg-map {
                border-radius: 12px;
                overflow: hidden;
                box-shadow: 0 0 30px rgba(74, 158, 255, 0.1);
                background: #111116;
            }
            .road-rect { fill: #2a2a35; }
            .road-line { stroke: rgba(255, 255, 255, 0.3); stroke-dasharray: 10, 10; stroke-width: 2; }
            .car-rect { fill: url(#carGradient); filter: drop-shadow(0 0 5px rgba(74, 158, 255, 0.5)); }
            .ambulance-rect { fill: url(#ambGradient); animation: pulse_red 0.8s infinite; filter: drop-shadow(0 0 8px rgba(255, 74, 74, 0.8)); }
            
            @keyframes pulse_red {
                0% { fill: #ff4a4a; }
                50% { fill: #9e1a1a; }
                100% { fill: #ff4a4a; }
            }
            @keyframes pulse_green {
                0% { opacity: 0.5; }
                50% { opacity: 1; }
                100% { opacity: 0.5; }
            }
        </style>
    """
    
    svg = f"""
    <svg width="{viewbox_size}" height="{viewbox_size}" viewBox="0 0 {viewbox_size} {viewbox_size}" class="svg-map">
        <defs>
            <linearGradient id="carGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#4a9eff;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#2a5eff;stop-opacity:1" />
            </linearGradient>
            <linearGradient id="ambGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#ff4a4a;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#a52a2a;stop-opacity:1" />
            </linearGradient>
        </defs>
        
        <!-- Background/Grass -->
        <rect width="100%" height="100%" fill="#0d0d12" />
        
        <!-- Vertical Roads (N-S) centered at Cols 4 & 5 -->
        <rect x="{4*cell_size}" y="0" width="{2*cell_size}" height="{viewbox_size}" class="road-rect" />
        <line x1="{5*cell_size}" y1="0" x2="{5*cell_size}" y2="{viewbox_size}" class="road-line" />
        
        <!-- Horizontal Roads (E-W) centered at Rows 4 & 5 -->
        <rect x="0" y="{4*cell_size}" width="{viewbox_size}" height="{2*cell_size}" class="road-rect" />
        <line x1="0" y1="{5*cell_size}" x2="{viewbox_size}" y2="{5*cell_size}" class="road-line" />

        <!-- Lane Marking Arrows (Directional pointers for "Proper Lanes") -->
        <text x="{4.2*cell_size}" y="{0.5*cell_size}" fill="rgba(255,255,255,0.2)" font-size="20">↓</text>
        <text x="{5.2*cell_size}" y="{9.5*cell_size}" fill="rgba(255,255,255,0.2)" font-size="20">↑</text>
        <text x="{0.5*cell_size}" y="{4.7*cell_size}" fill="rgba(255,255,255,0.2)" font-size="20">→</text>
        <text x="{9.5*cell_size}" y="{5.7*cell_size}" fill="rgba(255,255,255,0.2)" font-size="20">←</text>

        <!-- Phase Lights -->
        <!-- North-South Lights (Active during Phase 0) -->
        <circle cx="{4 * cell_size - 15}" cy="{4 * cell_size - 15}" r="10" fill="{'#4aff4a' if phase == 0 else '#ff4a4a'}" filter="drop-shadow(0 0 5px {'#4aff4a' if phase == 0 else '#ff4a4a'})" />
        
        <!-- East-West Lights (Active during Phase 1) -->
        <circle cx="{6 * cell_size + 15}" cy="{4 * cell_size - 15}" r="10" fill="{'#4aff4a' if phase == 1 else '#ff4a4a'}" filter="drop-shadow(0 0 5px {'#4aff4a' if phase == 1 else '#ff4a4a'})" />
    """
    
    # Render Vehicles
    for r in range(10):
        for c in range(10):
            val = grid[r][c]
            if val > 0:
                # Align vehicles centrally within the new lanes
                x = c * cell_size + 15
                y = r * cell_size + 15
                w = cell_size - 30
                h = cell_size - 30
                cls = "ambulance-rect" if val == 2 else "car-rect"
                svg += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="{cls}" />'
                
    svg += "</svg>"
    
    html = f"""
    {style}
    <div class="traffic-dashboard">
        <div style="width: 100%; display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
            <h2 style="color: #4a9eff; margin: 0; font-size: 24px;">TRAFFIC CONTROL CENTER</h2>
            <div style="background: rgba(74, 255, 74, 0.1); color: #4aff4a; padding: 4px 12px; border-radius: 20px; font-size: 14px; border: 1px solid rgba(74, 255, 74, 0.3);">
                <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #4aff4a; margin-right: 8px; animation: pulse_green 2s infinite;"></span> LIVE TELEMETRY
            </div>
        </div>
        {svg}
    </div>
    """
    return html


def create_custom_interface(env, action_cls, observation_cls):
    """
    Creates a premium Gradio Blocks interface.
    """
    with gr.Blocks(theme=gr.themes.Default(primary_hue="blue", neutral_hue="slate"), css=".gradio-container { background-color: #0d0d12; color: white; }") as ui:
        with gr.Row():
            with gr.Column(scale=3):
                # The visual map
                map_display = gr.HTML()
                
            with gr.Column(scale=1):
                gr.Markdown("### 🛠️ Manual Override")
                phase_0_btn = gr.Button("North-South Green", variant="primary")
                phase_1_btn = gr.Button("East-West Green", variant="primary")
                reset_btn = gr.Button("Emergency Reset", variant="secondary")
                
                gr.Markdown("### 📊 System Status")
                reward_metric = gr.Number(label="Traffic Efficiency Score", precision=3)
                starvation_box = gr.Textbox(label="⚠️ Starvation Alarm", interactive=False)
                status_box = gr.Textbox(label="Audit Log", interactive=False)
                
        # Internal log
        def update_ui(obs):
            # Inferred phase logic
            current_phase = 0
            if "Phase: 1" in obs.status_report:
                current_phase = 1
            
            starvation_msg = "Lanes clear"
            if "CRITICAL" in obs.status_report:
                starvation_msg = obs.status_report.split("|")[-1].strip()
            
            return render_traffic_map(obs.occupancy_grid, obs.ambulance_detected, current_phase), obs.reward, starvation_msg, obs.status_report

        def do_reset():
            obs = env.reset()
            # Initial steps
            try:
                from traffic_env.models import TrafficAction
            except:
                from models import TrafficAction
            for _ in range(5):
                obs = env.step(TrafficAction(phase=0, metadata={}))
            return update_ui(obs)

        def do_step(phase):
            try:
                from traffic_env.models import TrafficAction
            except:
                from models import TrafficAction
            obs = env.step(TrafficAction(phase=phase, metadata={}))
            return update_ui(obs)

        reset_btn.click(do_reset, outputs=[map_display, reward_metric, starvation_box, status_box])
        phase_0_btn.click(lambda: do_step(0), outputs=[map_display, reward_metric, starvation_box, status_box])
        phase_1_btn.click(lambda: do_step(1), outputs=[map_display, reward_metric, starvation_box, status_box])
        
        ui.load(do_reset, outputs=[map_display, reward_metric, starvation_box, status_box])

    return ui
