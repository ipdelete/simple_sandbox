"""
Simple Python Sandbox - FastAPI REST endpoint for code execution.
"""

from fastapi import FastAPI
from pydantic import BaseModel

from executor import ExecutionResult, execute_code

app = FastAPI(title="Python Sandbox", description="Execute Python code in isolated subprocesses")


class CodeRequest(BaseModel):
    code: str


class CodeResponse(BaseModel):
    stdout: str
    stderr: str
    exit_code: int
    timed_out: bool


@app.post("/execute", response_model=CodeResponse)
def execute(request: CodeRequest) -> CodeResponse:
    """
    Execute Python code and return the result.

    The code runs in a subprocess with a 30-second timeout.
    """
    result: ExecutionResult = execute_code(request.code, timeout=30)

    return CodeResponse(
        stdout=result.stdout,
        stderr=result.stderr,
        exit_code=result.exit_code,
        timed_out=result.timed_out,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
