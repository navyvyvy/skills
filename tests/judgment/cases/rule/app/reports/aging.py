def bucket(days_late):
    """First bucket is the period without a fee."""
    if days_late <= 7:
        return "in grace"
    if days_late <= 30:
        return "late"
    return "very late"
