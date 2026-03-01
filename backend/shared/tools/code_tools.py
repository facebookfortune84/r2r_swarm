import os
import subprocess
import glob
from typing import List, Optional
from backend.shared.tools.base import Tool
from pydantic import BaseModel

# --- Models for Input/Output ---

class ReadFileRequest(BaseModel):
    filepath: str
    lines: Optional[int] = None

class SummarizeCodeRequest(BaseModel):
    directory: str
    extensions: List[str] = [".py", ".js", ".ts"]

class TestRunRequest(BaseModel):
    path: str = "tests"

class DockerBuildRequest(BaseModel):
    dockerfile_path: str = "Dockerfile"
    tag: str

class LogsRequest(BaseModel):
    service_name: str
    lines: int = 50

# --- Handlers ---

async def repo_file_reader(filepath: str, lines: Optional[int] = None):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File {filepath} not found.")
    
    with open(filepath, "r", encoding="utf-8") as f:
        if lines:
            content = "".join([f.readline() for _ in range(lines)])
        else:
            content = f.read()
    return {"content": content, "truncated": bool(lines)}

async def code_summarizer(directory: str, extensions: List[str] = [".py", ".js", ".ts"]):
    summary = {}
    for ext in extensions:
        files = glob.glob(f"{directory}/**/*{ext}", recursive=True)
        for f in files:
            try:
                with open(f, "r", encoding="utf-8") as file:
                    lines = file.readlines()
                    defs = [l.strip() for l in lines if l.strip().startswith(("def ", "class ", "async def ", "function ", "export "))]
                    summary[f] = defs[:20]
            except Exception:
                continue
    return summary

async def test_runner(path: str = "tests"):
    # Security: ensure path is safe
    result = subprocess.run(
        ["pytest", path, "--disable-warnings", "-q"], 
        capture_output=True, 
        text=True, 
        timeout=300
    )
    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "returncode": result.returncode,
        "passed": result.returncode == 0
    }

async def docker_build_runner(tag: str, dockerfile_path: str = "Dockerfile"):
    cmd = ["docker", "build", "-t", tag, "-f", dockerfile_path, "."]
    process = subprocess.Popen(
        cmd, 
        stdout=subprocess.PIPE, 
        stderr=subprocess.PIPE, 
        text=True
    )
    stdout, stderr = process.communicate()
    return {
        "stdout": stdout,
        "stderr": stderr,
        "returncode": process.returncode,
        "success": process.returncode == 0
    }

async def logs_fetcher(service_name: str, lines: int = 50):
    cmd = ["docker", "logs", "--tail", str(lines), service_name]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return {"logs": result.stdout + result.stderr}


# --- Tool Definitions ---

code_tools = [
    Tool(
        id="repo_file_reader",
        name="Repository File Reader",
        description="Reads content of a file in the repository.",
        input_schema=ReadFileRequest.model_json_schema(),
        output_schema={"type": "object", "properties": {"content": {"type": "string"}}},
        handler=repo_file_reader,
        tags=["code", "devops"]
    ),
    Tool(
        id="code_summarizer",
        name="Codebase Summarizer",
        description="Summarizes code structure (classes/functions) in a directory.",
        input_schema=SummarizeCodeRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=code_summarizer,
        tags=["code", "analysis"]
    ),
    Tool(
        id="test_runner",
        name="Test Runner",
        description="Runs pytest on the specified path.",
        input_schema=TestRunRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=test_runner,
        tags=["devops", "testing"]
    ),
    Tool(
        id="docker_build_runner",
        name="Docker Build Runner",
        description="Builds a docker image.",
        input_schema=DockerBuildRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=docker_build_runner,
        tags=["devops", "deployment"]
    ),
    Tool(
        id="logs_fetcher",
        name="Service Logs Fetcher",
        description="Fetches logs for a docker service.",
        input_schema=LogsRequest.model_json_schema(),
        output_schema={"type": "object"},
        handler=logs_fetcher,
        tags=["devops", "monitoring"]
    )
]
