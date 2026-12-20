#!/usr/bin/env python3
"""
Daily M3U filter for BuddyChewChew/My-Streams tv.m3u
Removes: local TV, sports, PPV/live events, children's, Spanish channels
"""

import re
import sys
import urllib.request
from pathlib import Path
from datetime import datetime

# ========== CONFIG ==========
SOURCE_URL = "https://raw.githubusercontent.com/BuddyChewChew/My-Streams/main/tv.m3u"

# Write the filtered playlist next to this script (most reliable).
# Change this if you want a different location.
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = SCRIPT_DIR / "filtered_tv.m3u"
# ============================

SPORTS_KEYWORDS = [
    r"\bespn\b", r"fox\s*sports", r"\bnba\b", r"\bnfl\b", r"\bnhl\b", r"\bmlb\b",
    r"sports?\s*net", r"\bsec\b", r"big\s*ten", r"\bacc\b", r"altitude\s*sports",
    r"chicago\s*sports", r"\bmsg\b", r"\byes\b", r"\btsn\b", r"sky\s*sports",
    r"golf\s*channel", r"tennis\s*channel", r"fanduel", r"floracing", r"willow",
    r"nbc\s*sports", r"cbs\s*sports", r"tnt\s*sports", r"\bppv\b", r"pay.?per.?view",
    r"ufc\b", r"boxing", r"wwe\b", r"racing", r"\bgolazo\b",
]
KIDS_KEYWORDS = [
    r"disney\s*(channel|xd)", r"\bnick(elodeon|toons|jr)?\b", r"boomerang",
    r"pbs\s*kids", r"me\s*tv\s*toons", r"cartoon\s*network", r"adult\s*swim",
    r"universal\s*kids", r"discovery\s*family", r"baby\s*first", r"sesame",
]
SPANISH_KEYWORDS = [
    r"univision", r"telemundo", r"galavisión", r"galavision", r"\btudn\b",
    r"espn\s*deportes", r"\bespañol\b", r"\bespanol\b", r"\blatino\b",
    r"\bmexico\b", r"\bmx\b",
]

SPORTS_RE = re.compile("|".join(SPORTS_KEYWORDS), re.I)
KIDS_RE = re.compile("|".join(KIDS_KEYWORDS), re.I)
SPANISH_RE = re.compile("|".join(SPANISH_KEYWORDS), re.I)
LOCAL_RE = re.compile(r"_locals", re.I)


def should_exclude(extinf_line: str, group: str) -> bool:
    if group.lower() == "live events":
        return True
    if LOCAL_RE.search(extinf_line):
        return True

    name_match = re.search(r'tvg-name="([^"]*)"', extinf_line, re.I)
    title_match = re.search(r',([^,]*)$', extinf_line)
    text = " ".join(filter(None, [
        name_match.group(1) if name_match else "",
        title_match.group(1).strip() if title_match else "",
        extinf_line,
    ]))

    if SPORTS_RE.search(text) or KIDS_RE.search(text) or SPANISH_RE.search(text):
        return True
    return False


def filter_playlist(content: str) -> tuple[str, int, int]:
    lines = content.splitlines()
    output = []
    i = 0

    # Keep header (everything before first #EXTINF)
    while i < len(lines) and not lines[i].startswith("#EXTINF"):
        output.append(lines[i])
        i += 1

    kept = skipped = 0

    while i < len(lines):
        line = lines[i]

        if line.startswith("#EXTINF"):
            entry = [line]
            i += 1

            # Only pull known option lines, never the next #EXTINF
            while i < len(lines) and lines[i].startswith("#EXTVLCOPT"):
                entry.append(lines[i])
                i += 1

            # URL (or blank)
            if i < len(lines) and not lines[i].startswith("#"):
                entry.append(lines[i])
                i += 1

            group_match = re.search(r'group-title="([^"]*)"', entry[0], re.I)
            group = group_match.group(1) if group_match else ""

            if not should_exclude(entry[0], group):
                output.extend(entry)
                output.append("")  # blank line between entries
                kept += 1
            else:
                skipped += 1
        else:
            i += 1

    return "\n".join(output).rstrip() + "\n", kept, skipped


def main() -> int:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Downloading playlist...")
    try:
        req = urllib.request.Request(
            SOURCE_URL,
            headers={"User-Agent": "Mozilla/5.0 (compatible; M3U-Filter/1.0)"},
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"ERROR downloading playlist: {e}", file=sys.stderr)
        return 1

    print(f"Downloaded {len(raw)} bytes. Filtering...")
    try:
        cleaned, kept, skipped = filter_playlist(raw)
    except Exception as e:
        print(f"ERROR while filtering: {e}", file=sys.stderr)
        return 1

    try:
        OUTPUT_FILE.write_text(cleaned, encoding="utf-8")
    except Exception as e:
        print(f"ERROR writing file {OUTPUT_FILE}: {e}", file=sys.stderr)
        return 1

    print(f"Done. Kept {kept} channels, skipped {skipped}.")
    print(f"Wrote: {OUTPUT_FILE.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
