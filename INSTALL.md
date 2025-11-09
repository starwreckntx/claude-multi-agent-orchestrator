# Installation Guide

## Prerequisites

- **Python 3.10 or higher**
- **Claude Desktop App** (latest version)
- pip package manager

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/claude-multi-agent-orchestrator.git
cd claude-multi-agent-orchestrator
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or if you're developing:

```bash
pip install -e ".[dev]"
```

### 3. Configure Claude Desktop

The orchestrator integrates with Claude Desktop via the Model Context Protocol (MCP).

#### On macOS

1. Open Claude Desktop configuration:
   ```bash
   code ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

2. Add the orchestrator server:
   ```json
   {
     "mcpServers": {
       "multi-agent-orchestrator": {
         "command": "python",
         "args": [
           "-m",
           "src.mcp_server"
         ],
         "cwd": "/absolute/path/to/claude-multi-agent-orchestrator",
         "env": {
           "PYTHONUNBUFFERED": "1"
         }
       }
     }
   }
   ```

#### On Windows

1. Open Claude Desktop configuration:
   ```powershell
   notepad %APPDATA%\Claude\claude_desktop_config.json
   ```

2. Add the same configuration as above, adjusting the path for Windows:
   ```json
   {
     "mcpServers": {
       "multi-agent-orchestrator": {
         "command": "python",
         "args": [
           "-m",
           "src.mcp_server"
         ],
         "cwd": "C:\\path\\to\\claude-multi-agent-orchestrator",
         "env": {
           "PYTHONUNBUFFERED": "1"
         }
       }
     }
   }
   ```

#### On Linux

1. Open Claude Desktop configuration:
   ```bash
   nano ~/.config/Claude/claude_desktop_config.json
   ```

2. Add the configuration with your Linux path.

### 4. Restart Claude Desktop

After adding the configuration, completely quit and restart Claude Desktop for the changes to take effect.

### 5. Verify Installation

Open Claude Desktop and try asking:

> "List available agents"

Claude should now have access to the orchestrator tools!

## Running Example Agents

To test the orchestrator, you can run the example agents:

```bash
# Terminal 1: Text generation agent
python examples/example_agent.py --agent-type text --port 8001

# Terminal 2: Code generation agent
python examples/example_agent.py --agent-type code --port 8002

# Terminal 3: Data analysis agent
python examples/example_agent.py --agent-type data --port 8003

# Terminal 4: Multi-capability agent
python examples/example_agent.py --agent-type multi --port 8004
```

## Running the Demo

```bash
python examples/demo_workflow.py
```

## Troubleshooting

### Claude Desktop doesn't recognize the tools

1. Check that the path in `claude_desktop_config.json` is absolute, not relative
2. Verify Python is in your PATH
3. Check Claude Desktop logs:
   - macOS: `~/Library/Logs/Claude/`
   - Windows: `%APPDATA%\Claude\logs\`
   - Linux: `~/.config/Claude/logs/`

### Dependencies not found

Make sure you're using Python 3.10+ and have installed all requirements:

```bash
python --version
pip install -r requirements.txt
```

### Permission errors

On macOS/Linux, you may need to make the script executable:

```bash
chmod +x src/mcp_server.py
```

## Next Steps

- See [USAGE.md](USAGE.md) for detailed usage instructions
- Check [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system design
- Read [API.md](API.md) for API documentation
