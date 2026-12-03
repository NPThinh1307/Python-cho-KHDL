import urllib
import urllib.request
import urllib.parse
import urllib.error

import xml.etree.ElementTree as ET
import csv
import json
import os
import time
import re

from pathlib import Path
from datetime import datetime

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

API_URL = "http://export.arxiv.org/api/query"

OUTPUT_FILE = BASE_DIR / "new.csv"
CHECKPOINT_FILE = BASE_DIR / "checkpoint_new.json"

# Date range: 2005 - 2018 (inclusive)
DATE_FROM = "200501010000"
DATE_TO = "201812312359"

# API settings
BATCH_SIZE = 100

# Minimum interval between requests
REQUEST_INTERVAL = 10

# Retry only temporary server/network errors
MAX_RETRIES = 3

# Stop immediately on 403 or 429
# Do not repeatedly send requests when rate-limited.


# ============================================================
# 2. DATA SCHEMA
# ============================================================

# Exactly 16 fields, matching the combined original datasets.

COLUMNS = [
    "paper_id",
    "title",
    "abstract",
    "published",
    "updated",
    "authors",
    "affiliations",
    "doi",
    "journal_ref",
    "comment",
    "paper_url",
    "pdf_url",
    "title_length",
    "abstract_length",
    "primary_category",
    "categories",
]


# ============================================================
# 3. ALLOWED CATEGORIES
# ============================================================

# Categories collected from the original 2_category.json.
# Physics-related categories have been excluded.

ALLOWED_CATEGORIES = [
    # Computer Science
    "cs.AI",
    "cs.AR",
    "cs.CC",
    "cs.CE",
    "cs.CG",
    "cs.CL",
    "cs.CR",
    "cs.CV",
    "cs.CY",
    "cs.DB",
    "cs.DC",
    "cs.DL",
    "cs.DM",
    "cs.DS",
    "cs.ET",
    "cs.FL",
    "cs.GR",
    "cs.GT",
    "cs.HC",
    "cs.IR",
    "cs.IT",
    "cs.LG",
    "cs.LO",
    "cs.MA",
    "cs.MM",
    "cs.MS",
    "cs.NE",
    "cs.NI",
    "cs.OH",
    "cs.OS",
    "cs.PF",
    "cs.PL",
    "cs.RO",
    "cs.SC",
    "cs.SD",
    "cs.SE",
    "cs.SI",
    # Economics
    "econ.EM",
    "econ.GN",
    "econ.TH",
    # Electrical Engineering and Systems Science
    "eess.AS",
    "eess.IV",
    "eess.SP",
    "eess.SY",
    # Mathematics
    "math.AC",
    "math.AG",
    "math.AP",
    "math.AT",
    "math.CA",
    "math.CO",
    "math.CT",
    "math.CV",
    "math.DG",
    "math.DS",
    "math.FA",
    "math.GM",
    "math.GN",
    "math.GR",
    "math.GT",
    "math.HO",
    "math.KT",
    "math.LO",
    "math.MG",
    "math.NA",
    "math.NT",
    "math.OA",
    "math.OC",
    "math.PR",
    "math.QA",
    "math.RA",
    "math.RT",
    "math.SG",
    "math.SP",
    "math.ST",
    # Quantitative Biology
    "q-bio.BM",
    "q-bio.CB",
    "q-bio.GN",
    "q-bio.MN",
    "q-bio.NC",
    "q-bio.OT",
    "q-bio.PE",
    "q-bio.QM",
    "q-bio.SC",
    "q-bio.TO",
    # Quantitative Finance
    "q-fin.CP",
    "q-fin.GN",
    "q-fin.MF",
    "q-fin.PM",
    "q-fin.PR",
    "q-fin.RM",
    "q-fin.ST",
    "q-fin.TR",
    # Statistics and Bayesian Analysis
    "bayes-an",
    "stat.AP",
    "stat.CO",
    "stat.ME",
    "stat.ML",
    "stat.OT",
]


# ============================================================
# 4. XML NAMESPACES
# ============================================================

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
    "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
}


# ============================================================
# 5. GLOBAL VARIABLES
# ============================================================

LAST_REQUEST_TIME = 0

existing_ids = set()

category_offsets = {}

completed_categories = set()


