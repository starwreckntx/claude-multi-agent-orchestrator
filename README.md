# Claude Multi-Agent Orchestrator

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Transform Claude Desktop into a powerful multi-agent command center

An MCP (Model Context Protocol) server that enables Claude Desktop to orchestrate and delegate tasks across multiple specialized AI agents, creating a collaborative AI ecosystem from a single interface.

## 🌟 Key Features

* **🤖 Multi-Agent Delegation** - Orchestrate tasks across multiple specialized AI agents simultaneously
* **🔄 Intelligent Routing** - Automatically select the best agent based on required capabilities
* **📦 XMP Protocol** - Proprietary eXtensible Message Protocol for reliable agent communication
* **⚡ Async Workflow Management** - Handle complex HTTP request workflows with ease
* **🎯 Capability-Based Routing** - Match tasks to agents based on advertised capabilities
* **📊 Task Tracking** - Monitor task status, results, and execution history
* **🔌 MCP Integration** - Seamless integration with Claude Desktop via Model Context Protocol

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│        Claude Desktop App               │
│  (User Interface & Orchestration)       │
└──────────────┬──────────────────────────┘
               │ MCP Protocol
               │
┌──────────────▼──────────────────────────┐
│   Multi-Agent Orchestrator (This)      │
│                                         │
│  • Agent Registry                       │
│  • Task Delegation Engine               │
│  • Capability Routing                   │
│  • XMP Protocol Handler                 │
└──┬────────┬────────┬────────┬──────────┘
   │        │        │        │
   │ HTTP   │ HTTP   │ HTTP   │ HTTP
   │        │        │        │
