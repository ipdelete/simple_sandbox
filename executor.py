"""
Executor module - handles spawning Python subprocesses and capturing output.
"""

import subprocess
import sys
from dataclasses import dataclass


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    exit_code: int
    timed_out: bool


def execute_code(code: str, timeout: int = 30) -> ExecutionResult:
    """
    Execute Python code in a subprocess and capture the result.

    Args:
        code: Python code to execute as a string
        timeout: Maximum execution time in seconds (default: 30)

    Returns:
        ExecutionResult with stdout, stderr, exit_code, and timed_out flag
    """
    try:
        process = subprocess.Popen(
            [sys.executable, "-c", code],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        stdout, stderr = process.communicate(timeout=timeout)

        return ExecutionResult(
            stdout=stdout,
            stderr=stderr,
            exit_code=process.returncode,
            timed_out=False,
        )

    except subprocess.TimeoutExpired:
        process.kill()
        stdout, stderr = process.communicate()

        return ExecutionResult(
            stdout=stdout or "",
            stderr=stderr or "",
            exit_code=-1,
            timed_out=True,
        )