# ============================================================
# 6. NORMALIZE PAPER ID
# ============================================================


def normalize_paper_id(value):

    if not value:
        return ""

    value = str(value).strip()

    value = re.sub(r"^https?://arxiv\.org/abs/", "", value, flags=re.IGNORECASE)

    value = value.replace("arXiv:", "")

    value = value.strip("/")

    if not value:
        return ""

    return "http://arxiv.org/abs/" + value


# ============================================================
# 7. XML HELPER
# ============================================================


def get_text(element, path, default=""):

    node = element.find(path, NS)

    if node is None:
        return default

    if node.text is None:
        return default

    return node.text.strip()


# ============================================================
# 8. LOAD EXISTING OUTPUT
# ============================================================


def load_existing_output():

    global existing_ids

    if not OUTPUT_FILE.exists():

        with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as f:

            writer = csv.DictWriter(f, fieldnames=COLUMNS)

            writer.writeheader()

        print("[INIT] Created new.csv")

        return

    print("[LOAD] Reading existing new.csv...")

    with open(OUTPUT_FILE, "r", encoding="utf-8-sig", newline="") as f:

        reader = csv.DictReader(f)

        for row in reader:

            paper_id = normalize_paper_id(row.get("paper_id", ""))

            if paper_id:
                existing_ids.add(paper_id)

    print("[INFO] Existing unique papers:", len(existing_ids))


# ============================================================
# 9. LOAD CHECKPOINT
# ============================================================


def load_checkpoint():

    global category_offsets
    global completed_categories

    if not CHECKPOINT_FILE.exists():

        print("[CHECKPOINT] No checkpoint found.")

        return

    try:

        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:

            data = json.load(f)

        category_offsets = data.get("category_offsets", {})

        completed_categories = set(data.get("completed_categories", []))

        print("[CHECKPOINT] Restored.")

        print("[INFO] Completed categories:", len(completed_categories))

    except Exception as e:

        print("[WARNING] Cannot load checkpoint:", e)


# ============================================================
# 10. SAVE CHECKPOINT
# ============================================================


def save_checkpoint():

    data = {
        "updated_at": datetime.now().isoformat(),
        "category_offsets": category_offsets,
        "completed_categories": sorted(completed_categories),
        "total_unique_papers": len(existing_ids),
    }

    temp_file = str(CHECKPOINT_FILE) + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:

        json.dump(data, f, ensure_ascii=False, indent=2)

    os.replace(temp_file, CHECKPOINT_FILE)


# ============================================================
# 11. SAVE NEW RECORDS
# ============================================================


def save_records(records):

    if not records:
        return

    with open(OUTPUT_FILE, "a", encoding="utf-8", newline="") as f:

        writer = csv.DictWriter(f, fieldnames=COLUMNS)

        writer.writerows(records)


# ============================================================
# 12. REQUEST ARXIV API USING urllib
# ============================================================


def request_arxiv(search_query, start, max_results):

    global LAST_REQUEST_TIME

    params = {
        "search_query": search_query,
        "start": start,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "ascending",
    }

    query_string = urllib.parse.urlencode(params)

    url = API_URL + "?" + query_string

    for attempt in range(MAX_RETRIES):

        # ----------------------------------------------------
        # Respect request interval
        # ----------------------------------------------------

        elapsed = time.time() - LAST_REQUEST_TIME

        if elapsed < REQUEST_INTERVAL:

            wait_time = REQUEST_INTERVAL - elapsed

            print(f"[WAIT] {wait_time:.1f} seconds")

            time.sleep(wait_time)

        try:

            req = urllib.request.Request(
                url, headers={"User-Agent": "AcademicResearchCrawler/1.0"}
            )

            print(
                "[REQUEST]",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "| start =",
                start,
            )

            with urllib.request.urlopen(req, timeout=90) as response:

                LAST_REQUEST_TIME = time.time()

                xml_data = response.read().decode("utf-8")

                return xml_data

        except urllib.error.HTTPError as e:

            LAST_REQUEST_TIME = time.time()

            print("[HTTP ERROR]", e.code)

            if e.code == 429:

                print("[RATE LIMIT] arXiv returned 429.")

                print("[STOP] Save checkpoint and stop.")

                raise RuntimeError("HTTP 429")

            if e.code == 403:

                print("[ACCESS DENIED] HTTP 403.")

                raise RuntimeError("HTTP 403")

            if e.code not in (500, 502, 503, 504):

                raise RuntimeError(f"HTTP {e.code}")

            if attempt == MAX_RETRIES - 1:

                raise RuntimeError(f"HTTP {e.code}: retries exhausted")

            wait_time = 60 * (attempt + 1)

            print(f"[RETRY] Waiting {wait_time} seconds.")

            time.sleep(wait_time)

        except urllib.error.URLError as e:

            LAST_REQUEST_TIME = time.time()

            print("[URL ERROR]", e)

            if attempt == MAX_RETRIES - 1:

                raise RuntimeError("Network retries exhausted")

            time.sleep(60 * (attempt + 1))

    return None


