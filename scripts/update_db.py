#!/usr/bin/env python3
"""Build PhoneCheck signatures.json from open IOC feeds."""
import datetime
import json
import pathlib
import re
import sys
import urllib.request

FEEDS = [
    "https://raw.githubusercontent.com/0xDanielLopez/TweetFeed/master/today.csv",
    "https://raw.githubusercontent.com/0xDanielLopez/TweetFeed/master/exclusive.csv",
]
MAX_HASHES = 5000
DB_PATH = pathlib.Path(__file__).resolve().parent.parent / "signatures.json"
HEX64 = re.compile(r"\b[0-9a-fA-F]{64}\b")


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "PhoneCheck-DB-Updater/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def load_db() -> dict:
    if DB_PATH.exists():
        try:
            data = json.loads(DB_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("version") == 1:
                return data
        except Exception as exc:
            print(f"warning: cannot read existing db: {exc}", file=sys.stderr)
    return {"version": 1, "updated": "", "hashes": [], "packages": [], "certificates": []}


def main() -> int:
    db = load_db()
    hashes = {}
    for entry in db.get("hashes", []):
        if isinstance(entry, dict) and isinstance(entry.get("sha256"), str):
            hashes[entry["sha256"].lower()] = entry

    added = 0
    for url in FEEDS:
        try:
            text = fetch(url)
        except Exception as exc:
            print(f"skip {url}: {exc}", file=sys.stderr)
            continue
        for match in HEX64.finditer(text):
            value = match.group(0).lower()
            if value in hashes:
                continue
            if set(value) == {"0"} or value.startswith("0" * 32):
                continue
            hashes[value] = {
                "sha256": value,
                "name": "TweetFeed IOC",
                "severity": "malicious",
                "reason": "Открытый фид TweetFeed (CC0)",
            }
            added += 1

    items = list(hashes.values())[-MAX_HASHES:]
    result = {
        "version": 1,
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "hashes": items,
        "packages": db.get("packages", []),
        "certificates": db.get("certificates", []),
    }
    DB_PATH.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {DB_PATH}: hashes={len(items)} added={added}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
