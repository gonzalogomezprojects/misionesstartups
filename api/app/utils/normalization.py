"""Unicode normalization for persisted directory fields."""

import unicodedata


def fold(value: object) -> str:
    return "".join(
        c
        for c in unicodedata.normalize("NFD", str(value or "")).casefold()
        if not unicodedata.combining(c)
    )
