
import requests
import pandas as pd
import time
import os
import json
from tqdm import tqdm
from xml.etree import ElementTree as ET

# =========================
# CONFIGURATION
# =========================

API_URL = "https://export.arxiv.org/api/query"

START_DATE = "200501010000"
END_DATE = "201812312359"

BATCH_SIZE = 2000
REQUEST_INTERVAL = 3
MAX_RETRIES = 5

OUTPUT_FILE = "arxiv_non_physics_2005_2018.csv"
CHECKPOINT_FILE = "arxiv_checkpoint.json"

COLUMNS = [
    "paper_id",
    "title",
    "abstract",
    "published",
    "updated",
    "authors",
    "affiliations",
    "primary_category",
    "categories",
    "doi",
    "journal_ref",
    "comment",
    "paper_url",
    "pdf_url",
    "title_length",
    "abstract_length"
]

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom"
}


# =========================
# CHECKPOINT
# =========================

def load_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, "r") as f:
            return json.load(f)

    return {
        "start": 0,
        "total_results": None
    }


def save_checkpoint(start, total_results):
    with open(CHECKPOINT_FILE, "w") as f:
        json.dump({
            "start": start,
            "total_results": total_results
        }, f)


# =========================
# API REQUEST
# =========================

def fetch_batch(start):
    params = {
        "search_query": (
            f"submittedDate:[{START_DATE} TO {END_DATE}] "
            "AND NOT cat:physics.*"
        ),
        "start": start,
        "max_results": BATCH_SIZE,
        "sortBy": "submittedDate",
        "sortOrder": "ascending"
    }

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=120
            )

            response.raise_for_status()

            return ET.fromstring(response.content)

        except requests.RequestException as e:
            wait = 2 ** attempt

            print(f"Request error: {e}")
            print(f"Retrying in {wait}s...")

            time.sleep(wait)

    raise RuntimeError("Maximum retries exceeded")


# =========================
# PARSE XML
# =========================

def get_text(element, path):
    node = element.find(path, NS)

    if node is None:
        return None

    return node.text.strip() if node.text else None


def parse_entry(entry):
    paper_url = get_text(entry, "atom:id")

    authors = [
        author.findtext("atom:name", namespaces=NS)
        for author in entry.findall("atom:author", NS)
    ]

    affiliations = [
        affiliation.text
        for affiliation in entry.findall(
            "atom:author/arxiv:affiliation", NS
        )
        if affiliation.text
    ]

    categories = [
        category.attrib.get("term")
        for category in entry.findall("atom:category", NS)
    ]

    primary_category = get_text(
        entry, "arxiv:primary_category"
    )

    title = get_text(entry, "atom:title")
    abstract = get_text(entry, "atom:summary")

    # Lọc bổ sung để loại bỏ bài có bất kỳ category physics.*
    if any(
        category.startswith("physics.")
        for category in categories
        if category
    ):
        return None

    pdf_url = None

    for link in entry.findall("atom:link", NS):
        if link.attrib.get("title") == "pdf":
            pdf_url = link.attrib.get("href")
            break

    return {
        "paper_id": paper_url,
        "title": title,
        "abstract": abstract,
        "published": get_text(entry, "atom:published"),
        "updated": get_text(entry, "atom:updated"),
        "authors": authors,
        "affiliations": affiliations,
        "primary_category": primary_category,
        "categories": categories,
        "doi": get_text(entry, "arxiv:doi"),
        "journal_ref": get_text(entry, "arxiv:journal_ref"),
        "comment": get_text(entry, "arxiv:comment"),
        "paper_url": paper_url,
        "pdf_url": pdf_url,
        "title_length": len(title) if title else 0,
        "abstract_length": len(abstract) if abstract else 0
    }


# =========================
# MAIN CRAWLER
# =========================

def main():

    checkpoint = load_checkpoint()

    start = checkpoint["start"]
    total_results = checkpoint["total_results"]

    print("Starting arXiv crawler...")
    print(f"Resume position: {start}")

    # Nếu đã có CSV, đọc các ID đã thu thập để tránh trùng
    if os.path.exists(OUTPUT_FILE):
        existing = pd.read_csv(OUTPUT_FILE)
        existing_ids = set(existing["paper_id"].dropna())
    else:
        existing_ids = set()

    progress = None

    while True:

        root = fetch_batch(start)

        if total_results is None:
            total_node = root.find(
                "opensearch:totalResults",
                {
                    "opensearch":
                    "http://a9.com/-/spec/opensearch/1.1/"
                }
            )

            if total_node is None:
                raise RuntimeError("Cannot read totalResults")

            total_results = int(total_node.text)

            progress = tqdm(
                total=total_results,
                initial=start,
                desc="Downloading"
            )

            print(f"Total matching results: {total_results:,}")

        entries = root.findall("atom:entry", NS)

        if not entries:
            break

        records = []

        for entry in entries:
            record = parse_entry(entry)

            if record is None:
                continue

            if record["paper_id"] in existing_ids:
                continue

            records.append(record)
            existing_ids.add(record["paper_id"])

        # Append từng batch vào CSV
        if records:
            batch_df = pd.DataFrame(records, columns=COLUMNS)

            batch_df.to_csv(
                OUTPUT_FILE,
                mode="a",
                header=not os.path.exists(OUTPUT_FILE),
                index=False,
                encoding="utf-8-sig"
            )

        start += len(entries)

        save_checkpoint(start, total_results)

        if progress:
            progress.update(len(entries))

        if start >= total_results:
            break

        time.sleep(REQUEST_INTERVAL)

    if progress:
        progress.close()

    print("\nCrawling completed!")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Unique papers collected: {len(existing_ids):,}")


if __name__ == "__main__":
    main()
