"""
XMP (eXtensible Message Protocol) packet structure for agent communication.

This module defines the proprietary packet structure used for reliable
communication between the orchestrator and external AI agents.
"""

from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
import json
import uuid


class PacketType(Enum):
    """Types of XMP packets."""
    TASK_DELEGATION = "task_delegation"
    TASK_RESULT = "task_result"
    STATUS_UPDATE = "status_update"
    ERROR = "error"
    HEARTBEAT = "heartbeat"


class AgentCapability(Enum):
    """Capabilities that agents can advertise."""
    TEXT_GENERATION = "text_generation"
    CODE_GENERATION = "code_generation"
    IMAGE_ANALYSIS = "image_analysis"
    DATA_ANALYSIS = "data_analysis"
    WEB_SEARCH = "web_search"
    TRANSLATION = "translation"
    SUMMARIZATION = "summarization"


@dataclass
class XMPPacket:
    """
    XMP packet structure for agent communication.

    This structure ensures reliable, versioned communication with
    metadata tracking and error handling.
    """
    packet_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    packet_type: PacketType = PacketType.TASK_DELEGATION
    version: str = "1.0"
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    # Routing information
    source_agent: str = "orchestrator"
    target_agent: Optional[str] = None

    # Task information
    task_id: Optional[str] = None
    parent_task_id: Optional[str] = None

    # Payload
    payload: Dict[str, Any] = field(default_factory=dict)

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Error tracking
    error: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None

    def to_json(self) -> str:
        """Serialize packet to JSON."""
        data = asdict(self)
        # Convert enum to string
        data['packet_type'] = self.packet_type.value
        return json.dumps(data, indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'XMPPacket':
        """Deserialize packet from JSON."""
        data = json.loads(json_str)
        # Convert string back to enum
        if 'packet_type' in data:
            data['packet_type'] = PacketType(data['packet_type'])
        return cls(**data)

    def create_response(self,
                       packet_type: PacketType,
                       payload: Dict[str, Any],
                       error: Optional[str] = None) -> 'XMPPacket':
        """Create a response packet maintaining the conversation context."""
        return XMPPacket(
            packet_type=packet_type,
            version=self.version,
            source_agent=self.target_agent or "unknown",
            target_agent=self.source_agent,
            task_id=self.task_id,
            parent_task_id=self.packet_id,
            payload=payload,
            error=error
        )


@dataclass
class AgentRegistration:
    """Registration information for an agent."""
    agent_id: str
    agent_name: str
    capabilities: List[AgentCapability]
    endpoint: str
    api_key: Optional[str] = None
    max_concurrent_tasks: int = 5
    timeout_seconds: int = 300
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['capabilities'] = [cap.value for cap in self.capabilities]
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentRegistration':
        """Create from dictionary."""
        if 'capabilities' in data:
            data['capabilities'] = [AgentCapability(cap) for cap in data['capabilities']]
        return cls(**data)


@dataclass
class TaskRequest:
    """A task request to be sent to an agent."""
    task_description: str
    required_capabilities: List[AgentCapability]
    input_data: Dict[str, Any] = field(default_factory=dict)
    priority: int = 5  # 1-10, 10 being highest
    timeout_seconds: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
