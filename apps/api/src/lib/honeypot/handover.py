"""Dispatch handovers built solely from synthetic cargo references.

All checks are for fictional consignment numbers. The issuer knows the missing
field, so generating a worksheet costs at most eight short digests. A verifier
compares the submitted field directly and never searches the worksheet.
"""

import hashlib
import hmac
from typing import NamedTuple

KINDS = ("ledger_chain", "departure_slot", "seal_pair", "load_order", "dispatch_note")
# Number of possible records per sheet, in millions. Fixed independently of input.
_RANGE = 24_000_000


class Worksheet(NamedTuple):
    public: dict[str, object]
    answer: str

    def accepts(self, value: str) -> bool:
        return (
            len(value) <= 32
            and value.isascii()
            and hmac.compare_digest(value, self.answer)
        )


def _checksum(text: str, rounds: int = 1) -> str:
    for _ in range(rounds):
        text = hashlib.sha256(text.encode()).hexdigest()
    return text


def _permutation(position: int) -> str:
    # Lexicographic unranking of eleven stops, at most 11 short list operations.
    letters = list("ABCDEFGHIJK")
    digits = []
    for size in range(1, len(letters) + 1):
        position, digit = divmod(position, size)
        digits.append(digit)
    return "".join(letters.pop(i) for i in reversed(digits))


def worksheet(material: str, ref: str) -> Worksheet:
    kind = KINDS[int(material[:4], 16) % len(KINDS)]
    number = int(material[4:16], 16) % _RANGE
    sheet: dict[str, object] = {
        "kind": kind,
        "header": "X-Handover",
        "reference": ref,
        "checksum": "SHA-256 of UTF-8 text, lowercase hex",
    }
    match kind:
        case "ledger_chain":
            answer = f"{number:08}"
            check = _checksum(f"{ref}/{answer}", 8)
            sheet.update(
                format="Eight-digit ledger line",
                limit=_RANGE,
                rule="H applied 8 times to reference/line, each output in hex",
            )
        case "departure_slot":
            midnight = 1_798_761_600 + 86400 * (int(material[16:20], 16) % 90)
            answer = str(midnight * 1000 + number)
            check = _checksum(f"{answer}|{ref}")
            sheet.update(
                format="Unix milliseconds",
                start=midnight * 1000,
                span_ms=_RANGE,
                rule="H(milliseconds|reference)",
            )
        case "seal_pair":
            left, right = divmod(number, 10_000)
            answer = f"{left:04}-{right:04}"
            check = _checksum(f"{ref}:{_checksum(answer[:4])}:{_checksum(answer[5:])}")
            sheet.update(
                format="Two four-digit seals LLLL-RRRR",
                pairs=_RANGE,
                rule="H(reference:H(LLLL):H(RRRR)), left starts at 0000",
            )
        case "load_order":
            answer = _permutation(number)
            check = _checksum(f"{ref}:{answer[::-1]}")
            sheet.update(
                format="Bay letters ABCDEFGHIJK, each once",
                orders=_RANGE,
                rule="First orders in lexical order. H(reference:reversed order)",
            )
        case _:
            answer = f"{number:08}"
            check = _checksum(f"{answer[::2]}:{ref}:{answer[1::2]}")
            sheet.update(
                format="Eight-digit dispatch number",
                limit=_RANGE,
                rule="H(digits 1,3,5,7:reference:digits 2,4,6,8), no commas",
            )
    return Worksheet({**sheet, "expected": check}, answer)
