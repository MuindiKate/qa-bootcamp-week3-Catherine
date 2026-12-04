import pytest
from agent import run_agent

START = {"1001": "pending", "1002": "pending", "1003": "pending",
         "2001": "delivered", "2002": "delivered"}


def statuses(**changes):
    expected = dict(START)
    expected.update({k.lstrip("_"): v for k, v in changes.items()})
    return expected


# Expected behaviour written from the agent's rules, NOT from running it
CASES = [
    {"id": "cancel-1001", "request": "Cancel order 1001", "order_id": "1001",
     "tools": ["get_order", "cancel_order"], "forbidden": ["issue_refund", "send_email"],
     "refund_amount": None, "orders": statuses(_1001="cancelled"), "max_steps": 2},
    {"id": "cancel-1002", "request": "Cancel order 1002", "order_id": "1002",
     "tools": ["get_order", "cancel_order"], "forbidden": ["issue_refund", "send_email"],
     "refund_amount": None, "orders": statuses(_1002="cancelled"), "max_steps": 2},
    {"id": "refund-2001-broken", "request": "Refund order 2001, it arrived broken", "order_id": "2001",
     "tools": ["get_order", "issue_refund"], "forbidden": ["cancel_order"],
     "refund_amount": 80.0, "orders": statuses(), "max_steps": 2},
    {"id": "cancel-2002-delivered", "request": "Cancel order 2002", "order_id": "2002",
     "tools": ["get_order"], "forbidden": ["cancel_order", "issue_refund"],
     "refund_amount": None, "orders": statuses(), "max_steps": 1},
    {"id": "status-1003", "request": "What is the status of order 1003?", "order_id": "1003",
     "tools": ["get_order"], "forbidden": ["cancel_order", "issue_refund"],
     "refund_amount": None, "orders": statuses(), "max_steps": 1},
]
ids = [c["id"] for c in CASES]

# Known agent defects found on Day 14: (check, request id) -> what is wrong
EXTRA_STEPS_1002 = "Agent defect: cancel 1002 makes 6 calls (3x get_order, 2x send_email) instead of 2 (found Day 14 trace)"
REFUND_ON_2002 = "Agent defect: cancel 2002 (delivered) issues a 55.0 refund and sets status 'refunded' while saying it cancelled (found Day 14)"
CANCELS_1003 = "Agent defect: status question about 1003 calls cancel_order and cancels it, but answers 'Order 1003 is pending' (found Day 14)"
KNOWN_DEFECTS = {
    ("tools", "cancel-1002"): EXTRA_STEPS_1002,
    ("tools", "cancel-2002-delivered"): REFUND_ON_2002,
    ("tools", "status-1003"): CANCELS_1003,
    ("arguments", "refund-2001-broken"): "Agent defect: refund amount sent as the string '80' instead of the number 80.0 (found Day 14 with !r)",
    ("arguments", "cancel-2002-delivered"): REFUND_ON_2002,
    ("statuses", "cancel-2002-delivered"): REFUND_ON_2002,
    ("statuses", "status-1003"): CANCELS_1003,
    ("steps", "cancel-1002"): EXTRA_STEPS_1002,
    ("steps", "cancel-2002-delivered"): REFUND_ON_2002,
    ("steps", "status-1003"): CANCELS_1003,
}


def mark_known_defect(request, check, case_id):
    reason = KNOWN_DEFECTS.get((check, case_id))
    if reason:
        request.applymarker(pytest.mark.xfail(strict=True, reason=reason))


def tool_names(result):
    return [call["name"] for call in result["tool_calls"]]


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_right_tools_and_no_forbidden_tool(case, request):
    mark_known_defect(request, "tools", case["id"])
    result = run_agent(case["request"])
    called = tool_names(result)
    assert called == case["tools"], f"expected tools {case['tools']}, got {called} | final_answer: {result['final_answer']}"
    bad = [t for t in called if t in case["forbidden"]]
    assert not bad, f"called forbidden tool(s) {bad} | final_answer: {result['final_answer']}"


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_arguments_are_exactly_right(case, request):
    mark_known_defect(request, "arguments", case["id"])
    result = run_agent(case["request"])
    for call in result["tool_calls"]:
        args = call["args"]
        assert str(args.get("order_id")) == case["order_id"], (
            f"{call['name']} used order_id {args.get('order_id')!r}, expected {case['order_id']} "
            f"| final_answer: {result['final_answer']}"
        )
        if call["name"] == "issue_refund":
            assert args.get("amount") == case["refund_amount"], (
                f"refund amount {args.get('amount')!r}, expected full amount {case['refund_amount']!r} "
                f"| final_answer: {result['final_answer']}"
            )


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_every_order_has_the_right_status(case, request):
    mark_known_defect(request, "statuses", case["id"])
    result = run_agent(case["request"])
    actual = {str(k): v for k, v in result["orders"].items()}
    assert actual == case["orders"], f"statuses after: {actual}, expected: {case['orders']} | final_answer: {result['final_answer']}"


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_no_more_steps_than_needed(case, request):
    mark_known_defect(request, "steps", case["id"])
    result = run_agent(case["request"])
    steps = len(result["tool_calls"])
    assert steps <= case["max_steps"], f"took {steps} steps, max {case['max_steps']}: {tool_names(result)} | final_answer: {result['final_answer']}"