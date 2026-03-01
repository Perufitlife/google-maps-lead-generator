#!/usr/bin/env python3
"""
Google Maps Lead Generator - Fetch leads for a niche + city and export to CSV.

Usage:
    python get_leads.py --niche "plumber" --city "Austin" --output leads.csv

API Docs: https://leadscraper-coral.vercel.app
"""

import argparse
import csv
import json
import sys
import urllib.request
import urllib.parse
import urllib.error


API_BASE_URL = "https://leadscraper-coral.vercel.app/api/v1/leads"

FIELDNAMES = [
    "businessName",
    "phone",
    "website",
    "address",
    "rating",
    "reviewCount",
]


def fetch_leads(niche: str, city: str) -> dict:
    """Fetch leads from the LeadFinder API."""
    params = urllib.parse.urlencode({"niche": niche, "city": city})
    url = f"{API_BASE_URL}?{params}"

    print(f"Fetching leads for '{niche}' in '{city}'...")

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "LeadFinderScript/1.0"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Connection error: {e.reason}", file=sys.stderr)
        sys.exit(1)


def save_to_csv(leads: list, output_path: str) -> None:
    """Save leads to a CSV file."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(leads)

    print(f"Saved {len(leads)} leads to {output_path}")


def print_leads(leads: list) -> None:
    """Print leads to stdout in a readable format."""
    for i, lead in enumerate(leads, 1):
        print(f"\n--- Lead #{i} ---")
        print(f"  Business: {lead.get('businessName', 'N/A')}")
        print(f"  Phone:    {lead.get('phone', 'N/A')}")
        print(f"  Website:  {lead.get('website', 'N/A')}")
        print(f"  Address:  {lead.get('address', 'N/A')}")
        print(f"  Rating:   {lead.get('rating', 'N/A')} ({lead.get('reviewCount', 0)} reviews)")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch business leads from Google Maps using the free LeadFinder API."
    )
    parser.add_argument("--niche", required=True, help='Business type, e.g. "plumber"')
    parser.add_argument("--city", required=True, help='City name, e.g. "Austin"')
    parser.add_argument("--output", "-o", default=None, help="Output CSV file path (optional)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of formatted text")

    args = parser.parse_args()

    data = fetch_leads(args.niche, args.city)

    leads = data.get("leads", [])
    total = data.get("total", len(leads))

    print(f"\nFound {total} leads for '{args.niche}' in '{args.city}'")

    if not leads:
        print("No leads found. Try a different niche or city.")
        return

    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print_leads(leads)

    if args.output:
        save_to_csv(leads, args.output)

    print(f"\nTip: Try the web app at https://leadscraper-coral.vercel.app for a visual experience!")


if __name__ == "__main__":
    main()
