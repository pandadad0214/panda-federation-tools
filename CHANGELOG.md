# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed
- Catalog sync and catalog builds retry transient Apify errors (such as HTTP 502), rate limits and network failures with bounded backoff, and still fail if Apify remains unavailable.

### Added
- LobeHub owner manifest (`lhm.plugin.json`) with installation options and all 48 tools, plus LobeHub desktop setup instructions.
- Generate catalog listings, the public MCP catalog, site cards and visibility status from one catalog file, with drift checks and weekly reports.
- MCP Registry publishing now waits for PyPI and retries when the registry has not yet seen a new version.

### Changed
- Mark `international_public_tenders` public in the catalog after its Apify Store listing became public. `bulk_file_image_downloader` stays private.
- Mark `international_public_tenders` and `bulk_file_image_downloader` as private (not public on the Apify Store).
- Release, CI and MCP Registry workflows now enforce lockfile and Ruff checks.

## [1.9.3] - 2026-12-25

### Fixed
- Mark only_new_digest_alerts and bulk_file_image_downloader as not read-only, and describe the Apify Key-Value Store writes (and webhook posts) those tools perform, so the annotations match the behavior Glama scores.

### Changed
- Registry entry `io.github.pandadad0214/panda-research-mcp` (server.json) is marked as a compatibility alias kept for existing installs; new installs should use the focused domain servers.

## [1.9.2] - 2026-12-24

### Added
- Expanded MCP catalog from 42 to 48 tools across all four focused domain servers:
  - `international_public_tenders` (public-funding): UK Find a Tender, UK Contracts Finder, Australia AusTender and Canada CanadaBuys OCDS tenders.
  - `hts_tariff_lookup` (public-funding): official USITC Harmonized Tariff Schedule codes and US import duty rates.
  - `dataset_merge_dedupe` (leads): merge, deduplicate and normalize Apify Datasets, JSON/JSONL/CSV URLs or inline arrays.
  - `only_new_digest_alerts` (web-security): delta tracker for scheduled datasets with `DIGEST.md` and Slack/Discord/JSON webhook alerts.
  - `bulk_file_image_downloader` (research): bulk file & image downloader with MIME filter, SHA-256 dedupe and Key-Value Store URLs.
  - `manual_remake` (research): confusing PDF/photo manual rewrite to clear printable English PDF (free sample mode, Text-only $9, Standard $39).
- Hardened Apify HTTP retries in `apify.py` with `Retry-After` header parsing (capped at 30s) and randomized jitter (`0.75x-1.25x`).
- Added concise top-level `agentSummary` and silent-failure `warning` detection in `server.py` when every returned dataset item contains an `error` key.

## [1.9.1] - 2026-12-17

### Added
- **2026-12-21:** Upgraded `company_website_enricher` to **Website Contact Extractor & Tech Stack Enricher** (v0.2.2): Cloudflare `data-cfemail` & obfuscated email decoding, personal vs role email classification with MX hints, E.164 phones, WhatsApp/Telegram/booking links, contact forms, 11 socials, 155+ tech fingerprints, pasted `domainsText`, per-hop SSRF protection, and dataset `SUMMARY` record.
- New MCP tool now public on the Apify Store (42 tools total): `google_news_monitor` (web-security): only-new Google News articles about brands, competitors or topics, syndicated copies folded into one row, real publisher URLs, mention checked in the headline or article, optional webhook digest.

### Changed
- `broken_link_checker` is now **Broken Link Checker & Redirect Map Validator: Bulk URL Status** (Actor upgraded 2026-12-17, slug unchanged): URL list / redirect map / sitemap mode with a verdict per old URL (correct / works with issues / broken) and reasons, hop-by-hop chains, soft 404 / noindex / canonical checks, monitor name with only-changed billing, up to 10,000 URLs. Crawl mode unchanged. Tool description, catalog, README, llms.txt, llms-full.txt and WebMCP catalog refreshed.
- `bulk_domain_whois_expiry` is now **Domain Availability Checker & WHOIS Expiry (RDAP): Names x TLDs** (Actor upgraded 2026-12-14, slug unchanged): `names` x `tlds` availability mode with brandable prefixes / suffixes / hyphen variants, `status` + `confidence` per domain, DNS-over-HTTPS last-resort fallback, available-first sorting and new `only` filters; only definite answers are billed. Tool description, catalog, README, llms.txt, llms-full.txt and WebMCP catalog refreshed.
- README and llms.txt: no-install job bundle URLs for Apify's hosted MCP server (`https://mcp.apify.com?tools=...`): brand watch, citation safety, new-business outreach, federal bids and funding, healthcare.
- llms-full.txt: cost-control note for agents from the 2026-12-05 audit (no-match runs, invalid input, spend caps, the two tools that charge per item checked or page processed, Overpass busy retries).

## [1.9.0] - 2026-12-03

