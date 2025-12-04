from abc import ABC,abstractmethod
from typing import Any,Dict,List
from swarm.models import AgentMessage,Task

class BaseAgent(ABC):
    def __init__(self, name: str, role: str, tools: List[str], expertise: List[str]):
        self.name = name
        self.role = role
        self.tools = tools
        self.expertise = expertise
        self.message_history: List[AgentMessage] = []
    
    @abstractmethod
    def execute(self, task: Task, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's primary function"""
        pass
    
    def receive_message(self, message: AgentMessage):
        """Receive a message from another agent"""
        self.message_history.append(message)
    
    def send_message(self, to_agent: str, message_type: str, content: Dict[str, Any], priority: int = 3) -> AgentMessage:
        """Send a message to another agent"""
        message = AgentMessage(
            from_agent=self.name,
            to_agent=to_agent,
            message_type=message_type,
            content=content,
            priority=priority
        )
        return message
    
    def get_tool(self, tool_name: str):
        """Get a tool by name"""
        # This will be implemented in the orchestrator
        pass
    