"""PostToolUse hook (Agent tool): records in the audit log that a team agent has finished.

It only records team calls (a briefing that cites docs/memory/ or starts with "You are the <role> for this task").
It does not store the briefing or the response, only the verdict (APPROVED, REJECTED...) when the response has one.
"""
import json
import re
import sys

import audit_log
from check_instructions import team_context

VERDICT = re.compile(r"\b(APPROVED|REJECTED|INCONCLUSIVE|STATUS:\s*blocked)\b")


def response_text(response):
    if isinstance(response, str):
        return response
    if isinstance(response, dict):
        if isinstance(response.get("text"), str):
            return response["text"]
        return response_text(response.get("content", response.get("result", "")))
    if isinstance(response, list):
        return "\n".join(response_text(i) for i in response)
    return ""


def main():
    try:
        entry = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        ctx = team_context(entry)
        if not ctx:
            return
        found = VERDICT.search(response_text(entry.get("tool_response")))
        tool = entry.get("tool_input") or {}
        audit_log.record(
            ctx["root"], event="executed", agent=tool.get("subagent_type") or "general-purpose",
            role=ctx["role"], plan=ctx["plan"], description=tool.get("description"),
            verdict=found.group(1) if found else None, session=(entry.get("session_id") or "")[:8],
        )
    except Exception:  # the log never gets in the way of the work
        return


if __name__ == "__main__":
    main()
