#!/usr/bin/env python3
"""
Google Maps Lead Generator - Bulk search from a CSV of niche + city combinations.

Reads an input CSV with 'niche' and 'city' columns and fetches leads for each
combination, saving all results to a single output CSV.

Usage:
    python bulk_search.py --input sample-input.csv --output all_leads.csv

Input CSV format:
    niche,city
    plumber,Austin
    dentist,Miami

API Docs: https://leadscraper-coral.vercel.app
"""

import argparse
import csv
import json
import sys
import time
import urllib.request
import urllib.parse
import urllib.error


API_BASE_URL = "https://leadscraper-coral.vercel.app/api/v1/leads"

FIELDNAMES = [
    "niche",
    "city",
    "businessName",
    "phone",
    "website",
    "address",
    "rating",
    "reviewCount",
]

# Delay between API requests (seconds) to be respectful
REQUEST_DELAY = 1.0


def fetch_leads(niche: str, city: str) -> dict:
    """Fetch leads from the LeadFinder API."""
    params = urllib.parse.urlencode({"niche": niche, "city": city})
    url = f"{API_BASE_URL}?{params}"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "LeadFinderScript/1.0"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data
    except urllib.error.HTTPError as e:
        print(f"  HTTP Error {e.code}: {e.reason}", file=sys.stderr)
        return {"leads": [], "total": 0}
    except urllib.error.URLError as e:
        print(f"  Connection error: {e.reason}", file=sys.stderr)
        return {"leads": [], "total": 0}


def read_input_csv(input_path: str) -> list:
    """Read niche+city pairs from input CSV."""
    pairs = []
    with open(input_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        # Validate columns
        if not reader.fieldnames:
            print("Error: Input CSV is empty.", file=sys.stderr)
            sys.exit(1)

        # Normalize header names (strip whitespace, lowercase)
        headers = [h.strip().lower() for h in reader.fieldnames]
        if "niche" not in headers or "city" not in headers:
            print(
                f"Error: Input CSV must have 'niche' and 'city' columns. Found: {reader.fieldnames}",
                file=sys.stderr,
            )
            sys.exit(1)

        for row in reader:
            # Normalize keys
            normalized = {k.strip().lower(): v.strip() for k, v in row.items()}
            niche = normalized.get("niche", "").strip()
            city = normalized.get("city", "").strip()
            if niche and city:
                pairs.append((niche, city))

    return pairs


def main():
    parser = argparse.ArgumentParser(
        description="Bulk search Google Maps leads from a CSV of niche + city combinations."
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Input CSV file with 'niche' and 'city' columns",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="bulk_leads.csv",
        help="Output CSV file (default: bulk_leads.csv)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=REQUEST_DELAY,
        help=f"Delay between requests in seconds (default: {REQUEST_DELAY})",
    )

    args = parser.parse_args()

    # Read input
    pairs = read_input_csv(args.input)
    print(f"Loaded {len(pairs)} niche+city combinations from {args.input}")

    if not pairs:
        print("No valid niche+city pairs found in input CSV.")
        return

    # Fetch leads for each pair
    all_leads = []
    total_found = 0

    for idx, (niche, city) in enumerate(pairs, 1):
        print(f"\n[{idx}/{len(pairs)}] Searching '{niche}' in '{city}'...", end=" ")

        data = fetch_leads(niche, city)
        leads = data.get("leads", [])
        count = len(leads)
        total_found += count

        print(f"found {count} leads")

        # Tag each lead with the search niche and city
        for lead in leads:
            lead["niche"] = niche
            lead["city"] = city
            all_leads.append(lead)

        # Rate limiting
        if idx < len(pairs):
            time.sleep(args.delay)

    # Save results
    print(f"\n{'='*50}")
    print(f"Total: {total_found} leads from {len(pairs)} searches")

    if all_leads:
        with open(args.output, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(all_leads)

        print(f"Saved to {args.output}")
    else:
        print("No leads found across any searches.")

    print(f"\nTip: Try the web app at https://leadscraper-coral.vercel.app for a visual experience!")


if __name__ == "__main__":
    main()
