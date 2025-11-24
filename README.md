# Simple Python Sandbox

A FastAPI-based Python sandbox with an LLM agent that can execute code as a tool.

## Components

1. **Sandbox API** (`main.py`): FastAPI server that executes Python code in isolated subprocesses
2. **Code Executor** (`executor.py`): Core execution logic with timeout support
3. **Agent** (`agent.py`): Claude-powered agent that uses the sandbox as a tool

## Quick Start

### 1. Install dependencies

```bash
uv sync
```

### 2. Start the sandbox server

```bash
uv run main.py
```

The server will start at `http://localhost:8080`

### 3. Run the agent (in a new terminal)

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
uv run agent.py
```

## How It Works

The agent uses Claude with tool use (function calling). When Claude needs to execute Python code, it calls the `execute_python` tool, which:

1. Sends the code to the sandbox API
2. Executes it in an isolated subprocess with a 30-second timeout
3. Returns stdout, stderr, exit code, and timeout status
4. Claude uses the results to continue the conversation

## Example Usage

```python
# The agent can handle queries like:
# - "Calculate the sum of all prime numbers less than 100"
# - "Generate the first 10 Fibonacci numbers"
# - "Create a simple bar chart showing data [5, 3, 8, 2, 7]"
```

## Testing the API Directly

See `examples.http` for HTTP request examples you can use with REST clients.

## Security Notes

This is a **proof of concept**. In production:
- Add proper sandboxing (containers, VMs, or services like E2B)
- Implement rate limiting
- Add authentication
- Restrict network access from executed code
- Limit resource usage (CPU, memory, disk)
