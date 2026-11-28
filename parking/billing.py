"""
Parking fee calculation helpers.

Rules:
  - Rs. 20 for the first hour
  - Rs. 10 for every additional hour
  - Part of an hour counts as a full hour
  - Maximum charge capped at Rs. 100
"""

import math
from decimal import Decimal


FIRST_HOUR_FEE = Decimal('20')
ADDITIONAL_HOUR_FEE = Decimal('10')
MAX_FEE = Decimal('100')


def calculate_parking_fee(entry_time, exit_time):
    """
    Compute the parking fee between entry_time and exit_time.

    Returns a Decimal amount in rupees, never exceeding MAX_FEE.
    """
    if exit_time < entry_time:
        raise ValueError('Exit time cannot be earlier than entry time.')

    duration_seconds = (exit_time - entry_time).total_seconds()
    # Any stay under one hour still pays the first-hour rate
    hours = max(1, math.ceil(duration_seconds / 3600))

    fee = FIRST_HOUR_FEE + (ADDITIONAL_HOUR_FEE * (hours - 1))
    return min(fee, MAX_FEE)
