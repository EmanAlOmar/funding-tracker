"""Refresh NSF and Department of Defense entries in opportunities.json from Grants.gov."""
import html
import json
import pathlib
import re
import urllib.request
from datetime import datetime

API = "https://api.grants.gov/v1/api/search2"
FILE = pathlib.Path(__file__).resolve().parent.parent / "opportunities.json"
# First match wins. Tested against "<agency code> <agency name>" of DOD calls.
DOD_SPONSORS = [
    ("DARPA", r"DARPA|Advanced Research Projects"),
    ("DMEA", r"DMEA|Microelectronics Activity"),
    ("DHA", r"DOD-DHA|Defense Health"),
    ("Navy", r"DOD-ONR|DOD-NRL|DOD-NAV|Naval|Navy|Marine Corps"),
    ("USAF", r"DOD-AF|DOD-USAFA|Air Force"),
    ("Army", r"DOD-AM|DOD-COE|Army|Engineer Research"),
]


def sponsor_of(hit):
    code = hit.get("agencyCode") or ""
    if code.startswith("NSF"):
        return "NSF"
    if not code.startswith("DOD"):
        return None
    text = f"{code} {hit.get('agency') or ''}"
    return next((name for name, pattern in DOD_SPONSORS if re.search(pattern, text, re.I)), None)


def post(body):
    request = urllib.request.Request(
        API, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
    if result.get("errorcode") != 0:
        raise RuntimeError(result.get("msg"))
    return result["data"]


def fetch_all(post=post):
    start = 0
    while True:
        data = post({"oppStatuses": "forecasted|posted", "rows": 100, "startRecordNum": start})
        hits = data.get("oppHits") or []
        yield from hits
        start += len(hits)
        if not hits or start >= data["hitCount"]:
            return


def iso(date):
    return datetime.strptime(date, "%m/%d/%Y").date().isoformat() if date else ""


def convert(hit):
    sponsor = sponsor_of(hit)
    if not sponsor:
        return None
    forecast = "Forecast only. " if hit.get("oppStatus") == "forecasted" else ""
    return {
        "title": html.unescape(hit["title"]),
        "sponsor": sponsor,
        "deadline": iso(hit.get("closeDate")),
        "link": f"https://www.grants.gov/search-results-detail/{hit['id']}",
        "notes": f"Grants.gov {hit.get('number', '')}. {forecast}Check the solicitation for the actual due dates.",
        "number": hit.get("number", ""),
    }


def merge(existing, hits):
    manual = {key: value for key, value in existing.items() if not key.startswith("gg-")}
    imported = {}
    for hit in hits:
        entry = convert(hit)
        if not entry:
            continue
        # Skip calls that already have a hand-written entry.
        if entry["number"] and any(entry["number"] in v["title"] for v in manual.values()):
            continue
        imported[f"gg-{hit['id']}"] = entry
    if not imported:
        raise RuntimeError("No NSF or DOD calls returned; leaving the file unchanged.")
    return {**manual, **imported}


def main():
    existing = json.loads(FILE.read_text())
    merged = merge(existing, fetch_all())
    FILE.write_text(json.dumps(merged, indent=2) + "\n")
    print(f"{sum(k.startswith('gg-') for k in merged)} imported, {len(merged)} total")


if __name__ == "__main__":
    main()