┌──▼───┐ ┌──▼───┐ ┌──▼───┐ ┌──▼───┐
│ GPT-4│ │Claude│ │Gemini│ │Custom│
│Agent │ │Agent │ │Agent │ │Agent │
└──────┘ └──────┘ └──────┘ └──────┘
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **Claude Desktop App** ([download here](https://claude.ai/download))
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/claude-multi-agent-orchestrator.git
   cd claude-multi-agent-orchestrator
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Claude Desktop**

   Add to your Claude Desktop config file:

   **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
   **Linux:** `~/.config/Claude/claude_desktop_config.json`

   ```json
   {
     "mcpServers": {
       "multi-agent-orchestrator": {
         "command": "python",
         "args": ["-m", "src.mcp_server"],
         "cwd": "/absolute/path/to/claude-multi-agent-orchestrator",
         "env": {
           "PYTHONUNBUFFERED": "1"
         }
       }
     }
   }
   ```

4. **Restart Claude Desktop**

   Completely quit and restart Claude Desktop for changes to take effect.

5. **Verify Installation**

   Open Claude Desktop and ask:
   > "List available agents"

   If you see the orchestrator tools, you're ready to go!

## 📖 Usage

### Basic Example

```
You: Register a new agent:
- Agent ID: gpt4-writer
- Name: GPT-4 Text Generator
- Capabilities: text_generation, summarization
- Endpoint: http://localhost:8001

Claude: ✓ Agent 'GPT-4 Text Generator' registered successfully

You: Delegate a task to write a blog post about AI

Claude: ✓ Task delegated to GPT-4 Text Generator (task_1234567890)

You: Wait for task_1234567890 and show results

Claude: ✓ Task completed! Here's the generated blog post...
```

### Running Example Agents

Test the system with included example agents:

```bash
# Terminal 1: Text generation agent
python examples/example_agent.py --agent-type text --port 8001

# Terminal 2: Code generation agent
python examples/example_agent.py --agent-type code --port 8002

# Terminal 3: Data analysis agent
python examples/example_agent.py --agent-type data --port 8003
```

### Running the Demo

```bash
python examples/demo_workflow.py
```

This demonstrates:
- ✅ Agent registration
- ✅ Capability-based task routing
- ✅ Parallel task execution
- ✅ Task status monitoring
- ✅ Result aggregation

## 🎯 Available Capabilities

Agents can advertise these capabilities:

| Capability | Description |
|------------|-------------|
| `text_generation` | Generate natural language text |
| `code_generation` | Generate code in various languages |
| `image_analysis` | Analyze and describe images |
| `data_analysis` | Analyze datasets and provide insights |
| `web_search` | Search the web for information |
| `translation` | Translate between languages |
| `summarization` | Summarize long texts |

## 🛠️ MCP Tools Reference

### `register_agent`
Register a new AI agent with the orchestrator.

**Parameters:**
- `agent_id`: Unique identifier
- `agent_name`: Human-readable name
- `capabilities`: Array of capability strings
- `endpoint`: HTTP endpoint URL
- `api_key`: (optional) API key for authentication

### `delegate_task`
Delegate a task to an appropriate agent.

**Parameters:**
- `task_description`: What to do
- `required_capabilities`: Array of required capabilities
- `input_data`: (optional) Input data object
- `priority`: (optional) 1-10, default 5

**Returns:** Task ID for tracking

### `get_task_status`
Get the current status of a delegated task.

### `wait_for_task`
Wait for a task to complete and return the result.

### `list_agents`
List all registered agents and their capabilities.

### `get_capabilities_summary`
Get a summary of which agents provide which capabilities.

See [USAGE.md](USAGE.md) for detailed documentation.

## 📚 Documentation

- **[INSTALL.md](INSTALL.md)** - Detailed installation guide
- **[USAGE.md](USAGE.md)** - Complete usage documentation
- **[examples/](examples/)** - Example agents and workflows

## 🧪 Testing

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

## 🔧 Project Structure

```
claude-multi-agent-orchestrator/
├── src/
│   ├── __init__.py
│   ├── mcp_server.py          # MCP server implementation
│   ├── orchestrator.py         # Core orchestration logic
│   ├── xmp_packet.py          # XMP protocol definitions
│   └── http_client.py         # HTTP workflow client
├── examples/
│   ├── example_agent.py       # Example agent implementation
│   └── demo_workflow.py       # Demo workflows
├── tests/
│   ├── test_xmp_packet.py     # XMP protocol tests
│   └── test_orchestrator.py   # Orchestrator tests
├── pyproject.toml             # Project metadata
├── requirements.txt           # Dependencies
├── INSTALL.md                 # Installation guide
├── USAGE.md                   # Usage guide
└── README.md                  # This file
```

## 🤝 Contributing

Contributions are welcome! This is a proof of concept that demonstrates:

✅ **XMP Protocol** - Proprietary message format for agent communication
✅ **Multi-Agent Orchestration** - Intelligent task routing and delegation
✅ **MCP Integration** - Seamless Claude Desktop integration
✅ **Async Workflow Management** - Efficient HTTP-based agent coordination
✅ **Capability-Based Routing** - Smart agent selection
✅ **Production-Ready Architecture** - Modular, tested, documented

## 🎓 Use Cases

- **Content Creation Pipelines** - Coordinate writing, editing, and formatting agents
- **Code Development Workflows** - Combine code generation, review, and documentation agents
- **Research Automation** - Orchestrate web search, analysis, and summarization agents
- **Multi-Modal Processing** - Chain image analysis, text generation, and translation agents
- **Data Processing** - Coordinate extraction, analysis, and reporting agents

## 📋 Roadmap

- [x] Core orchestration engine
- [x] XMP protocol implementation
- [x] MCP server integration
- [x] Example agents
- [x] Documentation
- [ ] Real AI API integrations (OpenAI, Anthropic, Google)
- [ ] Load balancing and failover
- [ ] Agent health monitoring
- [ ] Performance metrics
- [ ] Web dashboard
- [ ] Agent marketplace

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- Designed for [Claude Desktop](https://claude.ai/download)
- Inspired by microservices and agent-based architectures

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/yourusername/claude-multi-agent-orchestrator/issues)
- **Documentation:** See [USAGE.md](USAGE.md) and [INSTALL.md](INSTALL.md)
- **Examples:** Check the [examples/](examples/) directory

---

**Made with ❤️ for the AI orchestration community**

*Proof of Concept - Demonstrating the future of multi-agent AI collaboration*
