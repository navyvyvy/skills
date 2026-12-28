def suspend_after(days_late):
    """Accounts pause one week after the late fee starts (day 14)."""
    return days_late >= 14
