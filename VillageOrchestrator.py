import os
import glob
from typing import List, Union
from langgraph.graph import StateGraph, END
from Agents.state import AgentState
from Agents.factory import load_agent_from_adl

# 1. Initialize the StateGraph with our shared AgentState
workflow = StateGraph(AgentState)

# 2. Automatically load all 5 agents from their ADL profiles in the directory
profile_path = "Agents/profiles/*.yaml"
agent_names = []

print("--- Initializing Village Agents ---")
for file_path in glob.glob(profile_path):
    agent_node = load_agent_from_adl(file_path)
    # capitalize the filename to get the name (e.g. omenuse -> Omenuse)
    name = os.path.basename(file_path).replace(".yaml", "").capitalize()
    
    # Add each agent as a node
    workflow.add_node(name, agent_node)
    agent_names.append(name)
    print(f"Added Agent Node: {name}")

# 3. Define the "Broadcast" Logic
# In a true parallel system, we want everyone to see the start of the conversation.
# We'll create a "Router" to manage the cycles of the village.

def village_router(state: AgentState):
    """
    This function decides what happens after a round of messages.
    For now, it will just check if we should continue the conversation.
    """
    messages = state.get("messages", [])
    if len(messages) > 1:  # Let's cap the conversation for now to prevent infinite loops
        return END
    return "Omenuse" # Defaulting back to the Mayor to lead the next turn

# 4. Connect the Nodes (The Topology)
# For independent NPCs, we want a structure where they can all respond.
# For Step 2, let's use a "Round Robin" or "Mayor-Led" flow which is easier to debug:
# START -> Omenuse -> [Others] -> Router -> Omenuse (Loop)

workflow.set_entry_point("Omenuse")

# After the Mayor speaks, others can respond (Sequential for now, easy to observe)
workflow.add_edge("Omenuse", "Lexa")
workflow.add_edge("Lexa", "Bomeno")
workflow.add_edge("Bomeno", "Rona")
workflow.add_edge("Rona", "Nolan")
workflow.add_edge("Nolan", "Omenuse") # Loop back to the Mayor

# 5. Compile the Graph
app = workflow.compile()

print("\n--- Village Graph Compiled ---")
print("Topology: Omenuse -> Lexa -> Bomeno -> Rona -> Nolan -> (Loop)")

if __name__ == "__main__":
    # Small test run
    print("\nStarting Village Simulation...")
    
    # Initial state
    initial_state = {
        "messages": [{"role": "user", "content": "The sun rises over the village. A new day begins."}],
        "world": {
            "tiles": {},
            "resources": {"energy": 100},
            "production_rate": 1.0,
            "is_running": True
        }
    }
    
    # Run the graph
    # We use stream to see the agents talking in real-time
    for output in app.stream(initial_state):
        # output is a dict where keys are node names and values are the return of the node
        for node_name, data in output.items():
            if "messages" in data:
                last_msg = data["messages"][-1]
                print(f"\n[{node_name}]: {last_msg.content}")
                print("-" * 30)
