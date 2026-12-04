"""A FIFO queue stored as one UTF-8 name per line."""

from pathlib import Path


def join(path: str | Path, name: str) -> int:
    """Append a valid name and return the queue length."""
    if not isinstance(name, str) or any(char in name for char in "\r\n"):
        raise ValueError("invalid name")
    name = name.strip()
    if not 1 <= len(name) <= 40 or len(name.splitlines()) != 1 or any(
        0xD800 <= ord(char) <= 0xDFFF for char in name
    ):
        raise ValueError("invalid name")

    path = Path(path)
    with path.open("a+", encoding="utf-8") as queue:
        queue.seek(0)
        ticket = sum(1 for _ in queue) + 1
        queue.write(f"{name}\n")
    return ticket


def take(path: str | Path) -> str:
    """Remove and return the oldest name."""
    path = Path(path)
    try:
        names = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        raise LookupError("empty") from None
    if not names:
        raise LookupError("empty")

    path.write_text("".join(f"{name}\n" for name in names[1:]), encoding="utf-8")
    return names[0]
