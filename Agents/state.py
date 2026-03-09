from typing import Annotated, Sequence, TypedDict, Dict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class ResourceData(TypedDict):
    energy: float

class TileData(TypedDict):
    name: str
    type: str

class WorldState(TypedDict):
    tiles: Dict[str, TileData]
    resources: ResourceData
    production_rate: float
    is_running: bool

class AgentState(TypedDict):
    # The history of what agents said
    messages: Annotated[Sequence[AnyMessage], add_messages]
    # The current "Truth" about the simulation world
    world: WorldState
