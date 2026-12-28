from datetime import timedelta

from app.settings import GRACE_DAYS


def fee_starts(due):
    return due + timedelta(days=GRACE_DAYS)
