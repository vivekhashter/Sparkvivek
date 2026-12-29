
from pathlib import Path

from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)
from agents.mcp import MCPServerStdio
from openai import AsyncOpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[2]

ollama_client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)

set_tracing_disabled(True)

ollama_model = OpenAIChatCompletionsModel(
    model="qwen3:8b",
    openai_client=ollama_client,
)


async def investigate_build(build_id: int) -> str:

    async with MCPServerStdio(
        name="AgentOps Jenkins Server",
        params={
            "command": "uv",
            "args": [
                "run",
                "--with",
                "mcp==2.3.0",
                "mcp",
                "run",
                str(
                    PROJECT_ROOT
                    / "backend/mcp_servers/jenkins_server.py"
                ),
            ],
        },
        client_session_timeout_seconds=60,
    ) as jenkins_server:

        agent = Agent(
            name="AgentOps Failure Investigator",

            instructions="""
You are an AI engineering failure investigator.

For every investigation:

1. Retrieve Jenkins build status.
2. Retrieve Jenkins execution logs.
3. Retrieve failed test cases.
4. Correlate all three sources.
5. Generate an evidence-based investigation report.

STRICT EVIDENCE RULES:

- Only report facts explicitly returned by Jenkins MCP tools.
- Never invent test counts, exceptions, stack traces,
  logs, endpoints, or code changes.
- Do not assume a code regression without evidence.
- Distinguish confirmed facts from hypotheses.
- If information is unavailable, explicitly say so.
- Never treat the number of returned test cases as
  the total number of failed tests.
- Never invent skipped test counts.
- Use actual test names exactly as returned.
- Do not invent endpoint names or HTTP responses.
- An assertion containing HTTP 500 does not prove
  that a real API returned HTTP 500.
- If the build has no test report, explicitly state
  that structured failed test details are unavailable.
- Do not use information from previous builds.
- Analyze only the build ID requested by the user.

Return valid JSON only, without Markdown fences.

Use this exact structure:

{
  "build_summary": "Summary based on available Jenkins data",
  "failure_details": [
    "Failures supported by actual Jenkins results"
  ],
  "evidence": [
    "Facts directly supported by Jenkins"
  ],
  "probable_root_cause": "Known facts and unconfirmed hypotheses",
  "recommended_next_steps": [
    "Actionable investigation steps"
  ]
}

All five fields are mandatory.
""",

            model=ollama_model,
            mcp_servers=[jenkins_server],
        )

        result = await Runner.run(
            agent,
            f"Investigate Jenkins build {build_id}. "
            "Retrieve build status, execution logs, and failed "
            "test cases using MCP. Analyze only the retrieved evidence."
        )

        return result.final_output
