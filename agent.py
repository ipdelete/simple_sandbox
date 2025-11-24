"""
Simple agent that can execute Python code using the sandbox API.
"""

import json
from typing import Any

import anthropic
import httpx


# Tool definition for the sandbox
PYTHON_SANDBOX_TOOL = {
    "name": "execute_python",
    "description": "Execute Python code in a secure sandbox environment. Use this when you need to run Python code, perform calculations, or test code snippets. The code runs with a 30-second timeout.",
    "input_schema": {
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "description": "The Python code to execute. Can be multiple lines.",
            }
        },
        "required": ["code"],
    },
}


def execute_python_code(code: str, sandbox_url: str = "http://localhost:8080") -> dict[str, Any]:
    """Execute Python code via the sandbox API."""
    response = httpx.post(
        f"{sandbox_url}/execute",
        json={"code": code},
        timeout=35.0,  # Slightly longer than sandbox timeout
    )
    response.raise_for_status()
    return response.json()


def run_agent(user_message: str, api_key: str, sandbox_url: str = "http://localhost:8080") -> None:
    """Run the agent with tool use capability."""
    client = anthropic.Anthropic(api_key=api_key)

    messages = [{"role": "user", "content": user_message}]

    print(f"\n{'='*60}")
    print(f"User: {user_message}")
    print(f"{'='*60}\n")

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=4096,
            tools=[PYTHON_SANDBOX_TOOL],
            messages=messages,
        )

        print(f"Stop Reason: {response.stop_reason}")

        # Process response content
        for block in response.content:
            if block.type == "text":
                print(f"\nAssistant: {block.text}")

            elif block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input
                tool_use_id = block.id

                print(f"\n[Tool Use: {tool_name}]")
                print(f"Code to execute:\n{tool_input['code']}\n")

                # Execute the tool
                try:
                    result = execute_python_code(tool_input["code"], sandbox_url)
                    print(f"[Tool Result]")
                    print(f"Exit Code: {result['exit_code']}")
                    print(f"Timed Out: {result['timed_out']}")
                    if result["stdout"]:
                        print(f"Stdout:\n{result['stdout']}")
                    if result["stderr"]:
                        print(f"Stderr:\n{result['stderr']}")

                    tool_result = {
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": json.dumps(result),
                    }

                except Exception as e:
                    print(f"[Tool Error: {e}]")
                    tool_result = {
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": f"Error executing code: {str(e)}",
                        "is_error": True,
                    }

                # Add assistant response and tool result to messages
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": [tool_result]})
                break

        # If no tool use, we're done
        if response.stop_reason == "end_turn":
            break

    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    import os
    import sys

    # Get API key from environment
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set")
        sys.exit(1)

    # Example usage
    examples = [
        "Calculate the sum of all prime numbers less than 100",
        "Generate the first 10 Fibonacci numbers and return them as a list",
        "Create a simple bar chart showing data [5, 3, 8, 2, 7] using ASCII characters",
    ]

    print("\nAvailable example queries:")
    for i, example in enumerate(examples, 1):
        print(f"{i}. {example}")

    print("\nRunning example 1...\n")
    run_agent(examples[0], api_key)
