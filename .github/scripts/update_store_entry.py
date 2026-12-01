"""Update Shredarr's entry in a checkout of the ZimaOS/CasaOS app store.

Usage: update_store_entry.py COMPOSE_FILE VERSION DATE CHANGELOG
Sets the image tag, x-casaos version, update_at and release_notes from CHANGELOG.md.
"""

import re
import sys
from pathlib import Path

compose, version, date, changelog = sys.argv[1:5]
text = Path(compose).read_text()

section = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[)", Path(changelog).read_text(), re.S | re.M)
if not section:
    sys.exit(f"No CHANGELOG.md section for {version}")
notes = " ".join(
    line.strip().removeprefix("- ")
    for line in section.group(1).splitlines()
    if line.strip() and not line.startswith("#")
)
notes = notes.replace("  ", " ").strip()

text, n1 = re.subn(r"(image: ghcr\.io/jimbos-slop-shop/shredarr:)\S+", rf"\g<1>{version}", text)
text, n2 = re.subn(r'^(  version: )"[^"]*"', rf'\g<1>"{version}"', text, flags=re.M)
text, n3 = re.subn(r'^(  update_at: )"[^"]*"', rf'\g<1>"{date}"', text, flags=re.M)
text, n4 = re.subn(
    r"^(  release_notes:\n    en_US: \|\n)(?:      .*\n)+",
    lambda m: m.group(1) + f"      {notes}\n",
    text,
    flags=re.M,
)
if (n1, n2, n3, n4) != (1, 1, 1, 1):
    sys.exit(f"Store entry did not match the expected layout: {(n1, n2, n3, n4)}")
Path(compose).write_text(text)
