"""
Core orchestrator for managing multi-agent task delegation and workflow execution.
"""

import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import logging

from .xmp_packet import (
    XMPPacket,
    PacketType,
    AgentRegistration,
    AgentCapability,
    TaskRequest
)
from .http_client import HTTPWorkflowClient

logger = logging.getLogger(__name__)


@dataclass
class TaskExecution:
    """Track the execution of a task."""
    task_id: str
    request: TaskRequest
    assigned_agent: str
    status: str = "pending"  # pending, in_progress, completed, failed
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class MultiAgentOrchestrator:
    """
    Central orchestrator for managing multiple AI agents and delegating tasks.

    This orchestrator acts as a hub for:
    - Registering and managing external AI agents
    - Routing tasks to appropriate agents based on capabilities
    - Managing workflow execution across multiple agents
    - Aggregating and returning results
    """

    def __init__(self):
        self.agents: Dict[str, AgentRegistration] = {}
        self.tasks: Dict[str, TaskExecution] = {}
        self.http_client = HTTPWorkflowClient()
        logger.info("Multi-Agent Orchestrator initialized")

    def register_agent(self, registration: AgentRegistration) -> bool:
        """
        Register a new agent with the orchestrator.

        Args:
            registration: Agent registration information

        Returns:
            True if successful, False otherwise
        """
        try:
            self.agents[registration.agent_id] = registration
            logger.info(f"Registered agent: {registration.agent_name} ({registration.agent_id})")
            logger.info(f"  Capabilities: {[cap.value for cap in registration.capabilities]}")
            logger.info(f"  Endpoint: {registration.endpoint}")
            return True
        except Exception as e:
            logger.error(f"Failed to register agent {registration.agent_id}: {e}")
            return False

    def unregister_agent(self, agent_id: str) -> bool:
        """Unregister an agent from the orchestrator."""
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Unregistered agent: {agent_id}")
            return True
        return False

    def find_capable_agents(self, required_capabilities: List[AgentCapability]) -> List[AgentRegistration]:
        """
        Find all agents that have the required capabilities.

        Args:
            required_capabilities: List of required capabilities

        Returns:
            List of agents that match the requirements
        """
        capable_agents = []
        for agent in self.agents.values():
            if all(cap in agent.capabilities for cap in required_capabilities):
                capable_agents.append(agent)
        return capable_agents

    def select_agent(self, required_capabilities: List[AgentCapability]) -> Optional[AgentRegistration]:
        """
        Select the best agent for a task based on capabilities and availability.

        Args:
            required_capabilities: Required capabilities for the task

        Returns:
            Selected agent or None if no suitable agent found
        """
        capable_agents = self.find_capable_agents(required_capabilities)

        if not capable_agents:
            logger.warning(f"No agents found with capabilities: {required_capabilities}")
            return None

        # Simple selection: return first capable agent
        # In a production system, this would consider:
        # - Current load (max_concurrent_tasks)
        # - Performance metrics
        # - Cost optimization
        # - Geographic location
        selected = capable_agents[0]
        logger.info(f"Selected agent {selected.agent_name} for task")
        return selected

    async def delegate_task(self, task_request: TaskRequest) -> str:
        """
        Delegate a task to an appropriate agent.

        Args:
            task_request: The task to delegate

        Returns:
            Task ID for tracking

        Raises:
            ValueError: If no suitable agent is found
        """
        # Select an agent
        agent = self.select_agent(task_request.required_capabilities)
        if not agent:
            raise ValueError(
                f"No agent available with required capabilities: "
                f"{[cap.value for cap in task_request.required_capabilities]}"
            )

        # Create task execution record
        task_id = f"task_{datetime.utcnow().timestamp()}"
        execution = TaskExecution(
            task_id=task_id,
            request=task_request,
            assigned_agent=agent.agent_id
        )
        self.tasks[task_id] = execution

        # Create XMP packet
        packet = XMPPacket(
            packet_type=PacketType.TASK_DELEGATION,
            source_agent="orchestrator",
            target_agent=agent.agent_id,
            task_id=task_id,
            payload={
                "task_description": task_request.task_description,
                "input_data": task_request.input_data,
                "priority": task_request.priority,
                "timeout_seconds": task_request.timeout_seconds or agent.timeout_seconds
            },
            metadata=task_request.metadata
        )

        # Send task asynchronously
        asyncio.create_task(self._execute_task(agent, packet, execution))

        logger.info(f"Delegated task {task_id} to {agent.agent_name}")
        return task_id

    async def _execute_task(self,
                           agent: AgentRegistration,
                           packet: XMPPacket,
                           execution: TaskExecution) -> None:
        """
        Execute a task on an agent (internal method).

        Args:
            agent: The agent to execute on
            packet: The XMP packet to send
            execution: The execution record to update
        """
        execution.status = "in_progress"
        execution.started_at = datetime.utcnow().isoformat()

        try:
            # Send HTTP request to agent
            response = await self.http_client.send_packet(
                agent.endpoint,
                packet,
                api_key=agent.api_key,
                timeout=execution.request.timeout_seconds or agent.timeout_seconds
            )

            # Update execution record
            execution.status = "completed"
            execution.completed_at = datetime.utcnow().isoformat()
            execution.result = response.payload

            logger.info(f"Task {execution.task_id} completed successfully")

        except Exception as e:
            execution.status = "failed"
            execution.completed_at = datetime.utcnow().isoformat()
            execution.error = str(e)
            logger.error(f"Task {execution.task_id} failed: {e}")

    async def get_task_status(self, task_id: str) -> Optional[TaskExecution]:
        """
        Get the status of a task.

        Args:
            task_id: The task ID to check

        Returns:
            TaskExecution object or None if not found
        """
        return self.tasks.get(task_id)

    async def wait_for_task(self, task_id: str, poll_interval: float = 0.5) -> TaskExecution:
        """
        Wait for a task to complete.

        Args:
            task_id: The task ID to wait for
            poll_interval: How often to check status (seconds)

        Returns:
            Completed TaskExecution

        Raises:
            ValueError: If task not found
        """
        if task_id not in self.tasks:
            raise ValueError(f"Task {task_id} not found")

        while True:
            execution = self.tasks[task_id]
            if execution.status in ["completed", "failed"]:
                return execution
            await asyncio.sleep(poll_interval)

    def get_registered_agents(self) -> List[Dict[str, Any]]:
        """Get list of all registered agents."""
        return [agent.to_dict() for agent in self.agents.values()]

    def get_agent_capabilities_summary(self) -> Dict[str, List[str]]:
        """Get a summary of which agents have which capabilities."""
        summary = {}
        for cap in AgentCapability:
            summary[cap.value] = [
                agent.agent_name
                for agent in self.agents.values()
                if cap in agent.capabilities
            ]
        return summary