# ============================================================
# 13. PARSE ARXIV ENTRY
# ============================================================


def parse_entry(entry):

    # --------------------------------------------------------
    # Paper ID
    # --------------------------------------------------------

    raw_id = get_text(entry, "atom:id")

    paper_id = normalize_paper_id(raw_id)

    if not paper_id:
        return None

    # --------------------------------------------------------
    # Title
    # --------------------------------------------------------

    title = get_text(entry, "atom:title")

    title = re.sub(r"\s+", " ", title).strip()

    # --------------------------------------------------------
    # Abstract
    # --------------------------------------------------------

    abstract = get_text(entry, "atom:summary")

    abstract = re.sub(r"\s+", " ", abstract).strip()

    # --------------------------------------------------------
    # Publication dates
    # --------------------------------------------------------

    published = get_text(entry, "atom:published")

    updated = get_text(entry, "atom:updated")

    # --------------------------------------------------------
    # Primary category
    # --------------------------------------------------------

    primary_node = entry.find("arxiv:primary_category", NS)

    if primary_node is None:
        return None

    primary_category = primary_node.attrib.get("term", "")

    # Only accept allowed primary categories
    if primary_category not in ALLOWED_CATEGORIES:

        return None

    # --------------------------------------------------------
    # Categories
    # --------------------------------------------------------

    categories = []

    for node in entry.findall("atom:category", NS):

        category = node.attrib.get("term", "")

        if category in ALLOWED_CATEGORIES:

            categories.append(category)

    if primary_category not in categories:

        categories.append(primary_category)

    categories = sorted(set(categories))

    # --------------------------------------------------------
    # Authors and affiliations
    # --------------------------------------------------------

    authors = []

    affiliations = []

    for author in entry.findall("atom:author", NS):

        name = get_text(author, "atom:name")

        if name:
            authors.append(name)

        for node in author.findall("arxiv:affiliation", NS):

            if node.text:

                affiliation = node.text.strip()

                if affiliation:

                    affiliations.append(affiliation)

    # --------------------------------------------------------
    # DOI
    # --------------------------------------------------------

    doi = get_text(entry, "arxiv:doi")

    # --------------------------------------------------------
    # Journal reference
    # --------------------------------------------------------

    journal_ref = get_text(entry, "arxiv:journal_ref")

    # --------------------------------------------------------
    # Comment
    # --------------------------------------------------------

    comment = get_text(entry, "arxiv:comment")

    # --------------------------------------------------------
    # Paper URL
    # --------------------------------------------------------

    paper_url = paper_id

    # --------------------------------------------------------
    # PDF URL
    # --------------------------------------------------------

    pdf_url = ""

    for link in entry.findall("atom:link", NS):

        if link.attrib.get("title") == "pdf":

            pdf_url = link.attrib.get("href", "")

            break

    if not pdf_url:

        arxiv_id = paper_id.rsplit("/", 1)[-1]

        pdf_url = "https://arxiv.org/pdf/" + arxiv_id

    # --------------------------------------------------------
    # Construct complete record
    # --------------------------------------------------------

    record = {
        "paper_id": paper_id,
        "title": title,
        "abstract": abstract,
        "published": published,
        "updated": updated,
        "authors": str(authors),
        "affiliations": str(affiliations),
        "doi": doi,
        "journal_ref": journal_ref,
        "comment": comment,
        "paper_url": paper_url,
        "pdf_url": pdf_url,
        "title_length": len(title),
        "abstract_length": len(abstract),
        "primary_category": primary_category,
        "categories": str(categories),
    }

    return record


