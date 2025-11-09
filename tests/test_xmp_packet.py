"""Tests for XMP packet structure."""

import pytest
from src.xmp_packet import (
    XMPPacket,
    PacketType,
    AgentCapability,
    AgentRegistration,
    TaskRequest
)


def test_packet_creation():
    """Test creating an XMP packet."""
    packet = XMPPacket(
        packet_type=PacketType.TASK_DELEGATION,
        source_agent="orchestrator",
        target_agent="test-agent",
        payload={"test": "data"}
    )

    assert packet.packet_type == PacketType.TASK_DELEGATION
    assert packet.source_agent == "orchestrator"
    assert packet.target_agent == "test-agent"
    assert packet.payload == {"test": "data"}
    assert packet.packet_id is not None


def test_packet_serialization():
    """Test packet serialization to JSON."""
    packet = XMPPacket(
        packet_type=PacketType.TASK_RESULT,
        payload={"result": "success"}
    )

    json_str = packet.to_json()
    assert isinstance(json_str, str)
    assert "task_result" in json_str
    assert "success" in json_str


def test_packet_deserialization():
    """Test packet deserialization from JSON."""
    original = XMPPacket(
        packet_type=PacketType.TASK_DELEGATION,
        payload={"test": "data"}
    )

    json_str = original.to_json()
    restored = XMPPacket.from_json(json_str)

    assert restored.packet_type == original.packet_type
    assert restored.payload == original.payload
    assert restored.packet_id == original.packet_id


def test_create_response():
    """Test creating a response packet."""
    request = XMPPacket(
        packet_type=PacketType.TASK_DELEGATION,
        source_agent="orchestrator",
        target_agent="worker",
        task_id="task-123"
    )

    response = request.create_response(
        packet_type=PacketType.TASK_RESULT,
        payload={"result": "done"}
    )

    assert response.packet_type == PacketType.TASK_RESULT
    assert response.source_agent == "worker"
    assert response.target_agent == "orchestrator"
    assert response.task_id == "task-123"
    assert response.parent_task_id == request.packet_id


def test_agent_registration():
    """Test agent registration structure."""
    registration = AgentRegistration(
        agent_id="test-agent",
        agent_name="Test Agent",
        capabilities=[AgentCapability.TEXT_GENERATION],
        endpoint="http://localhost:8000"
    )

    assert registration.agent_id == "test-agent"
    assert AgentCapability.TEXT_GENERATION in registration.capabilities

    # Test serialization
    data = registration.to_dict()
    assert data["agent_id"] == "test-agent"
    assert "text_generation" in data["capabilities"]

    # Test deserialization
    restored = AgentRegistration.from_dict(data)
    assert restored.agent_id == registration.agent_id
    assert restored.capabilities == registration.capabilities


def test_task_request():
    """Test task request structure."""
    task = TaskRequest(
        task_description="Test task",
        required_capabilities=[AgentCapability.CODE_GENERATION],
        priority=8
    )

    assert task.task_description == "Test task"
    assert AgentCapability.CODE_GENERATION in task.required_capabilities
    assert task.priority == 8
