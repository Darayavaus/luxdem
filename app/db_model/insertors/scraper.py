"""
Standalone scraper for all legislative dossiers from chd.lu.

Features:
- Fetch ALL dossier URLs across all pages via pagination.
- Parse individual dossier detail pages for metadata.
- Support for both AJAX and direct HTML parsing.
- During For Loop:
    SleepTimer of several seconds to avoid denial of service event

Usage:
    # Fetch all dossiers:
    python app/db_model/insertors/scraper.py

    # Parse a specific dossier:
    python app/db_model/insertors/scraper.py https://www.chd.lu/fr/dossier/8695
"""

import json
import time 
from typing import List
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
import requests

"""
# Choose parser: prefer lxml if installed, fall back to Python's built-in parser.
try:
    import lxml  # type: ignore
    PARSER = "lxml"
except Exception:
    PARSER = "html.parser"
"""

BASE_URL = "https://www.chd.lu"
SEARCH_PATH = "/fr/searchfolders"


def fetch_all_dossier_urls(page_size: int = 10, timeout: int = 15) -> List[str]:
    """Fetch ALL dossier detail URLs across all pages via pagination.

    Iterates through all pages of search results using iStart/iSize parameters,
    collecting unique dossier URLs until no new links are found.

    Returns a sorted list of absolute URLs.
    """
    all_hrefs = set() # Set does not allow for duplicates #
    session = requests.Session()
    i_start = 0

    while i_start < 10:
        REQUEST_DELAY_SECONDS = 1
        time.sleep(REQUEST_DELAY_SECONDS)  # One request → wait 1 seconds → next request = much lower risk of getting blocked

        # Try AJAX wrapper first
        ajax_url = urljoin(BASE_URL, SEARCH_PATH) + "?_wrapper_format=drupal_ajax"
        payload = {
            "searchTerm": "ALL",
            "searchAuteur": "",
            "searchDestinataire": "",
            "searchCommision": "",
            "filterType": "Dossiers Législatifs",
            "filterSubtype": "",
            "status": "",
            "order": "DATE_DESC",
            "TypeDate": "MODIFICATION",
            "dDateF": "",
            "dDateT": "",
            "iStart": str(i_start),
            "iSize": str(page_size),
        }

        try:
            r = session.post(ajax_url, data=payload, timeout=timeout)
            text = r.text.strip()
            # Drupal AJAX returns a JSON array of commands; try to parse and extract HTML
            if text.startswith("["):
                data = json.loads(text)
                html_parts = []
                for item in data:
                    if isinstance(item, dict) and "data" in item:
                        html_parts.append(item.get("data") or "")
                combined = "\n".join(html_parts)
                soup = BeautifulSoup(combined, PARSER)
            else:
                # Fallback: parse the response body as HTML
                soup = BeautifulSoup(text, PARSER)
        except Exception:
            # Final fallback: GET the normal search page with query params
            params = {
                "searchTerm": "ALL",
                "filterType": "Dossiers Législatifs",
                "iStart": str(i_start),
                "iSize": str(page_size),
                "order": "DATE_DESC",
                "TypeDate": "MODIFICATION",
            }
            r = session.get(urljoin(BASE_URL, SEARCH_PATH), params=params, timeout=timeout)
            soup = BeautifulSoup(r.text, PARSER)

        # Collect candidate links from this page
        page_hrefs = set()
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            # ignore anchors and links to the search page itself
            if href.startswith("#"):
                continue
            # some links are absolute already
            if href.startswith(BASE_URL):
                full = href
            else:
                full = urljoin(BASE_URL, href)

            # Only keep real dossier-like pages (tight and explicit)
            parsed = urlparse(full)
            if parsed.netloc == "www.chd.lu" and parsed.path.startswith((
                "/fr/dossier/",
                "/fr/texte-de-loi/",
            )):
                page_hrefs.add(full)


        # If no new links found on this page, we're done
        if not page_hrefs or page_hrefs.issubset(all_hrefs):
            break

        all_hrefs.update(page_hrefs)
        i_start += page_size

    # Return sorted list
    return sorted(all_hrefs)


def parse_dossier(url: str) -> dict:
    """Parse a dossier detail page and extract required fields.

    Returns a dict with keys:
      law_number, law_type, law_deposit_date, law_evacuation_date,
      law_status, law_title, law_content, law_authors, source_url
    """
    session = requests.Session()
    r = session.get(url, timeout=15)
    soup = BeautifulSoup(r.text, PARSER)

    def text_of(selector: str) -> str | None:
        el = soup.select_one(selector)
        if not el:
            return None
        return " ".join(el.get_text(strip=True).split())

    # law_number: in the large title number element
    law_number = text_of(".chd-pageTitleHeader__title")

    # law_type: try the 'Informations' dl where dt == 'Type' and corresponding dd
    law_type = None
    for dt in soup.select("dl dt"):
        if dt.get_text(strip=True).startswith("Type"):
            dd = dt.find_next_sibling("dd")
            if dd:
                law_type = dd.get_text(strip=True)
            break

    # authors
    law_authors = None
    for dt in soup.select("dl dt"):
        if dt.get_text(strip=True).startswith("Auteur"):
            dd = dt.find_next_sibling("dd")
            if dd:
                law_authors = dd.get_text(strip=True)
            break

    # deposit date
    law_deposit_date = None
    for dt in soup.select("dl dt"):
        if dt.get_text(strip=True).startswith("Date de dépôt"):
            dd = dt.find_next_sibling("dd")
            if dd:
                law_deposit_date = dd.get_text(strip=True)
            break

    # status: from badges near header
    law_status = None
    badge = soup.select_one(".chd-pageTitleHeader__titleBadges .badge-modified")
    if badge:
        law_status = badge.get_text(strip=True)

    # title and content
    law_title = text_of(".chd-wysiwyg.text-large")
    law_content = law_title  # fallback: summary is the main paragraph

    # evacuation date: not present on this dossier page; keep None
    law_evacuation_date = None

    return {
        "law_number": law_number,
        "law_type": law_type,
        "law_deposit_date": law_deposit_date,
        "law_evacuation_date": law_evacuation_date,
        "law_status": law_status,
        "law_title": law_title,
        "law_content": law_content,
        "law_authors": law_authors,
        "source_url": url,
    }


def main() -> None:
    import sys

    # If a URL is provided on the command line, parse that dossier specifically.
    if len(sys.argv) > 1:
        url = sys.argv[1]
        if not url.startswith("http"):
            url = urljoin(BASE_URL, url)
        data = parse_dossier(url)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    # Default behavior: fetch ALL dossier links from all pages.
    print("Fetching all dossier URLs from chd.lu (this may take a moment)...")
    links = fetch_all_dossier_urls(page_size=10)
    if links:
        print(f"\nFound {len(links)} total dossier detail links:")
        for u in links:
            print(u)
    else:
        print("No dossier links found — parsing example dossier /fr/dossier/8695")
        data = parse_dossier(urljoin(BASE_URL, "/fr/dossier/8695"))
        print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
