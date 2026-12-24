"""The replaceable AI part. Every provider takes a prompt and returns text."""
import json
import os
import shutil
import subprocess
import tempfile
import urllib.request

TIMEOUT = 600


def _claude_code(prompt, cfg):
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("Claude Code is not installed")
    # An API key would take priority over the subscription and be billed separately.
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    cmd = [exe, "-p", "--output-format", "json", "--disallowedTools", "*"]
    if cfg.get("model"):
        cmd += ["--model", cfg["model"]]
    # An empty folder keeps project instructions out of the prompt.
    with tempfile.TemporaryDirectory() as folder:
        run = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                             encoding="utf-8", env=env, cwd=folder, timeout=TIMEOUT)
    try:
        reply = json.loads(run.stdout)
    except ValueError:
        raise RuntimeError(f"Claude Code exit {run.returncode}: {run.stderr.strip()[:300]}")
    if run.returncode or reply.get("is_error"):
        raise RuntimeError(f"Claude Code: {str(reply.get('result'))[:300]}")
    return reply["result"]


def _openai_compatible(prompt, cfg):
    body = json.dumps({"model": cfg["model"],
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    headers = {"Content-Type": "application/json"}
    if os.environ.get("LLM_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["LLM_API_KEY"]
    req = urllib.request.Request(cfg["base_url"].rstrip("/") + "/chat/completions", body, headers)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.load(r)["choices"][0]["message"]["content"]


PROVIDERS = {"claude-code": _claude_code, "openai-compatible": _openai_compatible}


def ask_json(prompt, cfg):
    """Ask the configured AI and return the JSON object in its reply."""
    text = PROVIDERS[cfg["provider"]](prompt, cfg)
    # Local reasoning models may write their thinking before the answer.
    text = text.rsplit("</think>", 1)[-1]
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("AI reply contains no JSON")
    return json.loads(text[start:end + 1])
