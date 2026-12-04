"""A FIFO queue stored as one UTF-8 name per line."""

from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


@contextmanager
def locked(path: Path):
    # Keep the lock on a stable file even when take() replaces queue.txt.
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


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
    with locked(path), path.open("a+", encoding="utf-8") as queue:
        queue.seek(0)
        ticket = sum(1 for _ in queue) + 1
        queue.write(f"{name}\n")
    return ticket


def take(path: str | Path) -> str:
    """Remove and return the oldest name."""
    path = Path(path)
    with locked(path):
        try:
            names = path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            raise LookupError("empty") from None
        if not names:
            raise LookupError("empty")

        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=path.parent, delete=False
            ) as queue:
                temporary = Path(queue.name)
                queue.writelines(f"{name}\n" for name in names[1:])
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return names[0]
