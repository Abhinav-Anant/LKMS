"""Which dates the school works. The one place staffing asks, so holidays can be plugged in here."""

from datetime import timedelta


def is_working_day(day):
    return day.weekday() != 6


def working_days(start, end):
    days = (start + timedelta(days=i) for i in range((end - start).days + 1))
    return [d for d in days if is_working_day(d)]
