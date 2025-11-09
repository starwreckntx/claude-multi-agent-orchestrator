"""
MCP (Model Context Protocol) server implementation for Claude Desktop integration.

This server exposes the multi-agent orchestrator functionality as MCP tools
that can be used directly from Claude Desktop.
"""

import asyncio
import json
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .orchestrator import MultiAgentOrchestrator
from .xmp_packet import (
    AgentRegistration,
    AgentCapability,
    TaskRequest
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create orchestrator instance
orchestrator = MultiAgentOrchestrator()

# Create MCP server
app = Server("claude-multi-agent-orchestrator")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available orchestrator tools."""
    return [
        Tool(
            name="register_agent",
            description="Register a new AI agent with the orchestrator. Agents must be registered before they can receive tasks.",
            inputSchema={
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "string",
                        "description": "Unique identifier for the agent"
                    },
                    "agent_name": {
                        "type": "string",
                        "description": "Human-readable name for the agent"
                    },
                    "capabilities": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": [cap.value for cap in AgentCapability]
                        },
                        "description": "List of capabilities this agent provides"
                    },
                    "endpoint": {
                        "type": "string",
                        "description": "HTTP endpoint where the agent accepts requests"
                    },
                    "api_key": {
                        "type": "string",
                        "description": "Optional API key for authentication"
                    },
                    "max_concurrent_tasks": {
                        "type": "integer",
                        "description": "Maximum number of concurrent tasks (default: 5)",
                        "default": 5
                    },
                    "timeout_seconds": {
                        "type": "integer",
                        "description": "Default timeout for tasks in seconds (default: 300)",
                        "default": 300
                    }
                },
                "required": ["agent_id", "agent_name", "capabilities", "endpoint"]
            }
        ),
        Tool(
            name="delegate_task",
            description="Delegate a task to an appropriate agent based on required capabilities. The orchestrator will select and route to the best available agent.",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_description": {
                        "type": "string",
                        "description": "Description of the task to perform"
                    },
                    "required_capabilities": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": [cap.value for cap in AgentCapability]
                        },
                        "description": "Capabilities required to complete this task"
                    },
                    "input_data": {
                        "type": "object",
                        "description": "Input data for the task",
                        "default": {}
                    },
                    "priority": {
                        "type": "integer",
                        "description": "Task priority (1-10, 10 being highest)",
                        "minimum": 1,
                        "maximum": 10,
                        "default": 5
                    },
                    "timeout_seconds": {
                        "type": "integer",
                        "description": "Task timeout in seconds"
                    }
                },
                "required": ["task_description", "required_capabilities"]
            }
        ),
        Tool(
            name="get_task_status",
            description="Get the current status of a delegated task.",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The task ID to check"
                    }
                },
                "required": ["task_id"]
            }
        ),
        Tool(
            name="wait_for_task",
            description="Wait for a task to complete and return the result.",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The task ID to wait for"
                    },
                    "poll_interval": {
                        "type": "number",
                        "description": "How often to check status in seconds (default: 0.5)",
                        "default": 0.5
                    }
                },
                "required": ["task_id"]
            }
        ),
        Tool(
            name="list_agents",
            description="List all registered agents and their capabilities.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_capabilities_summary",
            description="Get a summary of which agents provide which capabilities.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="unregister_agent",
            description="Remove an agent from the orchestrator.",
            inputSchema={
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "string",
                        "description": "ID of the agent to unregister"
                    }
                },
                "required": ["agent_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool execution."""
    try:
        if name == "register_agent":
            # Parse capabilities
            capabilities = [AgentCapability(cap) for cap in arguments["capabilities"]]

            # Create registration
            registration = AgentRegistration(
                agent_id=arguments["agent_id"],
                agent_name=arguments["agent_name"],
                capabilities=capabilities,
                endpoint=arguments["endpoint"],
                api_key=arguments.get("api_key"),
                max_concurrent_tasks=arguments.get("max_concurrent_tasks", 5),
                timeout_seconds=arguments.get("timeout_seconds", 300)
            )

            # Register agent
            success = orchestrator.register_agent(registration)

            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": success,
                    "agent_id": arguments["agent_id"],
                    "message": f"Agent '{arguments['agent_name']}' registered successfully" if success else "Registration failed"
                }, indent=2)
            )]

        elif name == "delegate_task":
            # Parse capabilities
            required_capabilities = [AgentCapability(cap) for cap in arguments["required_capabilities"]]

            # Create task request
            task_request = TaskRequest(
                task_description=arguments["task_description"],
                required_capabilities=required_capabilities,
                input_data=arguments.get("input_data", {}),
                priority=arguments.get("priority", 5),
                timeout_seconds=arguments.get("timeout_seconds")
            )

            # Delegate task
            task_id = await orchestrator.delegate_task(task_request)

            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": task_id,
                    "status": "delegated",
                    "message": f"Task delegated successfully. Use task ID '{task_id}' to check status."
                }, indent=2)
            )]

        elif name == "get_task_status":
            task_id = arguments["task_id"]
            execution = await orchestrator.get_task_status(task_id)

            if not execution:
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": f"Task {task_id} not found"}, indent=2)
                )]

            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": execution.task_id,
                    "status": execution.status,
                    "assigned_agent": execution.assigned_agent,
                    "created_at": execution.created_at,
                    "started_at": execution.started_at,
                    "completed_at": execution.completed_at,
                    "result": execution.result,
                    "error": execution.error
                }, indent=2)
            )]

        elif name == "wait_for_task":
            task_id = arguments["task_id"]
            poll_interval = arguments.get("poll_interval", 0.5)

            execution = await orchestrator.wait_for_task(task_id, poll_interval)

            return [TextContent(
                type="text",
                text=json.dumps({
                    "task_id": execution.task_id,
                    "status": execution.status,
                    "result": execution.result,
                    "error": execution.error,
                    "completed_at": execution.completed_at
                }, indent=2)
            )]

        elif name == "list_agents":
            agents = orchestrator.get_registered_agents()

            return [TextContent(
                type="text",
                text=json.dumps({
                    "agent_count": len(agents),
                    "agents": agents
                }, indent=2)
            )]

        elif name == "get_capabilities_summary":
            summary = orchestrator.get_agent_capabilities_summary()

            return [TextContent(
                type="text",
                text=json.dumps(summary, indent=2)
            )]

        elif name == "unregister_agent":
            agent_id = arguments["agent_id"]
            success = orchestrator.unregister_agent(agent_id)

            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": success,
                    "message": f"Agent '{agent_id}' unregistered" if success else f"Agent '{agent_id}' not found"
                }, indent=2)
            )]

        else:
            return [TextContent(
                type="text",
                text=json.dumps({"error": f"Unknown tool: {name}"}, indent=2)
            )]

    except Exception as e:
        logger.error(f"Error executing tool {name}: {e}", exc_info=True)
        return [TextContent(
            type="text",
            text=json.dumps({
                "error": str(e),
                "tool": name
            }, indent=2)
        )]


async def main():
    """Run the MCP server."""
    logger.info("Starting Claude Multi-Agent Orchestrator MCP Server")
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
