import streamlit as st
import os
import glob
import re
from langgraph.graph import StateGraph, END
from Agents.state import AgentState
from Agents.factory import load_agent_from_adl

# Page Config
st.set_page_config(page_title="Xeno AI Village", layout="wide")

st.title("🏡 Xeno AI Village Dashboard")
st.markdown("A real-time simulation of autonomous agents in the Xeno world.")

# --- 1. Graph Initialization ---
@st.cache_resource
def init_graph():
    workflow = StateGraph(AgentState)
    profile_path = "Agents/profiles/*.yaml"
    agent_names = []
    
    for file_path in glob.glob(profile_path):
        agent_node = load_agent_from_adl(file_path)
        name = os.path.basename(file_path).replace(".yaml", "").capitalize()
        workflow.add_node(name, agent_node)
        agent_names.append(name)
    
    # Simple Sequential Flow for Demo
    workflow.set_entry_point("Omenuse")
    workflow.add_edge("Omenuse", "Lexa")
    workflow.add_edge("Lexa", "Bomeno")
    workflow.add_edge("Bomeno", "Rona")
    workflow.add_edge("Rona", "Nolan")
    workflow.add_edge("Nolan", END)
    
    return workflow.compile(), agent_names

app, agent_list = init_graph()

# --- 2. Session State for Messages ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "world_data" not in st.session_state:
    st.session_state.world_data = {
        "tiles": {"5,5": {"name": "fountain", "type": "static"}},
        "resources": {"energy": 100.0},
        "production_rate": 1.2,
        "is_running": True
    }

# --- 3. Sidebar: World Status ---
with st.sidebar:
    st.header("🌍 World Status")
    st.metric("⚡ Energy", f"{st.session_state.world_data['resources']['energy']:.1f}")
    st.metric("📈 Production", f"{st.session_state.world_data['production_rate']}x")
    
    st.subheader("🏗️ Infrastructure")
    for pos, tile in st.session_state.world_data['tiles'].items():
        st.write(f"📍 {pos}: {tile['name']} ({tile['type']})")
    
    st.divider()
    if st.button("🔄 Restart Simulation", type="primary"):
        st.session_state.messages = []
        st.rerun()

# --- 4. Main Chat Interface ---
chat_container = st.container()

def extract_and_clean(content):
    """Separates thought process from final answer for the UI."""
    thought = ""
    clean_text = content
    if "</think>" in content:
        parts = content.split("</think>")
        thought = parts[0].replace("<think>", "").strip()
        clean_text = parts[-1].strip()
    return thought, clean_text

# Display existing messages
for msg in st.session_state.messages:
    with chat_container.chat_message(msg["role"]):
        st.write(f"**{msg['name']}**")
        st.write(msg["content"])
        if msg.get("thought"):
            with st.expander("💭 View Thinking Process"):
                st.info(msg["thought"])

# --- 5. Run Simulation ---
if st.button("🚀 Start Next Round"):
    # If this is the FIRST round, add a starting prompt.
    # If there is already history, use that history.
    if not st.session_state.messages:
        current_messages = [{"role": "user", "content": "The village bell rings. It's time for the morning assembly."}]
    else:
        # We pass the full history to the agents
        # LangGraph expects BaseMessage objects or dicts
        current_messages = st.session_state.messages
    
    initial_state = {
        "messages": current_messages,
        "world": st.session_state.world_data
    }
    
    with st.spinner("Agents are thinking..."):
        # We run the whole round
        # The agents will now see everything said in previous rounds
        for event in app.stream(initial_state):
            for node_name, data in event.items():
                if "messages" in data:
                    raw_content = data["messages"][-1].content
                    thought, clean_text = extract_and_clean(raw_content)
                    
                    new_msg = {
                        "role": "assistant",
                        "name": node_name,
                        "content": clean_text,
                        "thought": thought
                    }
                    st.session_state.messages.append(new_msg)
                    
                    # Real-time update in UI
                    with chat_container.chat_message("assistant"):
                        st.write(f"**{node_name}**")
                        st.write(clean_text)
                        if thought:
                            with st.expander("💭 View Thinking Process"):
                                st.info(thought)
    st.success("Round Complete! The agents have updated their plans.")
