import yaml
import re
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from Agents.state import AgentState

def clean_thinking_process(text: str) -> str:
    """
    Removes the thinking process from models that use <think> or </think> tags.
    It strips everything up to and including the closing </think> tag.
    """
    # 1. Remove everything between <think> and </think> inclusive
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

    # 2. If the model only provided </think> (meaning the start was implicit)
    # we strip everything before the tag.
    if "</think>" in text:
        text = text.split("</think>")[-1]

    return text.strip()

def create_agent(name: str, role: str, gender: str, personality: str, skills: list, objectives: list):
    """
    Creates a LangGraph node function for a specific agent.
    """
    # Initialize the vLLM model
    llm = ChatOpenAI(
        base_url="http://localhost:8074/v1",
        api_key="not-needed",
        model="Qwen/Qwen3-4B-Thinking-2507",
        temperature=0.7,
        max_tokens=4096
    )

    # Build a much stricter system prompt to prevent identity confusion
    system_message = f"""### YOUR IDENTITY
    You are {name}, the {role} of the village ({gender}). 

    ### YOUR PERSONALITY
    {personality}

    ### YOUR SPECIFIC DUTIES & SKILLS
    - YOUR ROLE: {role}
    - YOUR SKILLS: {", ".join(skills)}
    - YOUR GOALS: {", ".join(objectives)}

    ### IMPORTANT CONSTRAINTS:
    1. NEVER repeat what another agent has already said. If someone already gave an opening speech, DO NOT give another one.
    2. Respond naturally to the conversation. If someone asked you a question, answer it. If there is a problem in your area (e.g., {role}-related), address it.
    3. DO NOT pretend to be another agent. You are {name}.
    4. DO NOT assign tasks to other agents unless you are the Mayor (Omenuse).
    5. Keep your responses concise and focused on your unique perspective as a {role}.

    ### CURRENT WORLD CONTEXT:
    Refer to the 'world' state for facts, but interpret them through your lens as a {role}.
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        MessagesPlaceholder(variable_name="messages"),
    ])

    agent_chain = prompt | llm

    def agent_node(state: AgentState):
        response = agent_chain.invoke(state)

        # Apply the cleaner to the content
        response.content = clean_thinking_process(response.content)

        response.name = name
        return {"messages": [response]}

    return agent_node


def load_agent_from_adl(file_path: str):
    """
    Loads an agent profile from a YAML ADL file and creates the agent node.
    """
    with open(file_path, 'r') as f:
        config = yaml.safe_load(f)
    
    metadata = config.get('metadata', {})
    spec = config.get('spec', {})
    persona = spec.get('persona', {})
    capabilities = spec.get('capabilities', {})
    
    return create_agent(
        name=metadata.get('name'),
        role=metadata.get('role'),
        gender=metadata.get('gender'),
        personality=persona.get('personality'),
        skills=capabilities.get('skills', []),
        objectives=persona.get('objectives', [])
    )
