"""Set the release date in CITATION.cff to today (UTC) during a release."""

import re
from datetime import UTC, datetime
from pathlib import Path

CITATION = Path(__file__).resolve().parents[2] / "CITATION.cff"


def main() -> None:
    """Rewrite the date-released line, failing if there is not exactly one."""
    today = datetime.now(UTC).date().isoformat()
    text = CITATION.read_text(encoding="utf-8")
    text, count = re.subn(r"(?m)^date-released: .*$", f'date-released: "{today}"', text)
    if count != 1:
        raise SystemExit(f"Expected one date-released line in {CITATION}, found {count}")
    CITATION.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
