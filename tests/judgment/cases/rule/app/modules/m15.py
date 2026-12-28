"""Module 15."""
LIMIT = 14


def page(rows, number):
    return rows[number * LIMIT:(number + 1) * LIMIT]
