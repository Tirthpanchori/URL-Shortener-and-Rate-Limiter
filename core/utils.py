"""
Base62 encoding for short codes.

Why base62 and not random strings?
  - Short codes derived from the database auto-increment ID are guaranteed unique
    with zero collision risk — no "try another random string" retry loop needed.
  - Base62 uses [0-9A-Za-z] — URL-safe, no special characters.
  - ID 1 → "1", ID 1000000 → "4c92", ID 999999999 → "15FTGf"  (always compact)

The trade-off: codes are sequential, so you can enumerate them in order.
For a resume project this is fine.  In production you'd XOR the ID with a
secret salt before encoding to break the sequential pattern.
"""

CHARSET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BASE = 62


def encode(num: int) -> str:
    """Encode a positive integer to a base62 string."""
    if num <= 0:
        raise ValueError("ID must be a positive integer")
    result = []
    while num:
        result.append(CHARSET[num % BASE])
        num //= BASE
    return "".join(reversed(result))


def decode(code: str) -> int:
    """Decode a base62 string back to its integer ID."""
    num = 0
    for char in code:
        num = num * BASE + CHARSET.index(char)
    return num