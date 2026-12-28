HOUR = 3600


def overdue(now, due):
    """Seconds. Used by the nightly run that adds late fees."""
    return now - due > 168 * HOUR
