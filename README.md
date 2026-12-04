# QA Bootcamp: Week 3 starter

This is your starting point for Week 3. Create your own copy with **Use this template**, then clone your copy.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | Your SQL queries go here. |
| `python_basics/` | Your Python practice scripts go here. |
| `src/` | Code you will test: `chatbot/` (a returns-policy chatbot) and `agent/` (a customer-support agent). Treat both as black boxes: test them through their functions and don't read their code. |
| `tests/` | Your pytest tests. `test_setup.py` checks your environment is ready. |

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Run the tests

```bash
pytest
```

You should see `1 passed`. Because `pytest.ini` puts `src` on the path, your tests can import the code directly:

```python
from chatbot import ask, all_answers
from agent import run_agent
```


## Day 12: SQL data checks and Python basics

### SQL (`sql/data-quality.sql`)
Queries against `data/shop.db` that return the rows breaking each rule (0 rows = rule holds):
- Rule 1, orders with a customer that exists: **broken** (3 orders point to missing customers)
- Rule 2, unique customer emails: **broken** (2 emails used twice)
- Rule 3, quantity of at least 1: **broken** (4 items with 0 or negative quantity)
- Rule 4, no negative stock: **holds** (proved with a looser `stock < 10` check)
- Rule 5, every order has items: **broken** (2 orders with no items)
- Stretch, order totals vs items: order 57 is 10.00 higher than its items

Run them in DBeaver connected to `data/shop.db`. Read only, no INSERT/UPDATE/DELETE.

### Python
- `python_basics/`: code-along files for dictionaries, functions and conditionals
- `src/profile_validator.py`: Python port of my Week 2 TypeScript profile validator

Run with:

```
source venv/Scripts/activate
py python_basics/dictionaries.py
py src/profile_validator.py
```

## Day 13: pytest

### How to run
```
source venv/Scripts/activate
pip install requests
pytest -v
```
Run one file: `pytest tests/test_api.py -v`

### What each test file covers
- `tests/test_pytest_basics.py`: code-along from the pytest video (asserts, `pytest.raises`, parametrize). Uses `src/basics.py`.
- `tests/test_profile_validator.py`: one parametrized test for `is_notified`, covering 5 cases (yesterday's 3 users, notifications turned off, and a string instead of a boolean).
- `tests/test_api.py`: `GET /products` returns 200 with a total above 0, and the first product has a name and a valid price.
- `tests/test_cart.py`: uses the `cart` fixture. Adding a product works, and a missing quantity returns 422.
- `tests/test_shop_data.py`: uses the read-only `db` fixture to turn the SQL rules into tests.
- `tests/conftest.py`: the `cart` fixture (creates a cart, deletes it afterwards even if the test fails) and the `db` fixture (opens `data/shop.db` read-only, closes it afterwards).

### Tests that fail on purpose
4 tests in `test_shop_data.py` fail because the data in shop.db breaks the rules. These are real product problems, not broken tests:
- orders with missing customers (3)
- duplicate emails (2)
- quantities below 1 (4)
- orders with no items (2)

`test_no_product_has_negative_stock` passes.

The API tests depend on the shared practice site. A timeout there is an environment problem.

## Day 14: AI testing and evaluation

### How to run
- `pytest` runs the regression tests in `tests/`
- `pytest experiments/` runs today's chatbot experiments (they're kept separate on purpose)

### What's new
- `experiments/test_chatbot_rules.py`: my own good/bad labels for all 20 chatbot answers, a key-phrase `rule_check`, a difflib similarity check (threshold 0.65) and a pass-at-k test for question 1 (8 out of 10 must pass). Failures here show where a check disagrees with my labels.
- `tests/test_agent.py`: regression tests for the mock support agent. Expected values come from the agent's rules, not from its output. Four checks per request: right tools (and no forbidden ones), exact arguments, final order statuses, and number of steps.

### Tests that fail on purpose
- `tests/test_agent.py`: 10 failures from real agent defects:
  - cancel 1002 takes 6 steps, with extra lookups and emails
  - refund 2001 sends the amount as the string `'80'`
  - cancel 2002 (delivered) issues a 55.0 refund instead of refusing
  - a status question about 1003 cancels the order
- `tests/test_shop_data.py`: 4 failures from bad data in shop.db (from Day 13)
- `experiments/`: 8 disagreements between my checks and my labels (all on correct paraphrases), and the pass-at-k test passes or fails depending on the run

## Day 15: Week 3 capstone

### Areas tested
- **B, shop database** (`tests/test_capstone_db.py`): 5 of my own integrity rules, run as one parametrized test against the read-only `db` fixture: order totals match their items, every item points to a real product, prices are above zero, emails have a valid shape, and no order is created before its customer signed up.
- **C, support agent** (`tests/test_capstone_agent.py`): requests the rules forbid (refunding a delivered order with no fault, refunding a pending order, cancelling a delivered order) must change nothing, and valid cancel requests worded the way a real customer would write them should still work.
- I left out **A, the API**, because the shared practice site has been unreliable, and I already test it in `test_api.py` and `test_cart.py`.

### How to run
```
source venv/Scripts/activate      # Windows Git Bash
pip install -r requirements.txt
pytest -rx                        # regression suite; -rx shows why each xfail is expected
pytest experiments/               # Thursday's chatbot experiments, kept separate on purpose
```
Expected result: **40 passed, 17 xfailed, 0 failed.**

### Tests expected to fail (strict xfail)
Every known defect is marked `xfail(strict=True)` with a reason saying what's wrong and how I found it:
- **Data (5):** orders with missing customers, duplicate emails, quantities below 1, orders with no items (`test_shop_data.py`), and order 57's total not matching its items (`test_capstone_db.py`).
- **Agent (12):** cancel 1002 takes 6 steps; refund 2001 sends the amount as the string `'80'`; cancel 2002 issues a refund instead of refusing; a status question cancels 1003 (`test_agent.py`); reworded valid cancels get "Sorry, I can't help with that." (`test_capstone_agent.py`).

With `strict=True`, if a marked test starts passing, pytest reports it as a failure (XPASS strict), so as soon as a defect is fixed, the run goes red and tells me to check the fix and remove the mark, instead of the test quietly passing.

### Environment
The API and cart tests call the shared practice site. If it can't be reached at all, they're **skipped** with a reason, not failed, because that's an environment problem. A wrong status code or wrong data still fails normally.