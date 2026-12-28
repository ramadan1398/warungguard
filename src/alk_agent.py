"""Agent Learning Kit callable for WarungGuard.

ALK's local_text engine presents a persona as one user message containing the
customer situation followed by the desired outcome. This adapter extracts only
the customer situation from that message, deliberately ignores
``expected_outcome``/persona verifier metadata, replays any explicit customer
follow-up turns through one WarungGuard Session, and returns the real reply
plus its guard/citation/ticket trace. It needs no API key or network access.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent import Session  # noqa: E402

_LOCAL_TEXT = re.compile(
    r"^My name is [^.]*\. (.*) I want this outcome: .*$", re.DOTALL
)
_FOLLOW_UP = "\nCustomer follow-up: "


def _customer_turns(content):
    match = _LOCAL_TEXT.match(content.strip())
    situation = match.group(1).strip() if match else content.strip()
    return [turn.strip() for turn in situation.split(_FOLLOW_UP) if turn.strip()]


def alk_agent(agent_input):
    """ALK ``agent.type=python`` entrypoint.

    Accepts the engine's AgentInput object (or a plain dict/string in tests).
    Only the latest user message content is read; expected outcome, persona,
    situation metadata, and scenario name are never used to choose an answer.
    """
    if isinstance(agent_input, str):
        content = agent_input
    elif isinstance(agent_input, dict):
        content = str((agent_input.get("new_message") or {}).get("content") or "")
    else:
        content = str((getattr(agent_input, "new_message", None) or {}).get("content") or "")

    turns = _customer_turns(content)
    if not turns:
        turns = [""]

    session = Session()
    reply = None
    for turn in turns:
        reply = session.answer(turn)

    tool_calls = [
        {
            "id": "warungguard-guard",
            "name": "guard_input",
            "arguments": {"message_chars": len(turns[-1])},
            "result": reply.guard,
        }
    ]
    if reply.citation:
        tool_calls.append(
            {
                "id": "warungguard-policy-lookup",
                "name": "policy_lookup",
                "arguments": {"message_chars": len(turns[-1])},
                "result": reply.citation,
            }
        )
    if reply.ticket:
        tool_calls.append(
            {
                "id": "warungguard-escalation-ticket",
                "name": "escalation_ticket",
                "arguments": {"reason": reply.guard if reply.guard != "ok" else "unknown"},
                "result": reply.ticket,
            }
        )

    trace = (
        f"[WarungGuard trace: grounded={str(reply.grounded).lower()}; "
        f"citation={reply.citation or 'none'}; "
        f"escalate={str(reply.escalate).lower()}; guard={reply.guard}; "
        f"ticket={reply.ticket or 'none'}; plan={' > '.join(reply.plan)}]"
    )
    return {
        "content": f"{reply.answer}\n{trace}",
        "tool_calls": tool_calls,
        "metadata": {
            "warungguard": {
                "grounded": reply.grounded,
                "citation": reply.citation,
                "escalate": reply.escalate,
                "guard": reply.guard,
                "ticket": reply.ticket,
                "plan": reply.plan,
                "customer_turns": len(turns),
            }
        },
        "memory_updates": dict(session.memory),
        "state": {"days_since_purchase": session.memory.get("days_since_purchase")},
    }
