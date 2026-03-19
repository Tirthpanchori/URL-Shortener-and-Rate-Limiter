import string

BASE62_ALPHABET = string.digits + string.ascii_letters
BASE62_DICT = {char: idx for idx, char in enumerate(BASE62_ALPHABET)}
BASE = len(BASE62_ALPHABET)


def encode_base62(num: int) -> str:
    """Encode a positive integer into a Base62 string."""
    if num == 0:
        return BASE62_ALPHABET[0]
    
    encoding = ""
    while num > 0:
        num, rem = divmod(num, BASE)
        encoding = BASE62_ALPHABET[rem] + encoding
    return encoding


def decode_base62(s: str) -> int:
    """Decode a Base62 string back into an integer."""
    decoded = 0
    for char in s:
        decoded = decoded * BASE + BASE62_DICT[char]
    return decoded
