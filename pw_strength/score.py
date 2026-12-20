"""Password strength from measured entropy plus the patterns that break it.

Entropy alone flatters bad passwords: "Password1!" has plenty of character
classes and still falls in seconds. The penalties below are the difference
between a number that means something and a number that feels nice.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

COMMON_PASSWORDS = {
    "password", "123456", "123456789", "qwerty", "111111", "123123", "abc123",
    "password1", "iloveyou", "admin", "welcome", "monkey", "dragon", "letmein",
    "football", "master", "sunshine", "princess", "qwerty123", "1q2w3e4r",
    "محمد", "الله", "مصر", "12345678", "1234567890",
}

SEQUENCES = ["0123456789", "abcdefghijklmnopqrstuvwxyz", "qwertyuiop", "asdfghjkl", "zxcvbnm"]


@dataclass
class Result:
    score: int
    label: str
    entropy_bits: float
    guesses: float
    warnings: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "score": self.score, "label": self.label,
            "entropy_bits": round(self.entropy_bits, 1),
            "guesses": round(self.guesses),
            "warnings": self.warnings, "suggestions": self.suggestions,
        }


def _charset_size(password: str) -> int:
    size = 0
    if re.search(r"[a-z]", password):
        size += 26
    if re.search(r"[A-Z]", password):
        size += 26
    if re.search(r"\d", password):
        size += 10
    if re.search(r"[^\w\s]", password):
        size += 32
    if re.search(r"[\u0600-\u06ff]", password):
        size += 28
    if re.search(r"\s", password):
        size += 1
    return max(size, 1)


def entropy_bits(password: str) -> float:
    """Bits of entropy if the password were a random draw from its alphabet."""
    if not password:
        return 0.0
    return len(password) * math.log2(_charset_size(password))


def _has_sequence(password: str) -> bool:
    lowered = password.lower()
    for sequence in SEQUENCES:
        for size in (4, 5):
            for start in range(len(sequence) - size + 1):
                chunk = sequence[start : start + size]
                if chunk in lowered or chunk[::-1] in lowered:
                    return True
    return False


def evaluate(password: str) -> Result:
    """Score 0-4 with warnings in Arabic and concrete suggestions."""
    if not isinstance(password, str):
        raise TypeError("evaluate() expects str")
    if not password:
        return Result(0, "فاضية", 0.0, 0.0, ["كلمة السر فاضية"], ["اكتب كلمة سر"])

    bits = entropy_bits(password)
    warnings: list[str] = []
    suggestions: list[str] = []

    if password.lower() in COMMON_PASSWORDS:
        bits = min(bits, 8)
        warnings.append("دي من أشهر كلمات السر في العالم")
        suggestions.append("غيّرها — دي أول حاجة أي حد بيجربها")
    if re.fullmatch(r"(.)\1+", password):
        bits = min(bits, 6)
        warnings.append("حرف واحد مكرر")
    if _has_sequence(password):
        bits -= 12
        warnings.append("فيها تسلسل معروف زي 1234 أو qwerty")
        suggestions.append("ابعد عن التسلسلات")
    if re.fullmatch(r"\d+", password):
        bits -= 10
        warnings.append("أرقام بس")
        suggestions.append("ضيف حروف")
    if len(password) < 8:
        warnings.append("أقصر من ٨ حروف")
        suggestions.append("الطول هو أهم حاجة — ١٢ حرف أو أكتر")
    if password.lower() in {p.lower() for p in COMMON_PASSWORDS}:
        pass

    bits = max(0.0, bits)
    guesses = 2 ** bits
    if bits < 28:
        score, label = 0, "ضعيفة جدا"
    elif bits < 40:
        score, label = 1, "ضعيفة"
    elif bits < 60:
        score, label = 2, "متوسطة"
    elif bits < 80:
        score, label = 3, "قوية"
    else:
        score, label = 4, "قوية جدا"

    if not warnings and len(password) < 12:
        suggestions.append("لو زوّدت حرفين تبقى أحسن")
    return Result(score, label, bits, guesses, warnings, suggestions)
