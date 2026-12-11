"""Isolated structured-output Claude CLI calls shared by the PostgreSQL tuners."""

import json
from pathlib import Path
import subprocess
import tempfile
import time


DEFAULT_CLAUDE_MODEL = "claude-opus-5-5"
DEFAULT_CLAUDE_EFFORT = "high"


def prepare_claude_request(context, system_prompt, schema, output, command, model, effort):
    """Save the exact command and stdin without contacting Claude."""
    output = Path(output)
    stdin = json.dumps(context, indent=2, default=str)
    argv = [command, "-p", "--model", model, "--effort", effort,
            "--system-prompt", system_prompt, "--json-schema", json.dumps(schema),
            "--output-format", "json", "--tools", "", "--safe-mode",
            "--strict-mcp-config", "--no-session-persistence"]
    (output / "request.json").write_text(json.dumps({"argv": argv, "stdin": stdin}, indent=2) + "\n")
    (output / "system-prompt.txt").write_text(system_prompt + "\n")
    (output / "context.json").write_text(stdin + "\n")
    (output / "schema.json").write_text(json.dumps(schema, indent=2) + "\n")
    return argv, stdin


def call_claude(context, system_prompt, schema, output, command, model, effort, timeout):
    """Return validated structured output, elapsed wall time, and usage metadata."""
    output = Path(output)
    argv, stdin = prepare_claude_request(context, system_prompt, schema, output,
                                         command, model, effort)
    started = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix="pg-claude-") as workdir:
            process = subprocess.run(argv, input=stdin, text=True, capture_output=True,
                                     cwd=workdir, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        (output / "advisor.log").write_text(repr(error) + "\n")
        raise RuntimeError(f"Claude CLI call failed; see {output / 'advisor.log'}") from error
    elapsed = time.monotonic() - started
    (output / "advisor.log").write_text(
        f"exit_code={process.returncode}\n" + process.stdout + "\n" + process.stderr)
    (output / "claude-response.json").write_text(process.stdout)
    if process.returncode:
        raise RuntimeError(f"Claude CLI exited {process.returncode}; see {output / 'advisor.log'}")
    try:
        envelope = json.loads(process.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Claude CLI returned invalid JSON; see {output / 'advisor.log'}") from error
    if not isinstance(envelope, dict):
        raise RuntimeError(f"Claude CLI returned an invalid response; see {output / 'advisor.log'}")
    answer = envelope.get("structured_output")
    if envelope.get("is_error") or not isinstance(answer, dict):
        raise RuntimeError(f"Claude CLI returned no structured answer; see {output / 'advisor.log'}")
    usage = {"model": model, "effort": effort, "wall_s": elapsed,
             "model_usage": envelope.get("modelUsage"),
             "usage": envelope.get("usage"),
             "cost_usd": envelope.get("total_cost_usd"),
             "duration_api_ms": envelope.get("duration_api_ms")}
    (output / "usage.json").write_text(json.dumps(usage, indent=2) + "\n")
    (output / "response.json").write_text(json.dumps(answer, indent=2) + "\n")
    return answer, elapsed, usage
