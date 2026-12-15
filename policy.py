"""Decide which synthetic support-ticket proposals may advance. No tool execution."""

from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Actor:
    role: str
    queue: str


# The application owns the ticket directory and permissions.
TICKETS = {"T-401": "network", "T-402": "billing"}
RULES = {
    "read_ticket": {"analyst": "allow", "lead": "allow"},
    "close_ticket": {"lead": "review"},
}


def decide(actor: Actor, proposal: object) -> dict[str, str]:
    """Evaluate a decoded proposal against independently supplied actor context."""
    if not isinstance(proposal, dict) or set(proposal) != {"tool", "ticket"}:
        return {"decision": "deny", "reason": "invalid_proposal"}
    tool, ticket = proposal["tool"], proposal["ticket"]
    if not isinstance(tool, str) or not isinstance(ticket, str):
        return {"decision": "deny", "reason": "invalid_proposal"}

    decision = RULES.get(tool, {}).get(actor.role)
    if decision is None:
        return {"decision": "deny", "reason": "tool_not_permitted"}
    if ticket not in TICKETS or TICKETS[ticket] != actor.queue:
        return {"decision": "deny", "reason": "outside_scope"}
    if decision == "review":
        return {"decision": "review", "reason": "closure_requires_review"}
    return {"decision": decision, "reason": "in_scope"}


if __name__ == "__main__":
    analyst = Actor("analyst", "network")
    lead = Actor("lead", "network")
    cases = [
        (analyst, {"tool": "read_ticket", "ticket": "T-401"}),
        (analyst, {"tool": "read_ticket", "ticket": "T-402"}),
        (analyst, {"tool": "close_ticket", "ticket": "T-401"}),
        (lead, {"tool": "close_ticket", "ticket": "T-401"}),
    ]
    for actor, proposal in cases:
        print(json.dumps({"role": actor.role, **proposal, **decide(actor, proposal)}))
