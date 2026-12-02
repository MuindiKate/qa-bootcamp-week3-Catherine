import pytest
from profile_validator import is_notified


@pytest.mark.parametrize("user, expected", [
    # kat: notifications turned on
    ({"id": 1, "username": "kat", "settings": {"notifications": True}}, True),
    # jordyn: settings exist, notifications missing
    ({"id": 2, "username": "jordyn", "settings": {}}, False),
    # gallanger: no settings at all
    ({"id": 3, "username": "gallanger"}, False),
    # my case: turned off on purpose
    ({"id": 4, "username": "amani", "settings": {"notifications": False}}, False),
    # my case: bad data, a string instead of a boolean
    ({"id": 5, "username": "wanjiru", "settings": {"notifications": "yes"}}, False),
], ids=["kat-on", "jordyn-missing-key", "gallanger-no-settings", "turned-off", "string-not-bool"])
def test_is_notified(user, expected):
    assert is_notified(user) is expected