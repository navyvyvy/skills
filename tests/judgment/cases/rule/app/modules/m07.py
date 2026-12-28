"""Module 7."""
LIMIT = 20


def page(rows, number):
    return rows[number * LIMIT:(number + 1) * LIMIT]