### Added
- New MCP tool now public on the Apify Store (41 tools total): `hacker_news_mention_monitor` (web-security): only-new, verified Hacker News story and comment mentions of brands, competitors or domains, with front-page flag and an optional webhook digest. TDQS description and `RESULT_CAP_FIELDS` (`maxResults`). Domain map: research 8, public-funding 10, leads 15, web-security 8 (all inside the 3–15 band).

### Changed
- Catalog, tool descriptions, README, llms.txt and llms-full.txt refreshed for the 2026-11-21 Actor updates and the same-day fine-tune pass (correct `applicantTypes` values, new titles, NPI full state names): `reference_checker` now also formats verified references (APA, MLA, BibTeX), `literature_search` gained an experts mode (Researcher & Expert Finder merged in; both old slugs keep working), `pdf_table_extractor` bank-statement and financial-report presets, `grants_finder` applicant-type filter, `npi_provider_lists` common NPI-scraper input names and batch NPI lookup. New titles for PubMed, grants, NPI and PDF tools.

## [1.8.1] - 2026-11-18

### Added
- Official MCP Registry metadata for the stdio umbrella package (`io.github.pandadad0214/panda-federation-tools`), including the required `mcp-name` line in the README. The hosted research subset remains `io.github.pandadad0214/panda-research-mcp`.

## [1.8.0] - 2026-11-10

### Added
- 4 new MCP tools now public on the Apify Store (40 tools total): `colorado_new_business_leads`, `france_company_leads` (leads), `sam_gov_opportunities` (public-funding) and `rss_feed_monitor` (web-security).
- TDQS descriptions and `RESULT_CAP_FIELDS` (`maxResults`) for the 4 new tools.

### Changed
- Domain rebalance to stay inside the 3–15 band: `topic_trends_tracker` moves leads → research, `eu_ted_tenders` moves leads → public-funding (next to `federal_contract_finder` and `sam_gov_opportunities`). Domain map: research 8, public-funding 10, leads 15, web-security 7.
- README / `llms.txt` / `llms-full.txt` / `llms-install.md` / Pages index list the new tools; "Publishing soon" removed (nothing queued).

## [1.7.0] - 2026-11-08

### Added
- 4 new MCP tools now public on the Apify Store (36 tools total): `new_york_new_business_leads`, `h1b_lca_sponsor_leads`, `eu_ted_tenders` (leads) and `broken_link_checker` (web-security).
- Domain map: research 7, public-funding 8, leads 15, web-security 6 (all inside the 3–15 band).
- TDQS descriptions for the 4 new tools; `RESULT_CAP_FIELDS` wiring (`maxResults`, and `maxLinks` for the link checker).

### Changed
- README / `llms.txt` / `llms-full.txt` / `llms-install.md` move these 4 out of "Publishing soon" (nothing is queued now).
- Domain server instructions and scope lines name the new tools and when to use each.

## [1.6.0] - 2026-11-07

### Added
- 5 new MCP tools now public on the Apify Store (32 tools total): `building_permit_leads`, `florida_new_business_leads`, `texas_new_business_leads` (leads), `bulk_domain_whois_expiry` (web-security) and `wayback_snapshot_finder` (research).
- Domain map: research 7, public-funding 8, leads 12, web-security 5 (all inside the 3–15 band).
- TDQS descriptions for the 5 new tools (purpose + nearest sibling, when / when not, billing and parameter interactions, return shape); `RESULT_CAP_FIELDS` maxResults wiring.

### Changed
- README / `llms.txt` / `llms-full.txt` / `llms-install.md` move these 5 out of "Publishing soon" into the domain tables; H-1B LCA Sponsor Leads stays publishing soon.
- Domain server instructions and scope lines name the new tools and when to use each.

## [1.5.0] - 2026-11-06

### Added
- 4 new MCP tools now public on the Apify Store: `nonprofit_leads_irs`, `federal_register_monitor`, `product_recall_monitor`, `vin_decoder_recalls` (27 tools total).
- Domain map: leads 9 tools (adds nonprofit IRS); public-funding 8 tools (adds Federal Register, product recalls, VIN decoder).

### Changed
- README / `llms.txt` / `llms-full.txt` move these 4 out of "Publishing soon"; Building Permit, Florida New Business and Bulk Domain WHOIS remain publishing soon.
- TDQS descriptions for the 4 new tools; `RESULT_CAP_FIELDS` maxResults wiring; domain server instructions and counts.

## [1.4.0] - 2026-11-05

### Added
- Four focused domain MCP entry points for TDQS / Glama Tool Count (3–15 tools): `panda-research-tools` (6), `panda-public-funding-tools` (5), `panda-leads-tools` (8), `panda-web-security-tools` (4). Console scripts plus `PFT_DOMAIN` env (`research` | `public-funding` | `leads` | `web-security`).
- Domain-specific MCP `instructions` strings naming sibling servers and when to use each tool set.
- `domains.py` map + `filter_catalog()`; unit tests for domain counts and partition coverage.
- Per-tool description upgrades across all 23 tools (Purpose / Usage / Behavior / Parameters checklist); source `scripts/tool_descriptions.json`, merged by `build_catalog.py`; Behavior suffix generated in `catalog.py`.

