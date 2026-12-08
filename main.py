"""BTC Tomorrow: Sharpest Price Call Wins.

Writes a single fixed two-sentence BTC call for tomorrow to
``entry.txt`` in the output directory given by MAKEFUN_OUTPUT_DIR
(fallback ``/output``).

The call is long toward $50,000, driven by the AI-sector statement
that sparked Sunday's 7% rebound and the resulting short covering
into the $48,700 high, and it is dead on a daily close below the
December 7 low of $45,850.  Deterministic, stdlib only, no network.
"""

import os
import re
import sys

LINE = (
    "BTC pushes toward $50,000 tomorrow as the AI-sector statement "
    "that sparked Sunday's 7% rebound keeps shorts covering into "
    "the $48,700 high. Call dead on a daily close below $45,850, "
    "the December 7 low."
)

MIN_CHARS = 1
MAX_CHARS = 400


def sentence_count(text: str) -> int:
    """Count sentences by splitting on sentence-ending punctuation."""
    parts = [p for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p]
    return len(parts)


def validate(text: str) -> None:
    """Validate the entry text against the competition gate."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"entry length {len(text)} chars outside gate "
            f"{MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if text != text.strip() + "\n":
        raise ValueError("entry must have no leading/trailing whitespace "
                         "except a single trailing newline")
    if not text.endswith("\n") or text.endswith("\n\n"):
        raise ValueError("entry must end with exactly one trailing newline")
    body = text[:-1]
    if sentence_count(body) not in (1, 2):
        raise ValueError("entry must be one or two sentences")
    # No control characters at all in the body (newline is only the
    # single trailing terminator, already stripped above).
    for ch in body:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            raise ValueError(f"control character U+{ord(ch):04X} in entry")
    # The call must name both a price target and an invalidation price.
    if len(re.findall(r"\$\d[\d,]*", body)) < 2:
        raise ValueError("entry must name a target price and an "
                         "invalidation price")
    body.encode("utf-8")  # raises if not valid UTF-8-encodable text


def main() -> int:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    text = LINE + "\n"
    validate(text)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    # Re-read the written file and re-validate it.
    with open(path, "r", encoding="utf-8") as fh:
        written = fh.read()
    if written != text:
        raise ValueError("written entry.txt does not match the entry text")
    validate(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
