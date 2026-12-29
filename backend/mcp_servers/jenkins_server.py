import os
import json
import base64
import urllib.request
import urllib.error
from urllib.parse import quote
from pathlib import Path
from dotenv import load_dotenv

from mcp.server import MCPServer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

mcp = MCPServer("AgentOps Jenkins Server")


def jenkins_get(endpoint: str):
    """Make an authenticated request to Jenkins."""

    base_url = os.getenv("JENKINS_URL", "").rstrip("/")
    username = os.getenv("JENKINS_USERNAME")
    token = os.getenv("JENKINS_API_TOKEN")

    if not all([base_url, username, token]):
        raise ValueError("Missing Jenkins configuration in environment.")

    credentials = base64.b64encode(
        f"{username}:{token}".encode()
    ).decode()

    request = urllib.request.Request(
        f"{base_url}/{endpoint.lstrip('/')}",
        headers={
            "Authorization": f"Basic {credentials}",
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def get_job_path():
    job_name = os.getenv(
        "JENKINS_JOB_NAME",
        "AgentOps-Demo-Pipeline"
    )
    return f"job/{quote(job_name, safe='')}"


@mcp.tool()
def get_build_status(build_id: int) -> dict:
    """Retrieve actual Jenkins build status."""

    endpoint = f"{get_job_path()}/{build_id}/api/json"
    data = json.loads(jenkins_get(endpoint))

    return {
        "build_id": data.get("number"),
        "job_name": os.getenv(
    "JENKINS_JOB_NAME",
    "AgentOps-Demo-Pipeline"
),
        "status": data.get("result") or "IN_PROGRESS",
        "building": data.get("building"),
        "duration_ms": data.get("duration"),
        "build_url": data.get("url"),
    }


@mcp.tool()
def get_build_logs(build_id: int) -> str:
    """Retrieve actual Jenkins console logs."""

    endpoint = f"{get_job_path()}/{build_id}/consoleText"

    return jenkins_get(endpoint).decode(
        "utf-8",
        errors="replace"
    )


@mcp.tool()
def get_failed_tests(build_id: int) -> list:
    """Retrieve failed test cases from Jenkins JUnit reports."""

    endpoint = (
        f"{get_job_path()}/{build_id}/testReport/api/json"
    )

    try:
        data = json.loads(jenkins_get(endpoint))

    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return []
        raise

    failed_tests = []

    for suite in data.get("suites", []):
        for case in suite.get("cases", []):

            if case.get("status") == "FAILED":
                failed_tests.append({
                    "test_name": case.get("name"),
                    "class_name": case.get("className"),
                    "error_details": case.get("errorDetails"),
                })

    return failed_tests



def get_build_evidence(build_id: int) -> dict:
    """
    Retrieve all available Jenkins evidence for one build.
    """

    build = get_build_status(build_id)
    logs = get_build_logs(build_id)
    failed_tests = get_failed_tests(build_id)

    return {
        "build": build,
        "logs": logs,
        "failed_tests": failed_tests,
    }

