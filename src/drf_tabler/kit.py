"""What is particular to Tabler."""

from collections.abc import Callable
from typing import Any

# Option: its default and the values that it can have
OPTIONS: dict[str, tuple[Any, tuple[str, ...]]] = {}


def stylesheet(option: Callable[[str], Any]) -> str:
    return "drf_tabler/css/tabler.css"
