from datetime import timedelta


def last_notice(due):
    """Sent the day before the late fee starts."""
    return due + timedelta(days=6)
