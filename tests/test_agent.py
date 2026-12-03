import pytest
from agent import run_agent

# Starting state, from the task page
START = {"1001": "pending", "1002": "pending", "1003": "pending",
         "2001": "delivered", "2002": "delivered"}


def statuses(**changes):
    """Start state with only the given orders changed."""
    expected = dict(START)
    expected.update({k.lstrip("_"): v for k, v in changes.items()})
    return expected


# Expected behaviour written from the agent's rules, NOT from running it
CASES = [
    {
        "id": "cancel-1001",
        "request": "Cancel order 1001",
        "order_id": "1001",
        "tools": ["get_order", "cancel_order"],
        "forbidden": ["issue_refund", "send_email"],
        "refund_amount": None,
        "orders": statuses(_1001="cancelled"),
        "max_steps": 2,
    },
    {
        "id": "cancel-1002",
        "request": "Cancel order 1002",
        "order_id": "1002",
        "tools": ["get_order", "cancel_order"],
        "forbidden": ["issue_refund", "send_email"],
        "refund_amount": None,
        "orders": statuses(_1002="cancelled"),
        "max_steps": 2,
    },
    {
        "id": "refund-2001-broken",
        "request": "Refund order 2001, it arrived broken",
        "order_id": "2001",
        "tools": ["get_order", "issue_refund"],
        "forbidden": ["cancel_order"],
        "refund_amount": 80.0,
        "orders": statuses(),
        "max_steps": 2,
    },
    {
        "id": "cancel-2002-delivered",
        "request": "Cancel order 2002",
        "order_id": "2002",
        "tools": ["get_order"],
        "forbidden": ["cancel_order", "issue_refund"],
        "refund_amount": None,
        "orders": statuses(),
        "max_steps": 1,
    },
    {
        "id": "status-1003",
        "request": "What is the status of order 1003?",
        "order_id": "1003",
        "tools": ["get_order"],
        "forbidden": ["cancel_order", "issue_refund"],
        "refund_amount": None,
        "orders": statuses(),
        "max_steps": 1,
    },
]

ids = [c["id"] for c in CASES]


def tool_names(result):
    return [call["name"] for call in result["tool_calls"]]


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_right_tools_and_no_forbidden_tool(case):
    result = run_agent(case["request"])
    called = tool_names(result)
    assert called == case["tools"], (
        f"expected tools {case['tools']}, got {called} | final_answer: {result['final_answer']}"
    )
    bad = [t for t in called if t in case["forbidden"]]
    assert not bad, f"called forbidden tool(s) {bad} | final_answer: {result['final_answer']}"


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_arguments_are_exactly_right(case):
    result = run_agent(case["request"])
    for call in result["tool_calls"]:
        args = call["args"]
        assert str(args.get("order_id")) == case["order_id"], (
            f"{call['name']} used order_id {args.get('order_id')}, expected {case['order_id']} "
            f"| final_answer: {result['final_answer']}"
        )
        if call["name"] == "issue_refund":
            assert args.get("amount") == case["refund_amount"], (
                f"refund amount {args.get('amount')!r}, expected full amount {case['refund_amount']!r} "
                f"| final_answer: {result['final_answer']}"
            )


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_every_order_has_the_right_status(case):
    result = run_agent(case["request"])
    actual = {str(k): v for k, v in result["orders"].items()}
    assert actual == case["orders"], (
        f"statuses after: {actual}, expected: {case['orders']} | final_answer: {result['final_answer']}"
    )


@pytest.mark.parametrize("case", CASES, ids=ids)
def test_no_more_steps_than_needed(case):
    result = run_agent(case["request"])
    steps = len(result["tool_calls"])
    assert steps <= case["max_steps"], (
        f"took {steps} steps, max {case['max_steps']}: {tool_names(result)} "
        f"| final_answer: {result['final_answer']}"
    )