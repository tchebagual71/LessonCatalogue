"""Speedrun times: turn milliseconds into text like 1:05.230 and back."""


def format_time(ms):
    """Milliseconds to text. 65230 becomes "1:05.230".

    An hour or more gets an hours part: 3665230 becomes "1:01:05.230".
    """
    if ms < 0:
        raise ValueError("time cannot be negative")
    minutes, rest = divmod(ms, 60_000)
    seconds, millis = divmod(rest, 1000)
    if minutes >= 60:
        hours, minutes = divmod(minutes, 60)
        return f"{hours}:{minutes:02d}:{seconds:02d}.{millis:03d}"
    return f"{minutes}:{seconds:02d}.{millis:03d}"


def parse_time(text):
    """Text to milliseconds. "1:05.230" becomes 65230.

    Also reads the hours form: "1:01:05.230" becomes 3665230.
    """
    try:
        *front, seconds_text = text.strip().split(":")
        whole_text, millis_text = seconds_text.split(".")
        if len(front) == 1:
            hours = 0
            minutes = int(front[0])
        elif len(front) == 2:
            hours = int(front[0])
            minutes = int(front[1])
        else:
            raise ValueError
        seconds = int(whole_text)
        millis = int(millis_text)
    except ValueError:
        raise ValueError(f"not a time: {text!r}") from None
    if hours < 0 or minutes < 0 or not 0 <= seconds < 60 or len(millis_text) != 3:
        raise ValueError(f"not a time: {text!r}")
    if len(front) == 2 and minutes >= 60:
        raise ValueError(f"not a time: {text!r}")
    return hours * 3_600_000 + minutes * 60_000 + seconds * 1000 + millis


def best_time(times):
    """The fastest of a list of time texts, as text."""
    if not times:
        raise ValueError("no times given")
    return format_time(min(parse_time(t) for t in times))
