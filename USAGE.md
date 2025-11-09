# Usage Guide

## Overview

The Claude Multi-Agent Orchestrator allows you to coordinate multiple AI agents from within Claude Desktop. This guide covers common usage patterns and examples.

## Basic Workflow

### 1. Register an Agent

First, register an AI agent with the orchestrator:

```
Register a new agent with these details:
- Agent ID: gpt4-text-gen
- Agent Name: GPT-4 Text Generator
- Capabilities: text_generation, summarization
- Endpoint: http://localhost:8001
```

Claude will use the `register_agent` tool to add this agent to the registry.

### 2. List Available Agents

Check what agents are registered:

```
List all available agents
```

Or get a capability summary:

```
Show me which agents can do what
```

### 3. Delegate a Task

Send a task to an appropriate agent:

```
Delegate this task:
- Description: Write a blog post about AI collaboration
- Required capabilities: text_generation
- Priority: 8
```

Claude will:
1. Find an agent with the required capabilities
2. Route the task to that agent
3. Return a task ID for tracking

### 4. Check Task Status

Monitor task progress:

```
What's the status of task task_1234567890?
```

Or wait for completion:

```
Wait for task task_1234567890 to complete and show me the results
```

## Advanced Usage

### Multi-Step Workflows

Chain tasks across multiple agents:

```
I need you to:
1. Use a text generation agent to write a technical article about microservices
2. Then use a summarization agent to create a summary
3. Finally, use a code generation agent to create example code based on the article

Please orchestrate this workflow.
```

### Parallel Task Execution

Delegate multiple independent tasks:

```
Please delegate these tasks in parallel:
1. Generate a story about space exploration (text_generation)
2. Analyze sales data from Q4 (data_analysis)
3. Write a Python sorting function (code_generation)
```

### Custom Priority Handling

Set task priorities:

```
Delegate a high-priority task (priority 10):
- Generate emergency response documentation
- Required: text_generation, summarization
```

## Available Capabilities

Agents can advertise these capabilities:

- **text_generation**: Generate natural language text
- **code_generation**: Generate code in various languages
- **image_analysis**: Analyze and describe images
- **data_analysis**: Analyze datasets and provide insights
- **web_search**: Search the web for information
- **translation**: Translate between languages
- **summarization**: Summarize long texts

## MCP Tools Reference

### register_agent

Register a new AI agent.

**Parameters:**
- `agent_id` (required): Unique identifier
- `agent_name` (required): Human-readable name
- `capabilities` (required): Array of capability strings
- `endpoint` (required): HTTP endpoint URL
- `api_key` (optional): API key for authentication
- `max_concurrent_tasks` (optional): Max concurrent tasks (default: 5)
- `timeout_seconds` (optional): Default timeout (default: 300)

### delegate_task

Delegate a task to an agent.

**Parameters:**
- `task_description` (required): What to do
- `required_capabilities` (required): Array of required capabilities
- `input_data` (optional): Input data object
- `priority` (optional): 1-10, default 5
- `timeout_seconds` (optional): Override default timeout

**Returns:** Task ID

### get_task_status

Get current status of a task.

**Parameters:**
- `task_id` (required): Task ID to check

**Returns:** Task execution details

### wait_for_task

Wait for task completion.

**Parameters:**
- `task_id` (required): Task ID to wait for
- `poll_interval` (optional): Check interval in seconds (default: 0.5)

**Returns:** Completed task details

### list_agents

List all registered agents.

**Returns:** Array of agent information

### get_capabilities_summary

Get capability summary.

**Returns:** Object mapping capabilities to agents

### unregister_agent

Remove an agent.

**Parameters:**
- `agent_id` (required): Agent ID to remove

## Real-World Examples

### Example 1: Content Creation Pipeline

```
I'm creating a blog. Please:

1. Register a GPT-4 agent for text generation at http://api.example.com/gpt4
2. Delegate a task to write a 500-word article about quantum computing
3. Wait for it to complete and show me the result
```

### Example 2: Code Review Workflow

```
I need to review code. Set up these agents:

1. A code analysis agent (endpoint: http://localhost:8001)
2. A documentation generator (endpoint: http://localhost:8002)

Then delegate:
- Analyze this Python file for bugs (data_analysis)
- Generate documentation for the functions (code_generation, text_generation)
```

### Example 3: Multi-Modal Analysis

```
Register these specialized agents:
- Image analyzer at http://vision-api.example.com
- Text generator at http://text-api.example.com

Then:
1. Analyze this product image (image_analysis)
2. Generate marketing copy based on the analysis (text_generation)
```

## Tips and Best Practices

1. **Agent Registration**: Register agents at the start of your session
2. **Capability Matching**: Be specific about required capabilities
3. **Priority Levels**: Use higher priorities (8-10) for urgent tasks
4. **Error Handling**: Check task status to catch failures
5. **Timeouts**: Set appropriate timeouts for long-running tasks
6. **Parallel Execution**: Delegate independent tasks in parallel for speed

## Troubleshooting

### Task stays pending

- Ensure the agent endpoint is accessible
- Check that the agent is running and healthy
- Verify network connectivity

### No suitable agent found

- Check that an agent with required capabilities is registered
- Use `get_capabilities_summary` to see what's available
- Register additional agents if needed

### Task fails with error

- Check the task status for error details
- Verify the agent endpoint is correct
- Ensure input data is in the expected format
- Check agent logs for more information

## Integration Examples

See the `examples/` directory for:

- `example_agent.py`: Sample agent implementation
- `demo_workflow.py`: Complete workflow demonstrations
- Integration templates for popular AI APIs
