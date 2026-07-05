from __future__ import annotations

import random

from .errors import ValidationError


def validate_retry_policy(strategy: str, max_attempts: int, base_delay_seconds: int, max_delay_seconds: int) -> None:
    if strategy not in {"fixed", "linear", "exponential"}:
        raise ValidationError("Retry strategy must be fixed, linear, or exponential")
    if max_attempts < 1:
        raise ValidationError("max_attempts must be at least 1")
    if base_delay_seconds < 0 or max_delay_seconds < 0:
        raise ValidationError("Retry delays must be non-negative")
    if max_delay_seconds and base_delay_seconds > max_delay_seconds:
        raise ValidationError("base_delay_seconds cannot exceed max_delay_seconds")


def compute_delay_seconds(policy: dict, next_attempt: int) -> int:
    base = int(policy["base_delay_seconds"])
    maximum = int(policy["max_delay_seconds"])
    strategy = policy["strategy"]
    if strategy == "fixed":
        delay = base
    elif strategy == "linear":
        delay = base * max(1, next_attempt - 1)
    elif strategy == "exponential":
        delay = base * (2 ** max(0, next_attempt - 2))
    else:
        raise ValidationError("Unknown retry strategy")
    if maximum:
        delay = min(delay, maximum)
    jitter_percent = int(policy.get("jitter_percent") or 0)
    if jitter_percent:
        spread = delay * jitter_percent / 100
        delay = max(0, round(random.uniform(delay - spread, delay + spread)))
    return int(delay)
