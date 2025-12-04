from pydantic import BaseModel,Field
from typing import List, Optional,Dict,Any
from enum import Enum

class MessageType(str, Enum):
    REQUEST = "request"
    RESPONSE = "response"
    CLARIFICATION = "clarification"
    
class AgentMessage(BaseModel):
    from_agent: str
    to_agent: str
    message_type: MessageType
    content: Dict[str, Any]
    priority: int = Field(ge=1, le=5)

class Agent(BaseModel):
    name: str
    role: str
    tools: List[str]
    expertise: List[str]

class Task(BaseModel):
    description: str
    target: str
    context: Dict[str, Any] = Field(default_factory=dict)


