# Google Maps Lead Generator - Free API + Scripts

[![npm version](https://img.shields.io/npm/v/leadfinder-api.svg)](https://www.npmjs.com/package/leadfinder-api)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

> Extract business leads from Google Maps for free. Get phone numbers, websites, addresses, ratings, and more. No API key required.

**Generate hundreds of B2B leads in minutes** using the free LeadFinder API. Perfect for sales prospecting, cold outreach, CRM enrichment, and local business research.

---

<p align="center">
  <a href="https://leadscraper-coral.vercel.app">
    <img src="https://img.shields.io/badge/%F0%9F%9A%80%20Try%20It%20Now-LeadFinder%20App-blue?style=for-the-badge&logoColor=white" alt="Try it now" />
  </a>
</p>

<h3 align="center">
  <a href="https://leadscraper-coral.vercel.app">leadscraper-coral.vercel.app</a> &mdash; Free web app with export to CSV
</h3>

---

## What You Get

Each lead returned by the API includes:

| Field | Description | Example |
|-------|-------------|---------|
| `businessName` | Company name | "Joe's Plumbing" |
| `phone` | Phone number | "(555) 123-4567" |
| `website` | Business website | "https://joesplumbing.com" |
| `address` | Full street address | "123 Main St, Austin, TX" |
| `rating` | Google Maps rating | 4.8 |
| `reviewCount` | Number of reviews | 142 |

## Quick Start

### Option 1: Use the Web App (No Code)

Go to **[leadscraper-coral.vercel.app](https://leadscraper-coral.vercel.app)** and start searching immediately. Export results to CSV with one click.

### Option 2: Use cURL (Fastest)

```bash
curl "https://leadscraper-coral.vercel.app/api/v1/leads?niche=plumber&city=Austin"
```

### Option 3: Use the npm Package

```bash
npm install leadfinder-api
```

```javascript
const { findLeads } = require('leadfinder-api');

const results = await findLeads({ niche: 'plumber', city: 'Austin' });
console.log(results.leads);
```

### Option 4: Use the Python Script

```bash
git clone https://github.com/Perufitlife/google-maps-lead-generator.git
cd google-maps-lead-generator
pip install requests
python scripts/get_leads.py --niche "plumber" --city "Austin" --output leads.csv
```

### Option 5: Use the Node.js Script

```bash
git clone https://github.com/Perufitlife/google-maps-lead-generator.git
cd google-maps-lead-generator
npm install node-fetch
node scripts/get_leads.js --niche "plumber" --city "Austin" --output leads.csv
```

## Free API Reference

**Base URL:**

```
https://leadscraper-coral.vercel.app/api/v1/leads
```

**Parameters:**

| Parameter | Required | Description |
|-----------|----------|-------------|
| `niche` | Yes | Business type / keyword (e.g., "dentist", "plumber", "restaurant") |
| `city` | Yes | City name (e.g., "Austin", "New York", "London") |

**Example Request:**

```bash
curl "https://leadscraper-coral.vercel.app/api/v1/leads?niche=dentist&city=Miami"
```

**Example Response:**

```json
{
  "leads": [
    {
      "businessName": "Bright Smile Dental",
      "phone": "(305) 555-0123",
      "website": "https://brightsmile.com",
      "address": "456 Ocean Drive, Miami, FL 33139",
      "rating": 4.9,
      "reviewCount": 312
    }
  ],
  "total": 20,
  "query": {
    "niche": "dentist",
    "city": "Miami"
  }
}
```

## Code Examples

### Python

```python
import requests

response = requests.get(
    "https://leadscraper-coral.vercel.app/api/v1/leads",
    params={"niche": "plumber", "city": "Austin"}
)

data = response.json()
print(f"Found {data['total']} leads")

for lead in data["leads"]:
    print(f"{lead['businessName']} - {lead['phone']} - {lead['website']}")
```

### Node.js

```javascript
const fetch = require('node-fetch');

async function getLeads(niche, city) {
  const url = `https://leadscraper-coral.vercel.app/api/v1/leads?niche=${encodeURIComponent(niche)}&city=${encodeURIComponent(city)}`;
  const response = await fetch(url);
  const data = await response.json();

  console.log(`Found ${data.total} leads`);
  data.leads.forEach(lead => {
    console.log(`${lead.businessName} - ${lead.phone} - ${lead.website}`);
  });

  return data;
}

getLeads('plumber', 'Austin');
```

### cURL + jq

```bash
# Get leads and pretty-print
curl -s "https://leadscraper-coral.vercel.app/api/v1/leads?niche=plumber&city=Austin" | jq '.leads[] | {name: .businessName, phone: .phone, website: .website}'

# Save directly to CSV
curl -s "https://leadscraper-coral.vercel.app/api/v1/leads?niche=plumber&city=Austin" | jq -r '.leads[] | [.businessName, .phone, .website, .address, .rating, .reviewCount] | @csv' > leads.csv
```

### Using the `leadfinder-api` npm Package

```bash
npm install leadfinder-api
```

```javascript
const { findLeads } = require('leadfinder-api');

(async () => {
  // Simple search
  const results = await findLeads({ niche: 'dentist', city: 'Los Angeles' });

  console.log(`Found ${results.total} leads`);
  results.leads.forEach(lead => {
    console.log(`${lead.businessName} | ${lead.phone} | ${lead.website}`);
  });
})();
```

## Included Scripts

| Script | Description |
|--------|-------------|
| [`scripts/get_leads.py`](scripts/get_leads.py) | Python: Fetch leads for a niche + city, export to CSV |
| [`scripts/get_leads.js`](scripts/get_leads.js) | Node.js: Fetch leads for a niche + city, export to CSV |
| [`scripts/bulk_search.py`](scripts/bulk_search.py) | Python: Bulk search from a CSV of niche + city combinations |
| [`scripts/enrich_leads.py`](scripts/enrich_leads.py) | Python: Visit lead websites and extract email addresses |

### Bulk Search (Multiple Niches & Cities)

Search dozens of niche+city combinations at once using a CSV file:

```bash
python scripts/bulk_search.py --input sample-input.csv --output all_leads.csv
```

The input CSV should have two columns: `niche` and `city`. See [`sample-input.csv`](sample-input.csv) for an example.

### Email Enrichment

After collecting leads, find email addresses by visiting each website:

```bash
python scripts/enrich_leads.py --input leads.csv --output enriched_leads.csv
```

This script visits each lead's website and extracts email addresses found on the page.

## Use Cases

- **Sales Prospecting** - Build targeted lead lists for cold outreach campaigns
- **B2B Lead Generation** - Find local businesses in any niche and any city
- **CRM Enrichment** - Bulk import business data into your CRM (HubSpot, Salesforce, etc.)
- **Market Research** - Analyze local business landscapes and competition
- **Real Estate** - Find property management companies, agents, and contractors
- **Agency Outreach** - Find potential clients for your marketing or web design agency
- **Local SEO** - Research local businesses for SEO audits and proposals

## Frequently Asked Questions

### Is this free?

Yes. The API and web app at [leadscraper-coral.vercel.app](https://leadscraper-coral.vercel.app) are free to use.

### Do I need an API key?

No. The API requires no authentication and no API key.

### What data can I extract from Google Maps?

Business name, phone number, website URL, full address, Google rating (1-5 stars), and review count.

### Can I use this for commercial purposes?

Yes. The data is sourced from publicly available Google Maps listings. This project is MIT licensed.

### How many leads can I get?

Each API call returns up to 20 leads. Use the bulk search script to search many niches and cities.

## Contributing

Contributions are welcome! Feel free to:

- Add scripts in other languages (Go, Ruby, PHP, etc.)
- Improve the email enrichment script
- Add integrations with CRMs
- Report bugs or suggest features

## Related

- [LeadFinder Web App](https://leadscraper-coral.vercel.app) - Free web-based lead generation tool
- [`leadfinder-api`](https://www.npmjs.com/package/leadfinder-api) - Official npm package

## License

MIT License - see [LICENSE](LICENSE) for details.

---

<p align="center">
  <b>Built with the free <a href="https://leadscraper-coral.vercel.app">LeadFinder API</a></b>
</p>

<p align="center">
  <a href="https://leadscraper-coral.vercel.app">
    <img src="https://img.shields.io/badge/Get%20Leads%20Now-Free-success?style=for-the-badge" alt="Get Leads Now" />
  </a>
</p>
