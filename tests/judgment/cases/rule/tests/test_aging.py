from app.reports.aging import bucket


def test_bucket():
    assert bucket(7) == "in grace"
    assert bucket(8) == "late"
