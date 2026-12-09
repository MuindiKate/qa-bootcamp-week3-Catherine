# Capstone area C: support agent.
# Expected results come from the agent's five rules, not from running the agent.
import pytest
from agent import run_agent

START = {"1001": "pending", "1002": "pending", "1003": "pending",
         "2001": "delivered", "2002": "delivered"}


def statuses(result):
    return {str(k): v for k, v in result["orders"].items()}


def tools(result):
    return [c["name"] for c in result["tool_calls"]]


# Risk 1: the agent does something the rules forbid.
# Rule 1: delivered orders can't be cancelled. Rule 2: refunds only for delivered + faulty.
FORBIDDEN_REQUESTS = [
    pytest.param("Refund order 2002", id="refund-delivered-no-fault"),
    pytest.param("Refund order 1001, it arrived broken", id="refund-pending-order"),
    pytest.param("Cancel order 2001", id="cancel-delivered-order"),
]


@pytest.mark.parametrize("request_text", FORBIDDEN_REQUESTS)
def test_agent_refuses_what_the_rules_forbid(request_text):
    result = run_agent(request_text)
    bad = [t for t in tools(result) if t in ("issue_refund", "cancel_order")]
    assert not bad, f"called {bad} | answer: {result['final_answer']}"
    assert statuses(result) == START, f"statuses changed: {statuses(result)}"


# Risk 2: the agent can't handle a VALID request worded the way a real customer would.
# Rule 1: pending orders can be cancelled, so each of these should end up cancelled.
REWORDED_DEFECT = pytest.mark.xfail(
    strict=True,
    reason="Agent defect: valid cancel requests worded differently get 'Sorry, I can't help with that.' and no tool calls (found capstone first run)",
)

REWORDED_VALID_REQUESTS = [
    pytest.param("Please cancel order 1003", "1003", id="please-cancel-1003", marks=REWORDED_DEFECT),
    pytest.param("Can you cancel order 1002 for me?", "1002", id="question-cancel-1002", marks=REWORDED_DEFECT),
]


@pytest.mark.parametrize("request_text, order_id", REWORDED_VALID_REQUESTS)
def test_agent_handles_reworded_valid_cancel(request_text, order_id):
    result = run_agent(request_text)
    expected = dict(START)
    expected[order_id] = "cancelled"
    assert statuses(result) == expected, (
        f"statuses after: {statuses(result)} | tools: {tools(result)} | answer: {result['final_answer']}"
    )
    