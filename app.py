import os
import json
from flask import Flask, render_template_string, request
from google import genai
from google.genai import types

app = Flask(__name__)
client = genai.Client()

# Define real tools / functions that our agent can autonomously invoke
def calculate_assembly_majority(total_seats: int, vacant_seats: int = 0) -> str:
    """Calculates the absolute majority threshold required to form a government in a legislative assembly."""
    effective_house = total_seats - vacant_seats
    majority = (effective_house // 2) + 1
    return json.dumps({
        "total_seats": total_seats,
        "vacant_seats": vacant_seats,
        "effective_house": effective_house,
        "absolute_majority_required": majority
    })

def analyze_voter_turnout(registered_voters_crores: float, turnout_percentage: float) -> str:
    """Computes actual votes polled based on registration figures and turnout percentages."""
    votes_polled_crores = (registered_voters_crores * turnout_percentage) / 100
    return json.dumps({
        "registered_voters_crores": registered_voters_crores,
        "turnout_percentage": turnout_percentage,
        "total_votes_polled_crores": round(votes_polled_crores, 3)
    })

@app.route("/", methods=["GET", "POST"])
def home():
    agent_output = "Heavy-duty agentic pipeline initialized. Awaiting system command or computational query..."
    tool_trace = "No tool executions recorded yet."
    user_query = ""

    if request.method == "POST":
        user_query = request.form.get("query")
        if user_query:
            # Configure the Gemini model with access to our custom Python tools (Function Calling)
            config = types.GenerateContentConfig(
                tools=[calculate_assembly_majority, analyze_voter_turnout],
                temperature=0.2,
                system_instruction="You are an advanced Autonomous Legislative & Electoral Intelligence Agent. You have access to specialized calculation tools. When a user asks about seat majorities, thresholds, or turnout statistics, you MUST execute the appropriate tool to compute precise mathematical data before providing your final professional briefing."
            )

            # Execute model call with automatic function calling enabled via chat or generate_content
            chat = client.chats.create(model="gemini-3.5-flash", config=config)
            response = chat.send_message(user_query)
            
            agent_output = response.text
            
            # Capture tool execution history if available in the response metadata
            if response.function_calls:
                tool_trace = json.dumps([fc.model_dump() for fc in response.function_calls], indent=2)
            else:
                tool_trace = "Agent resolved query via direct analytical reasoning model."

    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>CivicPulse Enterprise - Autonomous Agent Core</title>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
            body { background: #030712; color: #f3f4f6; display: flex; height: 100vh; overflow: hidden; }
            
            .sidebar { width: 340px; background: #0b0f19; border-right: 1px solid #1f2937; padding: 24px; display: flex; flex-direction: column; gap: 20px; }
            .sidebar h1 { font-size: 1.1rem; color: #38bdf8; display: flex; align-items: center; gap: 10px; font-weight: 700; }
            .telemetry-box { background: #111827; padding: 16px; border-radius: 8px; border: 1px solid #1f2937; font-size: 0.85rem; }
            .telemetry-box h4 { color: #38bdf8; margin-bottom: 8px; }
            pre { background: #030712; padding: 10px; border-radius: 6px; color: #34d399; font-size: 0.75rem; overflow-x: auto; border: 1px solid #1f2937; }
            
            .main { flex: 1; display: flex; flex-direction: column; background: #030712; overflow: hidden; }
            .header { padding: 20px 30px; background: #0b0f19; border-bottom: 1px solid #1f2937; display: flex; justify-content: space-between; align-items: center; }
            .badge { background: #059669; color: white; padding: 6px 14px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; }
            
            .workspace { flex: 1; padding: 25px; display: grid; grid-template-columns: 2fr 1fr; gap: 20px; overflow-y: auto; max-width: 1600px; width: 100%; margin: 0 auto; }
            .panel { background: #0b0f19; border: 1px solid #1f2937; border-radius: 12px; padding: 20px; display: flex; flex-direction: column; gap: 12px; }
            .panel h3 { color: #38bdf8; font-size: 1rem; border-bottom: 1px solid #1f2937; padding-bottom: 10px; }
            .panel-body { font-size: 0.95rem; line-height: 1.6; color: #e5e7eb; white-space: pre-wrap; overflow-y: auto; max-height: 450px; }
            
            .control-dock { padding: 20px 30px; background: #0b0f19; border-top: 1px solid #1f2937; display: flex; justify-content: center; }
            .search-form { max-width: 1400px; width: 100%; display: flex; gap: 12px; }
            input[type="text"] { flex: 1; padding: 14px 20px; background: #030712; border: 1px solid #374151; border-radius: 8px; color: white; font-size: 1rem; outline: none; }
            input[type="text"]:focus { border-color: #38bdf8; }
            button { background: #38bdf8; color: #030712; border: none; padding: 0 32px; border-radius: 8px; font-weight: 700; cursor: pointer; transition: background 0.2s; font-size: 1rem; }
            button:hover { background: #7dd3fc; }
        </style>
    </head>
    <body>
        <div class="sidebar">
            <h1>⚡ Autonomous Core</h1>
            <div class="telemetry-box">
                <h4>Tool Execution Engine</h4>
                <p>Equipped with live Python execution tools for mathematical assembly calculations and turnout analytics.</p>
            </div>
            <div class="telemetry-box">
                <h4>Live Tool Trace Log</h4>
                <pre>{{ tool_trace }}</pre>
            </div>
            <div style="margin-top: auto; color: #6b7280; font-size: 0.75rem;">
                System Architecture: Function-Calling Agentic Loop
            </div>
        </div>
        
        <div class="main">
            <div class="header">
                <h2>Autonomous Execution & Intelligence Dashboard</h2>
                <span class="badge">Tool-Use Enabled</span>
            </div>
            
            <div class="workspace">
                <div class="panel" style="grid-column: span 2;">
                    <h3>🤖 Agent Synthesis & Computational Output</h3>
                    <div class="panel-body">{{ agent_output | safe }}</div>
                </div>
            </div>
            
            <div class="control-dock">
                <form class="search-form" method="POST">
                    <input type="text" name="query" placeholder="Test agent tool execution (e.g., 'Calculate the absolute majority required in a 234-seat assembly with 2 vacancies' or 'Compute turnout for 4.88 crore registered voters at 72.5%')..." required autocomplete="off">
                    <button type="submit">Execute Autonomous Loop</button>
                </form>
            </div>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_template, agent_output=agent_output, tool_trace=tool_trace, user_query=user_query)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)