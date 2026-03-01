#!/usr/bin/env node
/**
 * Google Maps Lead Generator - Fetch leads for a niche + city and export to CSV.
 *
 * Usage:
 *   node get_leads.js --niche "plumber" --city "Austin" --output leads.csv
 *
 * API Docs: https://leadscraper-coral.vercel.app
 */

const https = require("https");
const fs = require("fs");
const path = require("path");

const API_BASE_URL =
  "https://leadscraper-coral.vercel.app/api/v1/leads";

const FIELDS = [
  "businessName",
  "phone",
  "website",
  "address",
  "rating",
  "reviewCount",
];

function parseArgs() {
  const args = process.argv.slice(2);
  const parsed = {};

  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--niche" && args[i + 1]) {
      parsed.niche = args[++i];
    } else if (args[i] === "--city" && args[i + 1]) {
      parsed.city = args[++i];
    } else if ((args[i] === "--output" || args[i] === "-o") && args[i + 1]) {
      parsed.output = args[++i];
    } else if (args[i] === "--json") {
      parsed.json = true;
    } else if (args[i] === "--help" || args[i] === "-h") {
      console.log(`
Google Maps Lead Generator

Usage:
  node get_leads.js --niche <niche> --city <city> [--output <file.csv>] [--json]

Options:
  --niche    Business type (e.g., "plumber", "dentist")
  --city     City name (e.g., "Austin", "New York")
  --output   Save results to a CSV file
  --json     Output raw JSON
  --help     Show this help message

Examples:
  node get_leads.js --niche "plumber" --city "Austin"
  node get_leads.js --niche "dentist" --city "Miami" --output leads.csv

API: https://leadscraper-coral.vercel.app
      `);
      process.exit(0);
    }
  }

  if (!parsed.niche || !parsed.city) {
    console.error('Error: --niche and --city are required.\n');
    console.error('Usage: node get_leads.js --niche "plumber" --city "Austin"');
    process.exit(1);
  }

  return parsed;
}

function fetchLeads(niche, city) {
  return new Promise((resolve, reject) => {
    const params = new URLSearchParams({ niche, city });
    const url = `${API_BASE_URL}?${params.toString()}`;

    console.log(`Fetching leads for '${niche}' in '${city}'...`);

    https
      .get(url, { headers: { "User-Agent": "LeadFinderScript/1.0" } }, (res) => {
        let body = "";
        res.on("data", (chunk) => (body += chunk));
        res.on("end", () => {
          if (res.statusCode !== 200) {
            reject(new Error(`HTTP ${res.statusCode}: ${body}`));
            return;
          }
          try {
            resolve(JSON.parse(body));
          } catch (e) {
            reject(new Error(`Failed to parse response: ${e.message}`));
          }
        });
      })
      .on("error", reject);
  });
}

function escapeCsvField(value) {
  const str = String(value ?? "");
  if (str.includes(",") || str.includes('"') || str.includes("\n")) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

function saveToCsv(leads, outputPath) {
  const header = FIELDS.join(",");
  const rows = leads.map((lead) =>
    FIELDS.map((field) => escapeCsvField(lead[field])).join(",")
  );

  const csv = [header, ...rows].join("\n") + "\n";
  fs.writeFileSync(outputPath, csv, "utf-8");
  console.log(`Saved ${leads.length} leads to ${outputPath}`);
}

function printLeads(leads) {
  leads.forEach((lead, i) => {
    console.log(`\n--- Lead #${i + 1} ---`);
    console.log(`  Business: ${lead.businessName || "N/A"}`);
    console.log(`  Phone:    ${lead.phone || "N/A"}`);
    console.log(`  Website:  ${lead.website || "N/A"}`);
    console.log(`  Address:  ${lead.address || "N/A"}`);
    console.log(
      `  Rating:   ${lead.rating || "N/A"} (${lead.reviewCount || 0} reviews)`
    );
  });
}

async function main() {
  const args = parseArgs();

  try {
    const data = await fetchLeads(args.niche, args.city);

    const leads = data.leads || [];
    const total = data.total || leads.length;

    console.log(`\nFound ${total} leads for '${args.niche}' in '${args.city}'`);

    if (leads.length === 0) {
      console.log("No leads found. Try a different niche or city.");
      return;
    }

    if (args.json) {
      console.log(JSON.stringify(data, null, 2));
    } else {
      printLeads(leads);
    }

    if (args.output) {
      saveToCsv(leads, args.output);
    }

    console.log(
      `\nTip: Try the web app at https://leadscraper-coral.vercel.app for a visual experience!`
    );
  } catch (error) {
    console.error(`Error: ${error.message}`);
    process.exit(1);
  }
}

main();
