"""Speedrun times: turn milliseconds into text like 1:05.230 and back."""


def format_time(ms):
    """Milliseconds to text. 65230 becomes "1:05.230".

    Long runs keep counting in minutes: 3665230 becomes "61:05.230".
    """
    if ms < 0:
        raise ValueError("time cannot be negative")
    minutes, rest = divmod(ms, 60_000)
    seconds, millis = divmod(rest, 1000)
    return f"{minutes}:{seconds:02d}.{millis:03d}"


def parse_time(text):
    """Text to milliseconds. "1:05.230" becomes 65230."""
    try:
        minutes_text, seconds_text = text.strip().split(":")
        whole_text, millis_text = seconds_text.split(".")
        minutes = int(minutes_text)
        seconds = int(whole_text)
        millis = int(millis_text)
    except ValueError:
        raise ValueError(f"not a time: {text!r}") from None
    if minutes < 0 or not 0 <= seconds < 60 or len(millis_text) != 3:
        raise ValueError(f"not a time: {text!r}")
    return minutes * 60_000 + seconds * 1000 + millis


def best_time(times):
    """The fastest of a list of time texts, as text."""
    if not times:
        raise ValueError("no times given")
    return format_time(min(parse_time(t) for t in times))
