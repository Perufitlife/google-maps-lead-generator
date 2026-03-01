#!/usr/bin/env python3
"""
Lead Enrichment Script - Visit lead websites and extract email addresses.

Takes a CSV of leads (with a 'website' column) and visits each website to
find email addresses using regex pattern matching on the page HTML.

Usage:
    python enrich_leads.py --input leads.csv --output enriched_leads.csv

API Docs: https://leadscraper-coral.vercel.app
"""

import argparse
import csv
import re
import sys
import time
import urllib.request
import urllib.error
import urllib.parse
from html.parser import HTMLParser


# Delay between website visits (seconds)
REQUEST_DELAY = 1.5

# Timeout for website requests (seconds)
REQUEST_TIMEOUT = 10

# Email regex pattern
EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)

# Common false-positive email patterns to filter out
BLACKLISTED_DOMAINS = {
    "example.com",
    "domain.com",
    "email.com",
    "yoursite.com",
    "yourdomain.com",
    "company.com",
    "test.com",
    "sentry.io",
    "wixpress.com",
    "w3.org",
    "schema.org",
    "googleapis.com",
    "gravatar.com",
    "wordpress.org",
}

# Common pages to check for contact info
CONTACT_PATHS = [
    "",          # Homepage
    "/contact",
    "/contact-us",
    "/about",
    "/about-us",
]


class HTMLTextExtractor(HTMLParser):
    """Simple HTML parser that extracts visible text content."""

    def __init__(self):
        super().__init__()
        self.text_parts = []
        self._skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = False

    def handle_data(self, data):
        if not self._skip:
            self.text_parts.append(data)

    def get_text(self):
        return " ".join(self.text_parts)


def extract_emails_from_html(html: str) -> set:
    """Extract email addresses from HTML content."""
    emails = set()

    # Search raw HTML (catches mailto: links and hidden emails)
    raw_matches = EMAIL_PATTERN.findall(html)
    emails.update(raw_matches)

    # Also extract text and search there
    try:
        extractor = HTMLTextExtractor()
        extractor.feed(html)
        text = extractor.get_text()
        text_matches = EMAIL_PATTERN.findall(text)
        emails.update(text_matches)
    except Exception:
        pass

    # Filter out blacklisted domains and image file extensions
    filtered = set()
    for email in emails:
        email = email.lower().strip().rstrip(".")
        domain = email.split("@")[-1]

        if domain in BLACKLISTED_DOMAINS:
            continue
        if email.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")):
            continue
        if len(email) > 80:
            continue

        filtered.add(email)

    return filtered


def fetch_page(url: str) -> str:
    """Fetch a web page and return its HTML content."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; LeadFinderBot/1.0; +https://leadscraper-coral.vercel.app)",
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(charset, errors="replace")
    except Exception:
        return ""


def find_emails_for_website(website: str) -> set:
    """Visit a website and its common contact pages to find emails."""
    if not website or website.strip() in ("", "N/A", "n/a", "None"):
        return set()

    # Normalize the URL
    website = website.strip().rstrip("/")
    if not website.startswith(("http://", "https://")):
        website = "https://" + website

    all_emails = set()

    for path in CONTACT_PATHS:
        url = website + path
        html = fetch_page(url)
        if html:
            emails = extract_emails_from_html(html)
            all_emails.update(emails)

        # Small delay between pages on the same site
        if path != CONTACT_PATHS[-1]:
            time.sleep(0.5)

    return all_emails


def main():
    parser = argparse.ArgumentParser(
        description="Enrich leads CSV with email addresses found on business websites."
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Input CSV file with leads (must have a 'website' column)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="enriched_leads.csv",
        help="Output CSV file (default: enriched_leads.csv)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=REQUEST_DELAY,
        help=f"Delay between website visits in seconds (default: {REQUEST_DELAY})",
    )

    args = parser.parse_args()

    # Read input CSV
    leads = []
    with open(args.input, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            print("Error: Input CSV is empty.", file=sys.stderr)
            sys.exit(1)

        fieldnames = reader.fieldnames
        if "website" not in [f.strip().lower() for f in fieldnames]:
            print(
                f"Error: Input CSV must have a 'website' column. Found: {fieldnames}",
                file=sys.stderr,
            )
            sys.exit(1)

        for row in reader:
            leads.append(row)

    print(f"Loaded {len(leads)} leads from {args.input}")

    if not leads:
        print("No leads found in input CSV.")
        return

    # Add 'emails' to output fieldnames
    output_fieldnames = list(fieldnames) + ["emails"]

    # Process each lead
    enriched_count = 0

    for idx, lead in enumerate(leads, 1):
        website = lead.get("website", "").strip()
        business = lead.get("businessName", lead.get("business_name", "Unknown"))

        print(f"[{idx}/{len(leads)}] {business}", end=" ")

        if not website or website in ("N/A", "n/a", "None", ""):
            print("- no website, skipping")
            lead["emails"] = ""
            continue

        print(f"({website})", end=" ")
        emails = find_emails_for_website(website)

        if emails:
            lead["emails"] = "; ".join(sorted(emails))
            enriched_count += 1
            print(f"-> found {len(emails)} email(s): {lead['emails']}")
        else:
            lead["emails"] = ""
            print("-> no emails found")

        # Rate limiting between sites
        if idx < len(leads):
            time.sleep(args.delay)

    # Save results
    print(f"\n{'='*50}")
    print(f"Enrichment complete: found emails for {enriched_count}/{len(leads)} leads")

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=output_fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(leads)

    print(f"Saved to {args.output}")
    print(f"\nTip: Try the web app at https://leadscraper-coral.vercel.app for a visual experience!")


if __name__ == "__main__":
    main()
