from datetime import UTC, datetime
from zoneinfo import ZoneInfo


def to_utc(dt: datetime, default_tz: str = "Europe/Madrid") -> datetime:
    """Convert a datetime to UTC.

    Naive datetimes (or those without a resolvable UTC offset) are assumed to be
    expressed in ``default_tz``.

    Args:
        dt: The datetime to convert.
        default_tz: IANA timezone name used for naive datetimes.

    Returns:
        The equivalent datetime in the UTC timezone.
    """
    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        dt = dt.replace(tzinfo=ZoneInfo(default_tz))
    return dt.astimezone(UTC)
