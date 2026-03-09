import yaml
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from Agents.state import AgentState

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

    # Build the system prompt using ADL fields
    system_message = f"""You are {name}, the {role} of the village ({gender}).
    
    PERSONALITY: {personality}
    SKILLS: {", ".join(skills)}
    OBJECTIVES: {", ".join(objectives)}
    
    INSTRUCTIONS:
    1. Always stay in character as the {role}.
    2. Use the conversation history ('messages') to coordinate with other agents.
    3. Refer to the 'world' state for facts about energy and infrastructure.
    4. You are part of a parallel community; respond naturally to others.
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        MessagesPlaceholder(variable_name="messages"),
    ])

    agent_chain = prompt | llm

    def agent_node(state: AgentState):
        response = agent_chain.invoke(state)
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
