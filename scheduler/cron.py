from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .errors import ValidationError


class CronSchedule:
    """Small cron parser for minute-level schedules.

    Supports five fields: minute, hour, day-of-month, month, day-of-week.
    Field syntax supports "*", "*/n", comma lists, ranges, and single values.
    """

    def __init__(self, expression: str) -> None:
        fields = expression.split()
        if len(fields) != 5:
            raise ValidationError("Cron expression must contain five fields")
        self.minutes = _parse_field(fields[0], 0, 59)
        self.hours = _parse_field(fields[1], 0, 23)
        self.days = _parse_field(fields[2], 1, 31)
        self.months = _parse_field(fields[3], 1, 12)
        self.weekdays = _parse_field(fields[4], 0, 6)

    def next_after(self, value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        cursor = value.astimezone(timezone.utc).replace(second=0, microsecond=0) + timedelta(minutes=1)
        limit = cursor + timedelta(days=366)
        while cursor <= limit:
            if self.matches(cursor):
                return cursor
            cursor += timedelta(minutes=1)
        raise ValidationError("Cron expression did not produce a run time within one year")

    def matches(self, value: datetime) -> bool:
        weekday = (value.weekday() + 1) % 7
        return (
            value.minute in self.minutes
            and value.hour in self.hours
            and value.day in self.days
            and value.month in self.months
            and weekday in self.weekdays
        )


def next_run(expression: str, after: datetime) -> datetime:
    return CronSchedule(expression).next_after(after)


def _parse_field(text: str, minimum: int, maximum: int) -> set[int]:
    values: set[int] = set()
    for part in text.split(","):
        part = part.strip()
        if not part:
            raise ValidationError("Cron field contains an empty segment")
        step = 1
        if "/" in part:
            part, step_text = part.split("/", 1)
            step = int(step_text)
            if step < 1:
                raise ValidationError("Cron step must be positive")
        if part == "*":
            start, end = minimum, maximum
        elif "-" in part:
            start_text, end_text = part.split("-", 1)
            start, end = int(start_text), int(end_text)
        else:
            start = end = int(part)
        if start < minimum or end > maximum or start > end:
            raise ValidationError("Cron field is out of range")
        values.update(range(start, end + 1, step))
    return values
