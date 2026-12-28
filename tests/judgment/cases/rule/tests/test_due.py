from datetime import date

from app.invoices.due import fee_starts


def test_fee_starts():
    assert fee_starts(date(2026, 3, 1)) == date(2026, 3, 8)
