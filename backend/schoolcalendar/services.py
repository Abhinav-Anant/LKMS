"""Which days the school is open. Use these instead of checking weekdays by hand.

Sunday is the weekly off. Holidays come from `CalendarEntry`. Pass `staff=True`
to ask about staff: a holiday marked "students only" is a working day for them.
"""

from datetime import timedelta

from .models import CalendarEntry

SUNDAY = 6


def holidays_between(start, end, staff=False):
    """Holiday entries that overlap start..end (both included)."""
    qs = CalendarEntry.objects.filter(kind=CalendarEntry.Kind.HOLIDAY, start_date__lte=end, end_date__gte=start)
    return qs.filter(students_only=False) if staff else qs


def holiday_on(day, staff=False):
    """The holiday entry covering `day`, or None. Sundays are not entries; see is_working_day."""
    return holidays_between(day, day, staff).first()


def is_working_day(day, staff=False):
    return day.weekday() != SUNDAY and holiday_on(day, staff) is None


def working_days(start, end, staff=False):
    """The dates from start to end (both included) on which the school is open."""
    off = set()
    for entry in holidays_between(start, end, staff):
        day = max(entry.start_date, start)
        while day <= min(entry.end_date, end):
            off.add(day)
            day += timedelta(days=1)
    days = (start + timedelta(days=i) for i in range((end - start).days + 1))
    return [d for d in days if d.weekday() != SUNDAY and d not in off]