# ============================================================
# 14. CRAWL ONE CATEGORY
# ============================================================


def crawl_category(category):

    print("\n" + "=" * 70)

    print("[CATEGORY]", category)

    print("=" * 70)

    start = int(category_offsets.get(category, 0))

    search_query = (
        f"cat:{category} AND " f"submittedDate:" f"[{DATE_FROM} TO {DATE_TO}]"
    )

    total_category = 0

    while True:

        xml_data = request_arxiv(
            search_query=search_query, start=start, max_results=BATCH_SIZE
        )

        if xml_data is None:

            raise RuntimeError("Empty API response")

        try:

            root = ET.fromstring(xml_data)

        except ET.ParseError as e:

            raise RuntimeError(f"XML parsing error: {e}")

        entries = root.findall("atom:entry", NS)

        total_results = get_text(root, "opensearch:totalResults", "0")

        print("[API TOTAL RESULTS]", total_results)

        # ----------------------------------------------------
        # No more records
        # ----------------------------------------------------

        if not entries:

            completed_categories.add(category)

            category_offsets[category] = start

            save_checkpoint()

            print("[CATEGORY COMPLETE]", category)

            break

        # ----------------------------------------------------
        # Process records
        # ----------------------------------------------------

        new_records = []

        for entry in entries:

            record = parse_entry(entry)

            if record is None:
                continue

            paper_id = record["paper_id"]

            if paper_id in existing_ids:
                continue

            existing_ids.add(paper_id)

            new_records.append(record)

        # ----------------------------------------------------
        # Save CSV immediately
        # ----------------------------------------------------

        save_records(new_records)

        total_category += len(new_records)

        # ----------------------------------------------------
        # Update offset only after successful page
        # ----------------------------------------------------

        start += len(entries)

        category_offsets[category] = start

        save_checkpoint()

        print(
            f"[PROGRESS] {category} "
            f"| New={len(new_records)} "
            f"| Category total={total_category} "
            f"| Overall unique={len(existing_ids)} "
            f"| Next offset={start}"
        )

        # API returned fewer records than requested
        if len(entries) < BATCH_SIZE:

            completed_categories.add(category)

            save_checkpoint()

            print("[CATEGORY COMPLETE]", category)

            break


# ============================================================
# 15. MAIN
# ============================================================


def main():

    print("=" * 70)

    print("ARXIV HISTORICAL PAPER CRAWLER")

    print("Period: 2005 - 2018")

    print("Physics-related categories excluded")

    print("Request library: urllib.request")

    print("=" * 70)

    print("[INFO] Allowed categories:", len(ALLOWED_CATEGORIES))

    print("[INFO] Date range:", DATE_FROM, "to", DATE_TO)

    # --------------------------------------------------------
    # Load previous output and checkpoint
    # --------------------------------------------------------

    load_existing_output()

    load_checkpoint()

    # --------------------------------------------------------
    # Crawl categories
    # --------------------------------------------------------

    for index, category in enumerate(ALLOWED_CATEGORIES, start=1):

        if category in completed_categories:

            print(f"[SKIP] {category} already completed.")

            continue

        print(f"\n[OVERALL] Category " f"{index}/{len(ALLOWED_CATEGORIES)}")

        try:

            crawl_category(category)

        except RuntimeError as e:

            print("\n" + "=" * 70)

            print("[STOP]", e)

            print("[SAVE] Saving checkpoint...")

            save_checkpoint()

            print("[SAVED] new.csv")

            print("[SAVED] checkpoint_new.json")

            print("[INFO] Run this program again later " "to resume.")

            print("=" * 70)

            return

    # --------------------------------------------------------
    # Finished
    # --------------------------------------------------------

    save_checkpoint()

    print("\n" + "=" * 70)

    print("CRAWLING FINISHED")

    print("[TOTAL UNIQUE PAPERS]", len(existing_ids))

    print("[COMPLETED CATEGORIES]", len(completed_categories))

    print("[OUTPUT]", OUTPUT_FILE)

    print("[CHECKPOINT]", CHECKPOINT_FILE)

    print("=" * 70)


# ============================================================
# 16. RUN
# ============================================================

if __name__ == "__main__":

    main()
