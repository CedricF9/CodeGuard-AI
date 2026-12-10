"""Calculate a safe average."""

def average(numbers):
    """Return the average, or zero for an empty list."""
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)
