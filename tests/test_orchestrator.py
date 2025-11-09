"""Tests for the orchestrator."""

import pytest
from src.orchestrator import MultiAgentOrchestrator
from src.xmp_packet import (
    AgentRegistration,
    AgentCapability,
    TaskRequest
)


@pytest.fixture
def orchestrator():
    """Create an orchestrator instance."""
    return MultiAgentOrchestrator()


@pytest.fixture
def sample_agent():
    """Create a sample agent registration."""
    return AgentRegistration(
        agent_id="test-agent-001",
        agent_name="Test Agent",
        capabilities=[
            AgentCapability.TEXT_GENERATION,
            AgentCapability.CODE_GENERATION
        ],
        endpoint="http://localhost:8000"
    )


def test_orchestrator_initialization(orchestrator):
    """Test orchestrator initializes correctly."""
    assert len(orchestrator.agents) == 0
    assert len(orchestrator.tasks) == 0


def test_register_agent(orchestrator, sample_agent):
    """Test agent registration."""
    result = orchestrator.register_agent(sample_agent)

    assert result is True
    assert len(orchestrator.agents) == 1
    assert "test-agent-001" in orchestrator.agents


def test_unregister_agent(orchestrator, sample_agent):
    """Test agent unregistration."""
    orchestrator.register_agent(sample_agent)
    result = orchestrator.unregister_agent("test-agent-001")

    assert result is True
    assert len(orchestrator.agents) == 0


def test_unregister_nonexistent_agent(orchestrator):
    """Test unregistering an agent that doesn't exist."""
    result = orchestrator.unregister_agent("nonexistent")
    assert result is False


def test_find_capable_agents(orchestrator, sample_agent):
    """Test finding agents by capability."""
    orchestrator.register_agent(sample_agent)

    # Find agents with text generation
    agents = orchestrator.find_capable_agents([AgentCapability.TEXT_GENERATION])
    assert len(agents) == 1
    assert agents[0].agent_id == "test-agent-001"

    # Find agents with code generation
    agents = orchestrator.find_capable_agents([AgentCapability.CODE_GENERATION])
    assert len(agents) == 1

    # Find agents with both capabilities
    agents = orchestrator.find_capable_agents([
        AgentCapability.TEXT_GENERATION,
        AgentCapability.CODE_GENERATION
    ])
    assert len(agents) == 1

    # Find agents with unavailable capability
    agents = orchestrator.find_capable_agents([AgentCapability.IMAGE_ANALYSIS])
    assert len(agents) == 0


def test_select_agent(orchestrator, sample_agent):
    """Test agent selection."""
    orchestrator.register_agent(sample_agent)

    selected = orchestrator.select_agent([AgentCapability.TEXT_GENERATION])
    assert selected is not None
    assert selected.agent_id == "test-agent-001"

    # Test with unavailable capability
    selected = orchestrator.select_agent([AgentCapability.IMAGE_ANALYSIS])
    assert selected is None


def test_get_registered_agents(orchestrator, sample_agent):
    """Test getting list of registered agents."""
    orchestrator.register_agent(sample_agent)

    agents = orchestrator.get_registered_agents()
    assert len(agents) == 1
    assert agents[0]["agent_id"] == "test-agent-001"


def test_get_capabilities_summary(orchestrator, sample_agent):
    """Test getting capabilities summary."""
    orchestrator.register_agent(sample_agent)

    summary = orchestrator.get_agent_capabilities_summary()
    assert "text_generation" in summary
    assert "Test Agent" in summary["text_generation"]
    assert "code_generation" in summary
    assert "Test Agent" in summary["code_generation"]


@pytest.mark.asyncio
async def test_delegate_task_no_agent(orchestrator):
    """Test task delegation with no suitable agent."""
    task = TaskRequest(
        task_description="Test task",
        required_capabilities=[AgentCapability.TEXT_GENERATION]
    )

    with pytest.raises(ValueError, match="No agent available"):
        await orchestrator.delegate_task(task)


@pytest.mark.asyncio
async def test_get_task_status_not_found(orchestrator):
    """Test getting status of non-existent task."""
    status = await orchestrator.get_task_status("nonexistent")
    assert status is None