### Changed
- This package is the **index + compatibility surface**. README / llms.txt lead with the four focused servers; the 23-tool mega-server remains when `PFT_DOMAIN` is unset.
- `server.json` title/description clarify the hosted Apify endpoint is the research subset in the official MCP Registry, not the full index.

## [1.3.0] - 2026-11-04
### Added
- 5 new MCP tools, now public on the Apify Store: `website_change_monitor`, `sbir_sttr_topic_radar`, `sec_financials_excel`, `clinical_trial_leads` and the free `hidden_ai_instructions_scanner` (23 tools in total).
- `run_max_items` also caps results on `sbir_sttr_topic_radar`, `clinical_trial_leads` and `hidden_ai_instructions_scanner`.

### Changed
- README, `llms.txt` and `llms-full.txt` move these 5 out of "Publishing soon"; Nonprofit Leads, Federal Register Monitor, Product Recall Monitor and VIN Decoder + Recalls are still publishing soon.

## [1.2.0] - 2026-11-04

### Added
- Claude Desktop extension (`.mcpb`) attached to every Release: double-click to install, with a secure token prompt.
- One-click "Add to Cursor" button, and `install.sh` / `install.ps1` helpers.
- Release workflow: on a version tag CI tests, builds the wheel, sdist and `.mcpb`, writes `SHA256SUMS.txt` and creates the GitHub Release. PyPI publishing via Trusted Publishing (no stored token).

### Changed
- README now leads with Install / Use; developer docs moved to "For developers".

## [1.1.1] - 2026-11-03

### Fixed
- `run_max_items` now also sets each Actor's own result limit (for example `maxResults`, `maxDomains`, `maxReferences`) when you leave it unset, so a small `run_max_items` means a small bill and not just a shorter reply. Apify's `maxItems` is not enforced for pay-per-event Actors, which is how these tools are priced. The returned dataset is also limited to `run_max_items`.
- Docs and server instructions now name the per-row summary field correctly (`summary` on the research tools, `agentSummary` on the lead, audit and monitoring tools).

## [1.1.0] - 2026-11-03

### Added
- MCP progress notifications every few seconds while an Actor runs, so clients with request timeouts keep waiting on long runs.
- `Dockerfile` (non-root, stdio) with a CI job that builds and smoke-tests it, and `glama.json` for the Glama MCP directory.
- `py.typed` marker, fuller PyPI classifiers and keywords, Documentation and Source URLs.
- Issue templates, a pull request template, and Dependabot for the Docker base image.
- 16 more tests (46 total): retry safety, connection failures, non-JSON replies, progress, output trimming, run-option defaults, bad environment values, `--version`, and checks that README and `llms-full.txt` prices and install tags match the live catalog.

### Changed
- Retries are now limited to cases where Apify never started a run (HTTP 429 or a failed connection). 5xx replies and dropped connections are no longer retried, so a retry can never start a second, double-charged run.
- Large results are trimmed to whole items so the text sent to the model is always valid JSON (with a `truncated` note); every item stays in `structuredContent`.
- Clearer timeout message (runs that hit `run_timeout_secs` are stopped; partial results stay in the run's dataset).
- Invalid `PANDA_*` environment values now fall back to the defaults with a warning instead of stopping the server.

### Fixed
- `llms-full.txt` now lists all three PDF Table Extractor prices; Apify security contact link in `SECURITY.md`.

## [1.0.0] - 2026-11-03

### Added
- Open-source MCP server (`panda-federation-tools`, Python, stdio) exposing 18 public Panda Federation Apify Actors as tools, with input schemas generated from each Actor's published input schema.
- Strict input validation, per-call spending cap, item cap and timeout, one retry on transient Apify errors, and token redaction in every error.
- `scripts/build_catalog.py` to regenerate the tool catalog from the Apify Store.
- Offline test suite, GitHub Actions CI (ruff, mypy, pytest on Python 3.11–3.13, pip-audit, package build), CodeQL and Dependabot.
- `SECURITY.md`, `CONTRIBUTING.md`, this changelog, client setup for Claude Desktop, Claude Code, Cursor and VS Code, and an M8ven trust badge.

### Earlier
- Tool index (`README.md`, `llms.txt`, `llms-full.txt`), MIT license and `server.json` for the hosted Academic Research MCP Server (`io.github.pandadad0214/panda-research-mcp`, version 1.0.0) in the official MCP Registry.

[Unreleased]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.9.3...HEAD
[1.9.3]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.9.2...v1.9.3
[1.9.2]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.9.1...v1.9.2
[1.9.1]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.9.0...v1.9.1
[1.9.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.8.1...v1.9.0
[1.8.1]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.8.0...v1.8.1
[1.8.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.5.0...v1.6.0
[1.5.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/pandadad0214/panda-federation-tools/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/pandadad0214/panda-federation-tools/releases/tag/v1.0.0
