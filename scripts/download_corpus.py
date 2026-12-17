# """Download the Wikipedia articles used as the corpus into data/corpus/.
#
# Run from anywhere:  python3 scripts/download_corpus.py
# Text is from Wikipedia (CC BY-SA 4.0). Keep the attribution in the README.
# The corpus is already saved in data/corpus/, so you only need this to rebuild it.
# """
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

TITLES = [
    "Premier League",
    "2026–27 Premier League",
    "2025–26 Premier League",
    "2024–25 Premier League",
    "Arsenal F.C.",
    "Liverpool F.C.",
    "Manchester City F.C.",
    "Erling Haaland",
    "Mohamed Salah",
    "Premier League records and statistics",
]

API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "football-rag-project (learning project)"}
OUT = Path(__file__).parent.parent / "data" / "corpus"
OUT.mkdir(parents=True, exist_ok=True)


def fetch(title):
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "redirects": 1,
        "format": "json",
        "titles": title,
    }
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    page = next(iter(data["query"]["pages"].values()))
    if "missing" in page or not page.get("extract"):
        return None
    return page["extract"]


def filename(title):
    safe = re.sub(r"[^A-Za-z0-9]+", "_", title).strip("_")
    return OUT / f"{safe}.txt"


for title in TITLES:
    try:
        text = fetch(title)
    except Exception as e:
        print(f"FAILED  {title}: {e}")
        continue
    if text is None:
        print(f"MISSING {title}: no article with this exact title")
        continue
    path = filename(title)
    path.write_text(text, encoding="utf-8")
    print(f"OK      {title}: {len(text.split()):>6} words -> {path.name}")
    time.sleep(1)











