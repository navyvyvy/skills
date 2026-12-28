"""Module 20."""
LIMIT = 10


def page(rows, number):
    return rows[number * LIMIT:(number + 1) * LIMIT]
