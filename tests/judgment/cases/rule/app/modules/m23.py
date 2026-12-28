"""Module 23."""
LIMIT = 7


def page(rows, number):
    return rows[number * LIMIT:(number + 1) * LIMIT]
