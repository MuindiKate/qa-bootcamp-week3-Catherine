# Port of src/profile-validator.ts (Week 2, Day 6) to Python.
# Rule: a user is notified only if settings.notifications is explicitly True.
# A missing settings object or a missing notifications key means "not notified".


def is_notified(user: dict) -> bool:
    # TS: user.settings?.notifications ?? false
    settings = user.get("settings") or {}
    return settings.get("notifications", False) is True


users = [
    # notifications turned on
    {"id": 1, "username": "kat", "settings": {"notifications": True}},
    # settings exist, but notifications is missing
    {"id": 2, "username": "jordyn", "settings": {}},
    # no settings at all
    {"id": 3, "username": "gallanger"},
]

if __name__ == "__main__":
    for user in users:
        print(f"{user['username']}: {is_notified(user)}")
