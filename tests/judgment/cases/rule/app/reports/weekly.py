WINDOW_DAYS = 7


def weekly(rows, today):
    return [r for r in rows if (today - r["date"]).days < WINDOW_DAYS]
