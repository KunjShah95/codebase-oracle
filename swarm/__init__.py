"""Codebase Swarm - Multi-agent codebase analysis system."""

from swarm.orchestrator import SwarmOrchestrator
from swarm.models import Agent, Task, AgentMessage
from swarm.config import SwarmConfig, config
from swarm.tools.github_scanner import GitHubScanner

__version__ = "0.1.0"
__all__ = ["SwarmOrchestrator", "Agent", "Task", "AgentMessage", "SwarmConfig", "config", "GitHubScanner"]
