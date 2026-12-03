from pathlib import Path
import os

import requests
import yaml


SCHOLAR_ID = "Dv9Rx2MAAAAJ"

ROOT = Path(__file__).resolve().parents[1]
SCHOLAR_FILE = ROOT / "data" / "scholar.yaml"

PROFILE_URL = (
    "https://scholar.google.com/citations"
    f"?user={SCHOLAR_ID}&hl=en"
)

SERPAPI_URL = "https://serpapi.com/search.json"


def main() -> None:
    api_key = os.environ.get("SERPAPI_KEY", "").strip()

    if not api_key:
        raise RuntimeError(
            "GitHub secret SERPAPI_KEY is missing."
        )

    response = requests.get(
        SERPAPI_URL,
        params={
            "engine": "google_scholar_author",
            "author_id": SCHOLAR_ID,
            "hl": "en",
            "api_key": api_key,
        },
        timeout=60,
    )

    print("SerpApi response:", response.status_code)
    response.raise_for_status()

    result = response.json()

    if result.get("error"):
        raise RuntimeError(
            f"SerpApi error: {result['error']}"
        )

    cited_by = result.get("cited_by", {})
    table = cited_by.get("table", [])

    citations = None
    h_index = None

    for row in table:
        metric_name = str(
            row.get("citations", {}).get("all", "")
        )

        if citations is None:
            citations = row.get("citations", {}).get("all")

        if h_index is None:
            h_index = row.get("h_index", {}).get("all")

    if citations is None:
        citations = cited_by.get("citations", {}).get("all")

    if h_index is None:
        h_index = cited_by.get("h_index", {}).get("all")

    if citations is None or h_index is None:
        print("Returned JSON keys:", list(result.keys()))
        print("cited_by content:", cited_by)

        raise RuntimeError(
            "Citation count or h-index was not found "
            "in the SerpApi response."
        )

    data = {
        "citations": int(citations),
        "h_index": int(h_index),
        "profile": PROFILE_URL,
    }

    SCHOLAR_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    SCHOLAR_FILE.write_text(
        yaml.safe_dump(
            data,
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )

    print(
        "Scholar metrics updated:",
        f"citations={data['citations']},",
        f"h-index={data['h_index']}",
    )


if __name__ == "__main__":
    main()
