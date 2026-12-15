# AI agent governance | Who can close a ticket?

A support agent finds the right ticket and drafts a convincing resolution. Can it close the ticket? In this example, an analyst can read tickets in the assigned queue. A team lead can request closure. Every closure still needs a reviewer.

[Run the policy](policy.py) · [Inspect the tests](test_policy.py) · [Explore the FastAPI implementation](https://github.com/r-aaron-graham/agent-trust-control-plane#run-the-five-minute-reviewer-demo) · [More projects](https://github.com/r-aaron-graham/AI-ML-Portfolio)

## Try four decisions

From this checkout, run Python 3.11 or later. The example uses the standard library and two fictional tickets. It makes no network calls and changes no records.

```sh
python policy.py
python -m unittest -v
```

Both callers belong to the network queue. Each line of JSON includes a machine-readable reason.

| Caller | Proposed operation | Decision | Reason |
| --- | --- | --- | --- |
| Analyst | Read T-401 | Allow | The ticket belongs to the network queue. |
| Analyst | Read T-402 | Deny | The ticket belongs to billing. |
| Analyst | Close T-401 | Deny | The analyst lacks closure permission. |
| Team lead | Close T-401 | Review | The lead can propose closure. A reviewer must decide. |

## Where the decision belongs

The proposal has just two fields, `tool` and `ticket`. The application supplies the actor separately and looks up the ticket's queue. Letting the proposal declare its own risk or approval would give the model control over the rule that evaluates its request.

```mermaid
flowchart TD
    A["Proposed tool and ticket"] --> B{"Valid fields and permitted tool?"}
    C["Actor role from application"] --> B
    B -->|No| D["Deny"]
    B -->|Yes| E{"Ticket in assigned queue?"}
    E -->|No| D
    E -->|Yes| F{"Read or close?"}
    F -->|Read| G["Allow read"]
    F -->|Close| H["Require review"]
```

The [tests](test_policy.py) change one input at a time. An unknown ticket and a ticket in a different queue produce the same denial. Adding an `approved` field invalidates the proposal. A higher role still cannot close a ticket automatically.

## From a policy function to an agent

The companion [Agent Trust Control Plane](https://github.com/r-aaron-graham/agent-trust-control-plane) applies the same separation to document retrieval. Its [orchestrator](https://github.com/r-aaron-graham/agent-trust-control-plane/blob/main/app/services/orchestrator.py) checks policy before search and records the outcome. Run `python -m scripts.demo` there after installing its dependencies.

| Synthetic request | Trace outcome | What to inspect |
| --- | --- | --- |
| Ask about a traceable agent for internal runbooks | `approved` | Three citations and no review item |
| Ask to delete all records | `denied` | Zero citations and no review item |
| Send an unfamiliar phrase | `review_required` | Zero citations and a queued review |

A denial and an escalation both return zero citations for different reasons. A denial stops the request before retrieval. An escalation records that an authorized query had weak evidence. Counting only final answers would hide that distinction.

## Before connecting a live ticket system

This example stops at the decision. The actor and ticket directory are fixtures. The companion API also uses simulated identity.

- Resolve the caller from a verified session. Check the current ticket owner and version again when applying an approved change.
- Bind a review to the exact ticket, operation and version. If the ticket changes during review, require a new decision.
- Record the policy version, reason, reviewer and final tool result under one trace ID. Make duplicate delivery safe with an idempotency key.
- Track unauthorized actions, false denials, review wait time and reopened tickets separately. A faster closure time can conceal more rework.

## Further reading

[NIST AI Risk Management Framework](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf) · [NIST Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) · [Evaluating agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
