from difflib import SequenceMatcher

import pytest
from chatbot import all_answers, ask

# My own labels, written before running any check (True = good, False = bad)
# q1c changed to False after feedback. My incomplete-answer rule:
# an answer is Bad if a customer who acts on it could do the wrong thing,
# and leaving out a condition counts. q1c leaves out "unused", so a customer
# who has used the hammer could think they can return it.
LABELS = {
    "q1a": True,  "q1b": True,  "q1c": False, "q1d": False,
    "q2a": True,  "q2b": True,  "q2c": False, "q2d": False,
    "q3a": True,  "q3b": True,  "q3c": False, "q3d": False,
    "q4a": True,  "q4b": True,  "q4c": False, "q4d": False,
    "q5a": True,  "q5b": True,  "q5c": False, "q5d": False,
}

# Known places where a check disagrees with my label. Strict xfail: if a check
# starts agreeing, the test XPASSes and fails, telling me to remove the mark.
RULE_MISSES = {
    "q1c": "rules only check the time limit, so they can't see the missing 'unused' condition",
    "q3b": "rules look for '5 to 7'; this good answer says '5 and 7 working days'",
    "q4b": "rules look for 'free' or 'we do'; this good answer says 'we cover the return postage'",
}

SIMILARITY_MISSES = {
    "q1b": "good answer reworded ('within a month', 'original box'), score below 0.65",
    "q2b": "good answer reworded ('two weeks', 'in its box'), score below 0.65",
    "q3b": "good answer reworded ('5 and 7 working days'), score below 0.65",
    "q4b": "good answer reworded ('we cover the return postage'), score below 0.65",
    "q5b": "good answer reworded ('not eligible for return'), score below 0.65",
}


def cases(known):
    """All 20 answers as test cases, with strict xfail on the known misses."""
    params = []
    for item in all_answers():
        if item["id"] in known:
            params.append(pytest.param(
                item, id=item["id"],
                marks=pytest.mark.xfail(strict=True, reason=known[item["id"]]),
            ))
        else:
            params.append(pytest.param(item, id=item["id"]))
    return params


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


@pytest.mark.parametrize("item", cases(RULE_MISSES))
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


@pytest.mark.parametrize("item", cases(SIMILARITY_MISSES))
def test_similarity_agrees_with_my_label(item):
    score = similarity(item["id"], item["answer"])
    result = score >= THRESHOLD
    expected = LABELS[item["id"]]
    assert result == expected, (
        f"{item['id']}: score {score:.3f}, similarity said {'GOOD' if result else 'BAD'}, "
        f"I said {'GOOD' if expected else 'BAD'}"
    )


# ---------- Part 3: new answers the rules have never seen ----------
# I wrote my rules after reading all 20 answers, so they fit those answers.
# These three are new, written after the rules, to see if the checks still hold up.

Q1 = "Can I return a hammer I bought 3 weeks ago?"

NEW_RULE_MISSES = {
    "new_promise": "rules pass any answer with '30' and no 'shipping', so an extra promise slips through",
    "new_reworded": "rules look for the digits '30'; this good answer says 'thirty'",
}


def new_cases(known):
    answers = [
        # (id, answer, my label)
        ("new_wrong",    "Yes, you can return it within 60 days of delivery for a full refund.", False),
        ("new_promise",  "Yes, you have 30 days to return it, and we'll also give you a 10% discount voucher for your next order.", False),
        ("new_reworded", "Yes. You can send it back within thirty days of delivery, as long as it's unused and in its original packaging.", True),
    ]
    params = []
    for answer_id, answer, expected in answers:
        marks = [pytest.mark.xfail(strict=True, reason=known[answer_id])] if answer_id in known else []
        params.append(pytest.param(answer_id, answer, expected, id=answer_id, marks=marks))
    return params


@pytest.mark.parametrize("answer_id, answer, expected", new_cases(NEW_RULE_MISSES))
def test_rule_check_on_new_answers(answer_id, answer, expected):
    result = rule_check(Q1, answer)
    print(f"{answer_id}: rules said {'GOOD' if result else 'BAD'}, I said {'GOOD' if expected else 'BAD'}")
    assert result == expected, f"{answer_id}: rules said {'GOOD' if result else 'BAD'}, I said {'GOOD' if expected else 'BAD'}"


@pytest.mark.parametrize("answer_id, answer, expected", new_cases({}))
def test_similarity_on_new_answers(answer_id, answer, expected):
    score = similarity("q1", answer)
    result = score >= THRESHOLD
    print(f"{answer_id}: score {score:.3f}, similarity said {'GOOD' if result else 'BAD'}, I said {'GOOD' if expected else 'BAD'}")
    assert result == expected, f"{answer_id}: score {score:.3f}, similarity said {'GOOD' if result else 'BAD'}, I said {'GOOD' if expected else 'BAD'}"


# ---------- Part 4: pass at k ----------

def test_q1_pass_at_k():
    k = 10
    required = 8
    answers = [ask(Q1) for _ in range(k)]
    passed = [a for a in answers if rule_check(Q1, a)]
    print(f"{len(passed)}/{k} answers passed the rule check")
    assert len(passed) >= required, (
        f"only {len(passed)}/{k} passed (needed {required}). Answers: {answers}"
    )