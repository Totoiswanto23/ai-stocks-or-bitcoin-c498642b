"""Write one line calling AI stocks vs Bitcoin over the next year.

The bounty allows 1-180 characters on a single line, committing to one
side and saying why. The program validates that gate strictly before
writing ``entry.txt`` into the directory named by
``MAKEFUN_OUTPUT_DIR`` (default ``/output``), so a malformed edit to
``ENTRY`` fails loudly here instead of being rejected by the checker.
"""

import os
import unicodedata
from pathlib import Path

MIN_CHARS = 1
MAX_CHARS = 180

# The line must commit to a winner, not merely mention both assets.
# Mentioning the losing side in the reasoning is fine; what matters is
# that exactly one of these verdict phrases opens the call.
VERDICTS = ("Bitcoin wins", "AI stocks win")

ENTRY = (
    "Bitcoin wins the next year: AI stocks priced for perfection must "
    "survive every earnings season; Bitcoin needs only one sure thing "
    "— governments spending."
)


def validate(entry: str) -> str:
    """Return ``entry`` unchanged if it fits the bounty gate.

    Checks, in order: type, length, single-line printable text with no
    stray whitespace, a committed verdict, and a stated reason. Any
    failure is a programming error in this file, so raise rather than
    write an entry the checker would reject.
    """
    if not isinstance(entry, str):
        raise TypeError(f"entry must be str, got {type(entry).__name__}")
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(entry)}"
        )
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "  " in entry:
        raise ValueError("entry must not contain double spaces")
    for char in entry:
        # Reject line breaks, tabs, and other control/format characters;
        # ordinary punctuation (including the em dash) passes.
        if unicodedata.category(char) in {"Cc", "Cf", "Zl", "Zp"}:
            raise ValueError(
                f"entry must be a single printable line, found {char!r}"
            )
    verdicts = [v for v in VERDICTS if entry.startswith(v)]
    if len(verdicts) != 1:
        raise ValueError(
            f"entry must open by committing to one side {VERDICTS}, "
            f"got {entry[:24]!r}..."
        )
    # A verdict alone is not an entry: require the reasoning clause
    # after the verdict, introduced by a colon or semicolon.
    reason = entry[len(verdicts[0]):]
    if not any(sep in reason for sep in (":", ";")) or len(reason) < 20:
        raise ValueError("entry must state why, after the verdict")
    if not entry.endswith((".", "!", "?")):
        raise ValueError("entry must end with sentence punctuation")
    return entry


def output_dir() -> Path:
    """Directory for ``entry.txt``, created if it does not exist yet."""
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def write_entry(entry: str, out_dir: Path) -> Path:
    """Write ``entry`` plus one newline to ``out_dir/entry.txt``.

    Writes to a sibling temp file and renames it into place, so a
    reader never sees a half-written entry if the process is killed
    mid-write.
    """
    target = out_dir / "entry.txt"
    tmp = out_dir / ".entry.txt.tmp"
    tmp.write_text(entry + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return target


def main() -> None:
    write_entry(validate(ENTRY), output_dir())


if __name__ == "__main__":
    main()
