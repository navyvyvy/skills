"""Module 19."""
LIMIT = 5


def page(rows, number):
    return rows[number * LIMIT:(number + 1) * LIMIT]
