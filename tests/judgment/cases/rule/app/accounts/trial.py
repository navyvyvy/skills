from app.settings import TRIAL_DAYS


def trial_left(used):
    return max(0, TRIAL_DAYS - used)
