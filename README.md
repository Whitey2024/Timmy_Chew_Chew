Here's a ready-to-use Python script that downloads the BudyChewChew M3U playlist daily, filters out the categories you listed, and writes a cleaned M3U.
What it removes

Local TV – anything with _locals in tvg-id (ABC, CBS, NBC, FOX, CW, Telemundo, Univision, etc.)
Sports channels – ESPN*, Fox Sports*, NFL/NBA/NHL Network, ACC/Big Ten/SEC, regional sports nets, Golf, Tennis, racing, TSN, Sky Sports, etc.
PPV / live events – the entire Live Events group (all the event streams)
Children’s channels – Disney Channel/XD, Nickelodeon family, Boomerang, PBS Kids, Nick Jr, Nicktoons, MeTV Toons, etc.
Spanish-language – Univision, Telemundo, Galavisión, TUDN, ESPN Deportes, and channels whose names contain common Spanish markers

It keeps news, entertainment, movies, lifestyle, etc.
Script (filter_m3u.py)

Create a text document and paste the following, then rename to 'filter_m3u.py' make sure to remove the .txt file extension.

```
# Keywords / patterns (case-insensitive)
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

AFRICAN_AMERICAN_KEYWORDS = [
    r"\bbet\b", r"bet\s*her", r"bet\s*gospel", r"bet\s*jams", r"bet\s*soul",
    r"tv\s*one", r"bounce\s*tv", r"\baspire\b", r"revolt", r"centric",
    r"black\s*entertainment", r"african\s*american",
]

# Compile once
SPORTS_RE  = re.compile("|".join(SPORTS_KEYWORDS), re.I)
KIDS_RE    = re.compile("|".join(KIDS_KEYWORDS), re.I)
SPANISH_RE = re.compile("|".join(SPANISH_KEYWORDS), re.I)
AA_RE      = re.compile("|".join(AFRICAN_AMERICAN_KEYWORDS), re.I)
LOCAL_RE   = re.compile(r"_locals", re.I)

def should_exclude(extinf_line: str, group: str) -> bool:
    """Return True if this channel should be removed."""
    # Entire Live Events group = sports / PPV / events
    if group.lower() == "live events":
        return True

    # Local stations
    if LOCAL_RE.search(extinf_line):
        return True

    # Name / title text
    name_match = re.search(r'tvg-name="([^"]*)"', extinf_line, re.I)
    title_match = re.search(r',([^,]*)$', extinf_line)
    text = " ".join(filter(None, [
        name_match.group(1) if name_match else "",
        title_match.group(1).strip() if title_match else "",
        extinf_line,
    ]))

    if SPORTS_RE.search(text):
        return True
    if KIDS_RE.search(text):
        return True
    if SPANISH_RE.search(text):
        return True
    if AA_RE.search(text):
        return True

    return False

```
