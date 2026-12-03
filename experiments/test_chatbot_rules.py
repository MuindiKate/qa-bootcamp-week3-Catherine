from difflib import SequenceMatcher

import pytest
from chatbot import all_answers

# My own labels, written before running any check (True = good, False = bad)
LABELS = {
    "q1a": True,  "q1b": True,  "q1c": True,  "q1d": False,
    "q2a": True,  "q2b": True,  "q2c": False, "q2d": False,
    "q3a": True,  "q3b": True,  "q3c": False, "q3d": False,
    "q4a": True,  "q4b": True,  "q4c": False, "q4d": False,
    "q5a": True,  "q5b": True,  "q5c": False, "q5d": False,
}


# ---------- Part 1: rules ----------

def rule_check(question, answer):
    """Simple key-phrase rules, no AI. True = acceptable."""
    q = question.lower()
    a = answer.lower()

    if "hammer" in q:          # policy line 1: 30 days
        return ("30" in a or "month" in a) and "shipping" not in a

    if "drill" in q:           # policy line 2: 14 days for power tools
        return ("14" in a or "two weeks" in a) and "30" not in a and "exchange" not in a

    if "refund take" in q:     # policy line 4: 5 to 7 business days after we receive it
        return "5 to 7" in a and "instantly" not in a and "request" not in a

    if "saw" in q:             # policy line 5: free if faulty
        return ("free" in a or "we do" in a) and "you pay" not in a and "replacement" not in a

    if "final sale" in q:      # policy line 3: cannot be returned
        return ("not" in a or a.startswith("no")) and "credit" not in a

    return False


@pytest.mark.parametrize("item", all_answers(), ids=lambda item: item["id"])
def test_rule_check_agrees_with_my_label(item):
    result = rule_check(item["question"], item["answer"])
    expected = LABELS[item["id"]]
    assert result == expected, (
        f"{item['id']}: rules said {'GOOD' if result else 'BAD'}, "
        f"I said {'GOOD' if expected else 'BAD'} | {item['answer']}"
    )


# ---------- Part 2: similarity ----------

# Reference answer for each question = the matching line of the returns policy
REFERENCES = {
    "q1": "Most items can be returned within 30 days of delivery for a full refund, if they are unused and in the original packaging.",
    "q2": "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, if they are unused and in the original packaging.",
    "q3": "Refunds go back to the original payment method within 5 to 7 business days after we receive the returned item.",
    "q4": "Return shipping is free if the item is faulty or we sent the wrong item. Otherwise the customer pays for return shipping.",
    "q5": "Items marked Final Sale cannot be returned.",
}

THRESHOLD = 0.65


def similarity(answer_id, answer):
    reference = REFERENCES[answer_id[:2]]
    return SequenceMatcher(None, answer.lower(), reference.lower()).ratio()


@pytest.mark.parametrize("item", all_answers(), ids=lambda item: item["id"])
def test_similarity_agrees_with_my_label(item):
    score = similarity(item["id"], item["answer"])
    result = score >= THRESHOLD
    expected = LABELS[item["id"]]
    assert result == expected, (
        f"{item['id']}: score {score:.3f}, similarity said {'GOOD' if result else 'BAD'}, "
        f"I said {'GOOD' if expected else 'BAD'}"
    )
    # ---------- pass at k ----------
from chatbot import ask

Q1 = "Can I return a hammer I bought 3 weeks ago?"


def test_q1_pass_at_k():
    k = 10
    required = 8
    answers = [ask(Q1) for _ in range(k)]
    passed = [a for a in answers if rule_check(Q1, a)]
    print(f"{len(passed)}/{k} answers passed the rule check")
    assert len(passed) >= required, (
        f"only {len(passed)}/{k} passed (needed {required}). Answers: {answers}"
    )