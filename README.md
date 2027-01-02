# Panda Federation Tools

<!-- mcp-name: io.github.pandadad0214/panda-federation-tools -->

[![MCP Badge](https://lobehub.com/badge/mcp/pandadad0214-panda-federation-tools)](https://lobehub.com/mcp/pandadad0214-panda-federation-tools)

Give Claude, Cursor or any MCP client 48 public-data tools for research, US federal funding, B2B leads and web security, split into four focused servers. Each tool runs an Apify Actor on your own Apify account over official open data, priced per result (most $0.001–$0.004), and the free plan's $5 monthly credit covers trying them.

> **Free demo:** Blank input on a pay-per-event Actor runs a free demo of up to 5 rows (fewer where one sample is the natural unit), marked `demo: true`, with no per-result charge; the small Apify Actor-start fee can still apply. The Hidden AI Instructions Scanner is free.

> **What it is not:** not a hosted SaaS or LLM wrapper — this is a free, MIT-licensed local Python MCP server (`uvx panda-federation-tools`). **Pricing:** free to install; each Apify Actor run bills per event to your own Apify account ([live list rates](https://pandafederation.com/pricing.html)). **Product page:** [pandafederation.com/mcp.html](https://pandafederation.com/mcp.html).

[![PyPI](https://img.shields.io/pypi/v/panda-federation-tools)](https://pypi.org/project/panda-federation-tools/)
[![Latest Release](https://img.shields.io/github/v/release/pandadad0214/panda-federation-tools?label=latest%20release)](https://github.com/pandadad0214/panda-federation-tools/releases/latest)
[![M8ven Score](https://m8ven.ai/badge/mcp/pandadad0214-panda-federation-tools-ta5xv3?v=eebc91f7834ff2dc3922a4031d7790f2)](https://m8ven.ai/mcp/pandadad0214-panda-federation-tools-ta5xv3?s=readme)
[![CI](https://github.com/pandadad0214/panda-federation-tools/actions/workflows/ci.yml/badge.svg)](https://github.com/pandadad0214/panda-federation-tools/actions/workflows/ci.yml)
[![CodeQL](https://github.com/pandadad0214/panda-federation-tools/actions/workflows/codeql.yml/badge.svg)](https://github.com/pandadad0214/panda-federation-tools/actions/workflows/codeql.yml)
[![MCP Registry](https://img.shields.io/badge/MCP_Registry-io.github.pandadad0214%2Fpanda--research--mcp-blue)](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.pandadad0214)
[![Apify Store](https://img.shields.io/badge/Apify_Store-pandadad0214-00a3ff)](https://apify.com/pandadad0214)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Approved on SaaSHub](https://cdn-b.saashub.com/img/badges/approved-color.png?v=1)](https://www.saashub.com/panda-federation-tools?utm_source=badge&utm_campaign=badge&utm_content=panda-federation-tools&badge_variant=color&badge_kind=approved)
[![Listed on Submit AI Tools](https://submitaitools.org/static_submitaitools/images/submitaitools.png)](https://submitaitools.org/pandadad0214-github-io-panda-federation-tools/)
[![Featured on TrustedMCP](https://trustedmcp.io/badge/s/5i9jxtssjsksrhl6bhv6.svg)](https://trustedmcp.io/l/5i9jxtssjsksrhl6bhv6)
[![pandadad0214/panda-federation-tools MCP server](https://glama.ai/mcp/servers/pandadad0214/panda-federation-tools/badges/score.svg)](https://glama.ai/mcp/servers/pandadad0214/panda-federation-tools)
[![#1 on MCP Hunter, Week 48, 2026](https://mcp-hunter.com/week/2026/48/badge/1.svg?style=pill)](https://mcp-hunter.com/week/2026/48)
[![Listed on MCP Collection](https://mcpcollection.com/badge/panda-federation-tools.svg)](https://mcpcollection.com/server/panda-federation-tools)

**[⬇ Download the latest Release](https://github.com/pandadad0214/panda-federation-tools/releases/latest)** · [Changelog](CHANGELOG.md)

**Product catalog:** [pandafederation.com/mcp.html](https://pandafederation.com/mcp.html) · **Free keyless Remote MCP:** `https://mcp.pandafederation.com/mcp` ([setup](https://pandafederation.com/mcp/remote/))

## Part of [Panda Federation](https://pandafederation.com/)

[![Part of Panda Federation](https://pandafederation.com/assets/badge.svg)](https://pandafederation.com/)

This project is a module of the Panda Federation — public-data tools, MCP servers, and local-first apps in one catalog. See the rest of the work, including books when they publish and the matching free or paid editions of this tool, at the [official site](https://pandafederation.com/).

Follow on X: [@PandaFedHQ](https://x.com/PandaFedHQ)

## How to use this

```bash
uvx --from panda-federation-tools panda-research-tools
```

1. **Get a free Apify token** at [console.apify.com/settings/integrations](https://console.apify.com/settings/integrations) and install [uv](https://docs.astral.sh/uv/getting-started/installation/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`).
2. **Pick one domain server** from the table below (research, public funding, leads or web security) and add it to your MCP client with `APIFY_TOKEN` in its env (copy-paste configs below).
3. **Ask in plain words**, e.g. "Check these 12 references for fake or retracted papers." Start with one or two inputs, read the `summary` / `agentSummary` line, then widen.

No install? Use the hosted research subset (see [Hosted options](#hosted-options-no-install)). Need zero setup and zero API key? Connect to our free keyless Remote MCP at `https://mcp.pandafederation.com/mcp` ([9 free public-data tools](https://pandafederation.com/mcp/remote/)). Full catalog and chooser: [pandafederation.com/mcp.html](https://pandafederation.com/mcp.html).

**14 free tools in your browser (no signup — [browse all](https://pandafederation.com/tools/)):** [Citation Checker](https://pandafederation.com/tools/citation-checker/) · [Federal Register](https://pandafederation.com/tools/federal-register/) · [US & EU Government Tenders Search](https://pandafederation.com/tools/us-eu-public-tenders/) · [US HTS Tariff & Duty Rate Lookup](https://pandafederation.com/tools/hts-tariff-lookup/) · [CSV & JSON Dataset Merge, Dedupe & Clean](https://pandafederation.com/tools/dataset-merge-dedupe/) · [Hidden AI Prompt-Injection & Invisible Text Scanner](https://pandafederation.com/tools/hidden-ai-scanner/) · [International Public Tenders Explorer](https://pandafederation.com/tools/intl-public-tenders/) · [US Product Recalls Lookup](https://pandafederation.com/tools/us-product-recalls/) · [US Federal Grants & SBIR/STTR Deadline Tracker](https://pandafederation.com/tools/us-federal-grants/) · [VIN Decoder & NHTSA Safety Recall Lookup](https://pandafederation.com/tools/vin-recall-lookup/) · [H-1B LCA Visa Sponsor & Wage Explorer](https://pandafederation.com/tools/h1b-visa-sponsors/) · [Free SPF, DKIM & DMARC Checker](https://pandafederation.com/tools/email-security-checker/) · [Free Domain WHOIS & RDAP Lookup](https://pandafederation.com/tools/domain-whois-lookup/) · [Free NPI Lookup](https://pandafederation.com/tools/npi-lookup/)

## For AI agents

| Field | Value |
| --- | --- |
| Purpose | MCP index + four focused public-data servers that run Panda Federation Apify Actors and return structured rows. |
| Use when | A task needs scholarly checks, federal grants/contracts/filings, public B2B or local leads, or email/site/agent-safety audits from official sources. |
| Do not use when | You need logged-in, paywalled or LinkedIn data, or a general web search; load only the one domain server the task needs, not the 48-tool umbrella. |
| Install | `uvx --from panda-federation-tools <panda-research-tools\|panda-public-funding-tools\|panda-leads-tools\|panda-web-security-tools>` |
| Auth | `APIFY_TOKEN` env var (your own Apify account; runs bill there). |
| Outputs | JSON rows per result plus a one-line `summary` / `agentSummary` and a `SUMMARY` record with a takeaway and suggested next tool. |
| Side effects and cost | Starts Apify runs on your account; pay per result (prices in [Pricing](#pricing)); empty runs are not charged per result; `run_max_charge_usd` caps a run. Read-only on third-party sites. |
| Machine-readable docs | [`llms.txt`](llms.txt), [`llms-full.txt`](llms-full.txt), [`llms-install.md`](llms-install.md), [`server.json`](server.json) |

## Install for your client (focused servers)

**You need:** a free [Apify API token](https://console.apify.com/settings/integrations) (the free plan includes $5/month) and [uv](https://docs.astral.sh/uv/getting-started/installation/) (one command: `curl -LsSf https://astral.sh/uv/install.sh | sh`, or on Windows `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"`).

Replace `apify_api_YOUR_TOKEN` below with your token, and never commit a file that contains it.

| Domain package | Tools | Scope | One-liner |
|---|---|---|---|
| [`panda-research-tools`](https://github.com/pandadad0214/panda-research-tools) | 10 | Scholarly integrity, papers & trends | `uvx --from panda-federation-tools panda-research-tools` |
| [`panda-public-funding-tools`](https://github.com/pandadad0214/panda-public-funding-tools) | 12 | Public money (grants, contracts, SAM.gov bids, EU tenders), filings & safety monitors | `uvx --from panda-federation-tools panda-public-funding-tools` |
| [`panda-leads-tools`](https://github.com/pandadad0214/panda-leads-tools) | 16 | Public leads & enrichment | `uvx --from panda-federation-tools panda-leads-tools` |
| [`panda-web-security-tools`](https://github.com/pandadad0214/panda-web-security-tools) | 10 | Site / email / agent safety & monitors | `uvx --from panda-federation-tools panda-web-security-tools` |

Or set `PFT_DOMAIN` to `research` | `public-funding` | `leads` | `web-security` while running `uvx panda-federation-tools`.

Each domain also has its own thin GitHub repo (same console script names via `uvx <package>` once published on PyPI).

### Related offline guidance (not an Apify wrapper)

[Quiet File Team MCP](https://github.com/pandadad0214/quiet-file-team-mcp) is a separate focused server with six free offline tools: `explain_method`, `generate_team_config`, `generate_early_exit`, `validate_layout_manifest`, `draft_workflow` and `draft_owner_batch`. It does not read arbitrary files, call network APIs, or wrap Actors.

### Related document tool (not an MCP wrapper)

[Manual Remake](https://apify.com/pandadad0214/manual-remake) rewrites a confusing PDF or photo manual into a clear printable English PDF. Free sample (no upload, no key), Text-only, and Standard share one Actor page — see the Store README for switch steps.


Quiet File Team MCP install: `uvx --from git+https://github.com/pandadad0214/quiet-file-team-mcp.git@v0.1.0 quiet-file-team-mcp`. The file-first Bash core is free at [quiet-file-team](https://github.com/pandadad0214/quiet-file-team); a paid setup kit is live on [Agensi](https://agensi.io/skills/quiet-file-team-setup-kit) ($29 one-time) and [Apify](https://apify.com/pandadad0214/quiet-file-team-setup) ($29 per generated kit).

### Cursor plugin (cursor.directory)

This repo ships a Cursor plugin manifest so [cursor.directory](https://cursor.directory) and Cursor can auto-detect the four focused MCP servers:

- [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json) — name, logo, `APIFY_TOKEN` variable
- [`mcp.json`](mcp.json) — `uvx --from panda-federation-tools <domain>` for research, public funding, leads, and web security

Set `APIFY_TOKEN` when Cursor prompts (Plugins → Configure). Prefer one focused server over enabling all four at once.

### Cursor example (research)

```json
{
  "mcpServers": {
    "panda-research-tools": {
      "command": "uvx",
      "args": ["--from", "panda-federation-tools", "panda-research-tools"],
      "env": { "APIFY_TOKEN": "apify_api_YOUR_TOKEN" }
    }
  }
}
```

### Claude Desktop / Claude Code / VS Code

**Claude Desktop setup (local server):** Claude Desktop starts local servers from its config file, so **Add custom connector** is not used here (that option is only for remote servers with an `https://` URL, such as the free [remote MCP server](https://mcp.pandafederation.com/mcp)).

1. Install [uv](https://docs.astral.sh/uv/) so the `uvx` command is available.
2. Open Claude Desktop's settings: on macOS click the **Claude** menu, then **Settings...**; on Windows open **Settings**. Choose **Developer**, then **Edit Config**. This opens `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/`, Windows: `%APPDATA%\Claude\`).
3. Add the `panda-research-tools` entry from the JSON below inside `mcpServers`. If the file already lists other servers, add a comma between entries and keep the existing ones.
4. Save the file, then fully quit Claude Desktop (macOS: Cmd+Q) and open it again.
5. In a chat, click **+**, hover over **Connectors**, and choose **Manage connectors** to confirm `panda-research-tools` is listed.

If Claude Desktop cannot find `uvx`, use its full path as the `command` (run `which uvx` on macOS or Linux, or `where uvx` on Windows).

Same pattern: command `uvx`, args `["--from", "panda-federation-tools", "panda-research-tools"]` (or another domain script), env `APIFY_TOKEN`. Claude Desktop `.mcpb` from the [latest Release](https://github.com/pandadad0214/panda-federation-tools/releases/latest) still installs the umbrella (all tools); prefer a domain script in JSON configs.

### Claude Code

```bash
claude mcp add panda-research-tools --env APIFY_TOKEN=apify_api_YOUR_TOKEN -- \
  uvx --from panda-federation-tools panda-research-tools
```

### Compatibility mega-server (not recommended as the default)

```bash
uvx panda-federation-tools
```

Lists all 48 tools. Kept for older configs. Prefer a focused domain server above.

### LobeHub desktop
In LobeHub desktop, add a local STDIO MCP server under **Settings → Connectors** with command `uvx`, argument `panda-federation-tools` and environment variable `APIFY_TOKEN` set to your own token. This combined server exposes all 48 tools. For a focused server, use the arguments `--from`, `panda-federation-tools` and the domain script name, for example `panda-research-tools`. Local STDIO servers require the desktop app.

The [`lhm.plugin.json`](lhm.plugin.json) manifest declares these installation options and the tools of the released combined server for the [LobeHub listing](https://lobehub.com/mcp/pandadad0214-panda-federation-tools).

### Other ways to install
- **Pinned to a git tag:** `uvx --from git+https://github.com/pandadad0214/panda-federation-tools@v1.9.6 panda-research-tools`
- **From the Release download:** `uvx --from https://github.com/pandadad0214/panda-federation-tools/releases/download/v1.9.6/panda_federation_tools-1.9.6-py3-none-any.whl panda-research-tools`
- **Helper script:** download `install.sh` (macOS/Linux) or `install.ps1` (Windows) from the latest Release.
- **pip:** `pip install panda-federation-tools` then `panda-research-tools` (or another domain script).
- **Docker:** `docker build -t panda-federation-tools https://github.com/pandadad0214/panda-federation-tools.git#v1.9.6` then `docker run -i --rm -e APIFY_TOKEN -e PFT_DOMAIN=research panda-federation-tools`.

**No install?** Hosted research subset (4 tools) at `https://pandadad0214--panda-research-mcp.apify.actor/mcp` with header `Authorization: Bearer <your Apify token>`. See [Hosted options](#hosted-options-no-install).

## What's included

- **Official, free data sources only:** Crossref, OpenAlex, PubMed, Unpaywall, Grants.gov, NIH, NSF, USAspending, NPI Registry, FMCSA, public DNS, Apple Podcasts, OpenStreetMap, Wikimedia, IRS, Federal Register, FDA, CPSC, NHTSA, city building-permit portals, Florida Sunbiz, Texas Comptroller, New York DOS, Colorado SOS, French SIRENE/RNE, SAM.gov, DOL OFLC LCA data, EU TED, public RSS/Atom feeds, RDAP, the Internet Archive, public job-board feeds and companies' own websites. No logins, no paywalls, no LinkedIn scraping.
- **Pay per result, capped:** a few tenths of a cent per result; runs that find nothing are not charged per result; every MCP call has a hard USD spending cap.
- **Agent-friendly output:** JSON with a one-line `summary` or `agentSummary` per row and **OK / CHECK / FIX** status where it applies.
- **Your token stays yours:** the server runs on your machine and sends your `APIFY_TOKEN` only to `api.apify.com`, in a header. It is never logged or returned.

### Domain tool lists

<!-- catalog:readme:start -->
<!-- Generated by scripts/catalog_sync.py from src/panda_federation_tools/catalog.json. -->

**Apify Store visibility:** 47 public Actors; 1 not public. [Full visibility list](https://github.com/pandadad0214/panda-federation-tools/blob/main/docs/catalog/visibility.json) · [Public MCP catalog](https://github.com/pandadad0214/panda-federation-tools/blob/main/docs/catalog/mcp-catalog.json).

#### Research (`panda-research-tools`) — 9 public tools, 1 not public

| MCP tool | Apify Actor | What it does | Price (Apify free plan) |
|---|---|---|---|
| `reference_checker` | [reference-checker](https://apify.com/pandadad0214/reference-checker) | Finds fake, AI-hallucinated, mismatched and retracted citations, then formats the verified ones (APA, MLA, BibTeX) | $0.01 / reference |
| `citation_formatter` | [citation-formatter](https://apify.com/pandadad0214/citation-formatter) | DOI, PMID, arXiv, ISBN or messy text → APA, MLA, Chicago, Harvard, IEEE, Vancouver, BibTeX, RIS (check-then-format now also in reference-checker) | $0.003 / citation |
| `literature_search` | [literature-search](https://apify.com/pandadad0214/literature-search) | Real papers from 250M+ OpenAlex works, with citations, free PDFs and BibTeX; `mode: experts` ranks the experts on the topic | $0.003 / paper; $0.0025 / expert (experts mode, from Dec 6, 2026) |
| `pubmed_evidence_table` | [pubmed-evidence-table](https://apify.com/pandadad0214/pubmed-evidence-table) | PubMed → evidence table for systematic reviews and medical writers (study design, sample size, retractions, PRISMA counts) | $0.004 / article |
| `researcher_expert_finder` | [researcher-expert-finder](https://apify.com/pandadad0214/researcher-expert-finder) | Ranked academic experts and KOLs for a topic, with ORCID and h-index (also literature-search experts mode) | $0.0025 / expert |
| `pdf_table_extractor` | [pdf-table-extractor](https://apify.com/pandadad0214/pdf-table-extractor) | PDF → LLM-ready Markdown (inline GFM tables), page-cited RAG chunks, PDF metadata, and Excel/CSV tables; bank-statement & financial-report presets; OCR & base64 | $0.001 / page; $0.003 / table; $0.02 / OCR page |
| `wayback_snapshot_finder` | [wayback-snapshot-finder](https://apify.com/pandadad0214/wayback-snapshot-finder) | Internet Archive snapshots: timestamps, archive URLs, first/last seen (dead links, dated evidence) | $0.001 / snapshot |
| `topic_trends_tracker` | [topic-trends-tracker](https://apify.com/pandadad0214/topic-trends-tracker) | Wikipedia pageview trends with 30-day and YoY change (Google Trends alternative) | $0.002 / topic |
| `bulk_file_image_downloader` | bulk-file-image-downloader **(Private — not public on the Apify Store)** | Bulk download files and images from URLs or datasets with MIME filter, SHA-256 dedupe and KV Store URLs | $0.0005 / file |
| `manual_remake` | [manual-remake](https://apify.com/pandadad0214/manual-remake) | Rewrite a confusing PDF or photo manual into a clear printable English PDF (free sample mode; paid Text-only or Standard) | $9 / text-only; $39 / standard |

#### Public funding (`panda-public-funding-tools`) — 12 public tools

| MCP tool | Apify Actor | What it does | Price (Apify free plan) |
|---|---|---|---|
| `grants_finder` | [grants-finder](https://apify.com/pandadad0214/grants-finder) | Grants.gov opportunities by applicant type (nonprofits, small business, tribes, governments) plus NIH and NSF awards in one table | $0.003 / grant |
| `federal_contract_finder` | [federal-contract-finder](https://apify.com/pandadad0214/federal-contract-finder) | USAspending contract awards, incumbents and recompete leads | $0.002 / contract |
| `sbir_sttr_topic_radar` | [sbir-sttr-topic-radar](https://apify.com/pandadad0214/sbir-sttr-topic-radar) | Open SBIR/STTR topics from every agency with deadlines and DoD Q&A | $0.003 / topic |
| `sec_financials_excel` | [sec-financials-excel](https://apify.com/pandadad0214/sec-financials-excel) | SEC EDGAR XBRL financials → comps and model-ready Excel | $0.002 / company-year |
| `clinical_trial_leads` | [clinical-trial-leads](https://apify.com/pandadad0214/clinical-trial-leads) | ClinicalTrials.gov trials with sponsors, phases, contacts and every site | $0.002 / trial |
| `federal_register_monitor` | [federal-register-monitor](https://apify.com/pandadad0214/federal-register-monitor) | New federal rules and notices with open comment deadlines | $0.001 / document |
| `product_recall_monitor` | [product-recall-monitor](https://apify.com/pandadad0214/product-recall-monitor) | FDA food, drug and device plus CPSC recalls in one feed | $0.0015 / recall |
| `vin_decoder_recalls` | [vin-decoder-recalls](https://apify.com/pandadad0214/vin-decoder-recalls) | Bulk NHTSA VIN decode with recall campaigns and complaint counts | $0.001 / VIN |
| `sam_gov_opportunities` | [sam-gov-opportunities](https://apify.com/pandadad0214/sam-gov-opportunities) | Open SAM.gov bids, sources sought and award notices with deadlines and contacts (no API key) | $0.0015 / notice |
| `eu_ted_tenders` | [eu-ted-tenders](https://apify.com/pandadad0214/eu-ted-tenders) | Official EU TED public procurement notices by keyword, CPV and country | $0.002 / notice |
| `international_public_tenders` | [international-public-tenders](https://apify.com/pandadad0214/international-public-tenders) | UK Find a Tender, UK Contracts Finder, Australia AusTender and Canada CanadaBuys tenders in unified OCDS records | $0.001 / tender |
| `hts_tariff_lookup` | [hts-tariff-lookup](https://apify.com/pandadad0214/hts-tariff-lookup) | Official USITC HTS codes and US import duty rates (General, Special FTA, Column 2) by code or keyword | $0.0015 / result |

#### Leads (`panda-leads-tools`) — 16 public tools

| MCP tool | Apify Actor | What it does | Price (Apify free plan) |
|---|---|---|---|
| `npi_provider_lists` | [npi-provider-lists](https://apify.com/pandadad0214/npi-provider-lists) | De-duplicated US healthcare provider lists from the official NPI Registry by specialty, area or NPI batch | $0.0015 / provider |
| `podcast_leads_finder` | [podcast-leads-finder](https://apify.com/pandadad0214/podcast-leads-finder) | Active podcasts by topic with host, published contact email and guest flag | $0.004 / podcast |
| `local_business_leads` | [local-business-leads](https://apify.com/pandadad0214/local-business-leads) | Local businesses by category and city from OpenStreetMap (Google Maps alternative) | $0.001 / business |
| `company_hiring_signals` | [company-hiring-signals](https://apify.com/pandadad0214/company-hiring-signals) | Open and new jobs, leadership roles and a hiring score from public ATS boards | $0.003 / company |
| `company_website_enricher` | [company-website-enricher](https://apify.com/pandadad0214/company-website-enricher) | Domains/URLs/CSV -> emails (Cloudflare & obfuscated decoded), personal/role + MX hint, E.164 phones, WhatsApp/booking/contact forms, 11 socials, 155+ tech stack, DNS SaaS & domain age | $0.003/domain |
| `company_team_finder` | [company-team-finder](https://apify.com/pandadad0214/company-team-finder) | Leaders and decision makers from companies' own team pages (no LinkedIn scraping) | $0.002 / person |
| `trucking_company_leads` | [trucking-company-leads](https://apify.com/pandadad0214/trucking-company-leads) | New and existing US carriers and brokers from official FMCSA data | $0.002 / carrier |
| `nonprofit_leads_irs` | [nonprofit-leads-irs](https://apify.com/pandadad0214/nonprofit-leads-irs) | IRS charity and foundation lists by state, cause and size | $0.001 / nonprofit |
| `building_permit_leads` | [building-permit-leads](https://apify.com/pandadad0214/building-permit-leads) | New building permits from 8 US cities with trade category, job value and contractor | $0.0015 / permit |
| `florida_new_business_leads` | [florida-new-business-leads](https://apify.com/pandadad0214/florida-new-business-leads) | New Florida LLCs and corporations daily (Sunbiz) with officers and addresses | $0.0015 / business |
| `texas_new_business_leads` | [texas-new-business-leads](https://apify.com/pandadad0214/texas-new-business-leads) | New Texas franchise taxpayers (Comptroller open data) with SOS number and charter date | $0.0015 / business |
| `new_york_new_business_leads` | [new-york-new-business-leads](https://apify.com/pandadad0214/new-york-new-business-leads) | New NY LLCs and corporations from official DOS open data | $0.0015 / business |
| `h1b_lca_sponsor_leads` | [h1b-lca-sponsor-leads](https://apify.com/pandadad0214/h1b-lca-sponsor-leads) | DOL H-1B LCA disclosure: employers, titles, worksites and wages | $0.002 / case |
| `colorado_new_business_leads` | [colorado-new-business-leads](https://apify.com/pandadad0214/colorado-new-business-leads) | New Colorado LLCs and corporations from official SOS open data, with a likely-owner flag | $0.0015 / business |
| `france_company_leads` | [france-company-leads](https://apify.com/pandadad0214/france-company-leads) | French companies from the official SIRENE + RNE directory: SIREN, VAT, activity, size, revenue, directors | $0.002 / company |
| `dataset_merge_dedupe` | [dataset-merge-dedupe](https://apify.com/pandadad0214/dataset-merge-dedupe) | Merge and deduplicate Apify Datasets, JSON/JSONL/CSV URLs or inline arrays with email/URL/domain/phone normalization | $0.0001 / row |

#### Web security (`panda-web-security-tools`) — 10 public tools

| MCP tool | Apify Actor | What it does | Price (Apify free plan) |
|---|---|---|---|
| `email_domain_security_checker` | [email-domain-security-checker](https://apify.com/pandadad0214/email-domain-security-checker) | SPF, DKIM, DMARC, MTA-STS and BIMI audit with an A–F grade and fix list | $0.002 / domain |
| `ai_search_seo_audit` | [ai-search-seo-audit](https://apify.com/pandadad0214/ai-search-seo-audit) | SEO, GEO/AEO & AI-search readiness per page: live GPTBot/ClaudeBot/PerplexityBot WAF diff, Product/JSON-LD/Microdata schema validation, llms.txt soft-404 & draft | $0.004 / page |
| `website_change_monitor` | [website-change-monitor](https://apify.com/pandadad0214/website-change-monitor) | Page diffs, price changes and keyword alerts on any public page | $0.0015 / page |
| `hidden_ai_instructions_scanner` | [hidden-ai-instructions-scanner](https://apify.com/pandadad0214/hidden-ai-instructions-scanner) | Finds text hidden from people but aimed at AI agents (prompt injection) | Free |
| `bulk_domain_whois_expiry` | [bulk-domain-whois-expiry](https://apify.com/pandadad0214/bulk-domain-whois-expiry) | Domain availability for names x TLDs (official RDAP), plus bulk WHOIS: registrar, expiry and days left, DNS host | $0.001 / definite answer + tiny Actor-start fee |
| `broken_link_checker` | [broken-link-checker](https://apify.com/pandadad0214/broken-link-checker) | Verify backlinks and lost links, a migration redirect map (verdict per old URL), bulk URL status and redirect chains, sitemap check, or crawl a site for 404s | $0.001 / URL |
| `rss_feed_monitor` | [rss-feed-monitor](https://apify.com/pandadad0214/rss-feed-monitor) | Only-new items from RSS, Atom and JSON feeds (or websites), keyword and age filters | $0.0005 / item |
| `hacker_news_mention_monitor` | [hacker-news-mention-monitor](https://apify.com/pandadad0214/hacker-news-mention-monitor) | Only-new, verified Hacker News stories and comments that mention your brand, competitors or domain, with front-page flag and webhook digest | $0.0015 / mention |
| `google_news_monitor` | [google-news-monitor](https://apify.com/pandadad0214/google-news-monitor) | Scrape recent Google News articles by keyword, or get only-new alerts about your brand, competitors or topics: syndicated copies folded, real publisher URLs, mention checked in headline or article, webhook digest | $0.002 / article |
| `only_new_digest_alerts` | [only-new-digest-alerts](https://apify.com/pandadad0214/only-new-digest-alerts) | Delta tracker for scheduled datasets: emit only new rows, generate DIGEST.md and alert Slack/Discord/JSON webhooks | $0.0002 / item |

<!-- catalog:readme:end -->

Every tool also accepts three optional run controls: `run_max_items` (results to return, default 50), `run_max_charge_usd` (spending cap for the call, default $0.50) and `run_timeout_secs` (default 120, max 300). While a run is in progress the server sends MCP progress notifications every few seconds, so clients that support them do not time out. Most tools answer in 5–15 seconds for a few inputs; `local_business_leads` and big crawls can take a minute or more, so give them `run_timeout_secs: 300`.

#### Newer standalone Apify Actors & open-source tools

| Tool | Apify Actor / Source | What it does | Free browser version |
|---|---|---|---|
| **Dataset Merge & Dedupe** | [dataset-merge-dedupe](https://apify.com/pandadad0214/dataset-merge-dedupe) ([GitHub](https://github.com/pandadad0214/dataset-merge-dedupe)) | Merge, deduplicate and clean CSV, JSON, NDJSON and Apify datasets with exact or fuzzy matching | [Browser utility](https://pandafederation.com/tools/dataset-merge-dedupe/) |
| **US HTS Tariff & Duty Rate Lookup** | [hts-tariff-lookup](https://apify.com/pandadad0214/hts-tariff-lookup) ([GitHub](https://github.com/pandadad0214/hts-tariff-lookup)) | Official USITC Harmonized Tariff Schedule duty rates, MFN/special column rates and descriptions | [Browser lookup](https://pandafederation.com/tools/hts-tariff-lookup/) |
| **Only-New Digest & Webhook Alerts** | [only-new-digest-alerts](https://apify.com/pandadad0214/only-new-digest-alerts) | Delta tracker for Apify datasets and JSON/CSV feeds: emits only new items since the last run and posts webhook digests | — |
| **International Public Tenders** | [international-public-tenders](https://apify.com/pandadad0214/international-public-tenders) | Open Contracting (OCDS) public procurement tenders across UK, Australia and Canada | [Browser explorer](https://pandafederation.com/tools/intl-public-tenders/) |

Also on Apify: the hosted [Academic Research MCP Server](https://apify.com/pandadad0214/panda-research-mcp) ($0.01–$0.02 per call).

[Hidden AI Instructions Watch](https://github.com/pandadad0214/hidden-ai-instructions-watch) is our public, evidence-only log of what the free scanner finds.

### Example prompts
- "Check these 12 references for fake or retracted papers and tell me which to fix."
- "Find 20 recent peer-reviewed papers on GLP-1 and heart failure with free PDFs, then format them in APA."
- "Which of these 30 SaaS companies are hiring sales leaders right now? Then find their VP-level contacts."
- "Audit the email security of acme.com and its three competitors, and list the fixes."
- "List dentists in Phoenix, AZ with a website and phone number."

### Typical workflows
- **Writing a paper:** `literature_search` → `citation_formatter` → `reference_checker` before you submit.
- **Systematic review:** `pubmed_evidence_table` (evidence table + PRISMA counts) → `reference_checker`.
- **Funding:** `grants_finder` → `literature_search` on the topic.
- **Federal contracting:** `federal_contract_finder` (recompete radar + top incumbents) → `sam_gov_opportunities` for the open solicitations (NAICS + set-aside).
- **Account prioritization:** `company_hiring_signals` → `company_website_enricher` → `email_domain_security_checker`.
- **Outbound to decision makers:** `company_hiring_signals` → `company_team_finder` (names, titles, email pattern).
- **Local prospecting:** `local_business_leads` → `ai_search_seo_audit` on their websites.
- **Trucking and logistics sales:** `trucking_company_leads` → `company_website_enricher`.
- **New-business outreach:** `florida_new_business_leads`, `texas_new_business_leads`, `new_york_new_business_leads` or `colorado_new_business_leads` (self-agent owners) → `company_website_enricher`.
- **Visa sponsors:** `h1b_lca_sponsor_leads` → `company_team_finder` for the hiring contacts.
- **EU tenders:** `eu_ted_tenders` (CPV + country) for European buyers; `sam_gov_opportunities` is the US counterpart.
- **French B2B lists:** `france_company_leads` (NAF + department + size) → `company_website_enricher`.
- **Brand and launch watch:** `hacker_news_mention_monitor` (keywords + your domain, hourly) → `rss_feed_monitor` for blogs and press.
- **Press coverage and competitor news:** `google_news_monitor` (keywords, hourly or daily, only new) → `hacker_news_mention_monitor` for the developer crowd's reaction.
- **Daily digest:** `rss_feed_monitor` (only new items, keywords) on competitor blogs and regulator feeds → `website_change_monitor` for pages without a feed.
- **Site health:** `broken_link_checker` → `wayback_snapshot_finder` to recover dead pages.
- **Contractor and supplier sales:** `building_permit_leads` (sortBy value) → `local_business_leads`.
- **Domain portfolio:** `bulk_domain_whois_expiry` (only expiringSoon) → `email_domain_security_checker`.
- **Name a product:** `bulk_domain_whois_expiry` with `names` x `tlds` (only available) → pick the free endings.
- **Dead links and dated evidence:** `wayback_snapshot_finder` → `reference_checker`.
- **Market research:** `topic_trends_tracker` → `literature_search` or `podcast_leads_finder` on rising topics.

### Start-of-year planning workflows
- **2027 nonprofit funding calendar:** `nonprofit_leads_irs` → `grants_finder` → `sbir_sttr_topic_radar`. Ask: "List three nonprofits in Vermont, then find open grants related to youth education."
- **Import and product review:** `hts_tariff_lookup` → `product_recall_monitor` → `pdf_table_extractor` for supporting documents. Tariff results are reference data, not binding customs classifications.
- **Annual company review:** `sec_financials_excel` → `federal_register_monitor` → `topic_trends_tracker`. Ask: "Get Apple's latest annual financials and list recent federal rules mentioning artificial intelligence."
- **Year-end bibliography cleanup:** `wayback_snapshot_finder` → `reference_checker` → `citation_formatter`. Check retracted or changed sources before reformatting the bibliography.

### Recurring check workflows
- **Vendor and supplier check:** Before adding a supplier, review its SEC filings (`sec_financials_excel`) if it is a public company, search for product recalls involving the firm (`product_recall_monitor`), and check recent rules (`federal_register_monitor`). Record each source and date; no returned record does not prove that a supplier is risk-free.
- **Weekly news and regulatory digest:** Collect regulator and industry updates with `rss_feed_monitor` and `google_news_monitor`, then send the combined rows to `only_new_digest_alerts` to keep a short weekly digest. Keep the same state key between scheduled digest runs.
- **Website migration recovery:** After moving or redesigning a site, run `broken_link_checker` to find dead links and redirect problems, use `wayback_snapshot_finder` to locate earlier captures of missing pages, and start `website_change_monitor` on the most important new pages.
- **Topic interview preparation:** Prepare for a research interview by building a small evidence table with `pubmed_evidence_table`, finding researchers who publish on the topic with `researcher_expert_finder`, and checking the cited papers with `reference_checker`.

For a real run, enter specific search terms or filters. Apify pay-per-event Actors treat blank input and, on some Actors, untouched default values as a free demo.

## Pricing

- You pay Apify per result, at the prices above, from your own Apify account. Apify Bronze, Silver and Gold plans get 10–30% off.
- **Empty runs cost nothing per result.** Apify adds a tiny platform start fee (about $0.00005 per run).
- `run_max_items` (default 50) also sets the Actor's own result limit on 41 of the 48 tools, so you only pay for the results you asked for. On `grants_finder`, `pdf_table_extractor`, `company_team_finder`, `sec_financials_excel`, `international_public_tenders`, `only_new_digest_alerts` and `manual_remake` (whose limits count sources, pages, companies or years), set those fields directly; the charge cap still applies.
- Every MCP call is capped by `run_max_charge_usd` (default $0.50, set your own default with `PANDA_MAX_CHARGE_USD`). Apify stops the run when the cap is reached.
- The MCP server itself is free and open source (MIT).

## Configuration

| Variable | Required | Default | Meaning |
|---|---|---|---|
| `APIFY_TOKEN` | yes | none | Your Apify API token. Tools list without it; calls need it. |
| `PFT_DOMAIN` | no | unset (all tools) | `research` \| `public-funding` \| `leads` \| `web-security` to load one focused server. |
| `PANDA_MAX_CHARGE_USD` | no | `0.50` | Default spending cap per call (0.01–25). |
| `PANDA_MAX_ITEMS` | no | `50` | Default max results per call (1–1000). |
| `PANDA_TIMEOUT_SECS` | no | `120` | Default seconds to wait per call (10–300). |

## Security and permissions

- **Runs locally over stdio.** It opens no ports and calls only `https://api.apify.com`.
- **Token handling:** read from the environment, sent only as an `Authorization: Bearer` header (never in a URL), redacted from every error message, and never logged or returned to the model.
- **Least privilege:** the token needs permission to run Actors. Apify supports [scoped API tokens](https://docs.apify.com/platform/integrations/api#api-tokens); a token limited to running these Actors is enough.
- **Read-only tools:** every tool only reads public data; none writes to your systems. Tools are marked `readOnlyHint: true`.
- **Validated inputs:** every call is checked against the Actor's JSON Schema (types, ranges, enums, no unknown fields) before it runs. Secret Actor inputs (such as optional third-party API keys) are deliberately not exposed to the model.
- **Bounded cost and time:** per-call spending cap, item cap and timeout. The server retries once only when Apify never started a run (rate limit or failed connection), so a retry can never charge you twice.
- **Context-safe output:** large results are trimmed to whole items (still valid JSON) for the model, with every item kept in `structuredContent`.
- **Supply chain:** pinned dependencies with a committed `uv.lock`, `pip-audit` and CodeQL in CI, Dependabot updates, and GitHub Actions pinned to commit SHAs.
- Found a vulnerability? See [SECURITY.md](SECURITY.md).

## Hosted options (no install)

- **Academic Research MCP Server (Streamable HTTP):** `https://pandadad0214--panda-research-mcp.apify.actor/mcp` with header `Authorization: Bearer <your Apify token>`. Four research tools (`check_references`, `format_citations`, `search_literature`, `pubmed_evidence_table`). This is the server listed in the official MCP Registry as `io.github.pandadad0214/panda-research-mcp` ([server.json](server.json)) — a hosted research subset, not the full index. Treat `io.github.pandadad0214/panda-research-mcp` as a compatibility alias kept for existing installs: new installs should use the focused domain servers ([panda-research-tools](https://github.com/pandadad0214/panda-research-tools), [panda-public-funding-tools](https://github.com/pandadad0214/panda-public-funding-tools), [panda-leads-tools](https://github.com/pandadad0214/panda-leads-tools), [panda-web-security-tools](https://github.com/pandadad0214/panda-web-security-tools)). The full stdio umbrella is `io.github.pandadad0214/panda-federation-tools` ([server-federation-tools.json](server-federation-tools.json)).
- **Apify's MCP server:** `https://mcp.apify.com` can call any of these Actors as `pandadad0214/<slug>`. To load only the Actors one job needs (no install; sign in with your Apify account or token), use a job bundle URL:
  - Brand and competitor watch: `https://mcp.apify.com?tools=pandadad0214/google-news-monitor,pandadad0214/hacker-news-mention-monitor,pandadad0214/rss-feed-monitor,pandadad0214/website-change-monitor`
  - Citation safety for AI drafts: `https://mcp.apify.com?tools=pandadad0214/reference-checker,pandadad0214/citation-formatter,pandadad0214/literature-search`
  - New-business outreach: `https://mcp.apify.com?tools=pandadad0214/florida-new-business-leads,pandadad0214/texas-new-business-leads,pandadad0214/new-york-new-business-leads,pandadad0214/colorado-new-business-leads,pandadad0214/company-website-enricher`
  - Federal bids and funding: `https://mcp.apify.com?tools=pandadad0214/sam-gov-opportunities,pandadad0214/federal-contract-finder,pandadad0214/grants-finder,pandadad0214/sbir-sttr-topic-radar`
  - Healthcare research and outreach: `https://mcp.apify.com?tools=pandadad0214/npi-provider-lists,pandadad0214/clinical-trial-leads,pandadad0214/pubmed-evidence-table`
  - Name and launch a site (domain availability, email DNS security, AI search/SEO audit, broken links): `https://mcp.apify.com?tools=pandadad0214/bulk-domain-whois-expiry,pandadad0214/email-domain-security-checker,pandadad0214/ai-search-seo-audit,pandadad0214/broken-link-checker`
- **Plain HTTP API:**

```bash
curl -X POST "https://api.apify.com/v2/acts/pandadad0214~reference-checker/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  -d '{"dois": ["10.1038/nature14539"]}'
```

## Agent skills (Agensi)

Ready-made skills that wrap these tools for AI agents are listed on the [Panda Federation Agensi profile](https://www.agensi.io/creators/panda_federation). Each skill runs the Apify tools above, so the usual pay-per-result prices apply on top of the skill price.

- [Medical Writing Pack: evidence tables, ref checks and KOLs](https://agensi.io/skills/medical-writing-pack-evidence-tables-ref-checks-kols) ($12)
- [RFP Compliance Matrix + Incumbent Intel](https://agensi.io/skills/rfp-compliance-matrix-incumbent-intel-federal-proposals) (free)
- [GEO & SEO Site Audit](https://agensi.io/skills/geo-seo-site-audit-real-crawl-0-100-score-0-004-page) ($4.99)
- [Email Deliverability Audit: SPF/DKIM/DMARC in bulk](https://agensi.io/skills/email-deliverability-audit-live-spf-dkim-dmarc-in-bulk) (free)
- [Citation Check: fake, miscited and retracted references](https://agensi.io/skills/citation-check-fake-miscited-retracted-references) (free)

## Hire a human (Fiverr)
Prefer a person to run the tools and hand you finished files? Panda Federation also sells these as Fiverr gigs (seller `pandafederation`). Professional use only, not for coursework.

| Gig | Use when | Price |
|---|---|---|
| [Reference verification](https://www.fiverr.com/pandafederation/verify-your-references-find-fake-citations-and-retracted-papers) | You want a person to check a whole reference list for fake, mismatched or retracted citations and get a color-coded PDF/Excel report. | from $15, 2-3 days |
| [Reference list formatting](https://www.fiverr.com/pandafederation/format-or-convert-your-reference-list-to-apa-mla-chicago-or-harvard) | You want a finished reference list formatted or converted to APA, MLA, Chicago, Harvard, IEEE or Vancouver, delivered as Word and PDF. | from $20, 2-3 days |
| [Web data to CSV/Excel](https://www.fiverr.com/pandafederation/scrape-website-data-into-a-clean-csv-or-excel-spreadsheet) | You want public business data from a website collected and cleaned into CSV or Excel (no logins, paywalls or personal contact data). | from $30, 3-5 days |
| [Scholarly source lists](https://www.fiverr.com/pandafederation/find-and-screen-scholarly-sources-for-your-topic-with-excel-bibtex-and-ris) | You want a screened list of scholarly sources on a topic, with retraction flags and Excel, BibTeX and RIS files (PubMed study table available as an add-on). | from $25, 2-5 days |

## For developers

### For AI agents and LLMs
- [`llms.txt`](llms.txt): short index of every tool and when to use it ([llms.txt convention](https://llmstxt.org)).
- [`llms-full.txt`](llms-full.txt): each tool's inputs, outputs and prices in one file.
- [`llms-install.md`](llms-install.md): step-by-step setup for AI coding agents such as Cline.
- Every result has a one-line summary field (`summary` on the citation, literature, PubMed, PDF, NPI and expert tools; `agentSummary` on the others), and every run saves a `SUMMARY` record with a `takeaway` and the suggested next tool.
- Start small (one or two inputs), read the summary line, then widen.

### Build, test and contribute

```bash
git clone https://github.com/pandadad0214/panda-federation-tools && cd panda-federation-tools
uv sync                 # installs pinned dependencies from uv.lock
uv run pytest           # offline tests, no token or network needed
uv run ruff check . && uv run mypy
python scripts/build_catalog.py   # refresh tool schemas and prices from the Apify Store
```

Layout: `src/panda_federation_tools/` (server, Apify client, domains, bundled `catalog.json`), `tests/`, `scripts/build_catalog.py`, `Dockerfile`. See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md). New tools join the matching domain only; if a domain would exceed ~15 tools, split that domain before shipping.

## Issues and requests
Open an [issue](https://github.com/pandadad0214/panda-federation-tools/issues) here or on any tool's Apify Issues tab. We answer within a day.

Built by Panda Federation with AI assistance. MIT licensed.

## Rate limits, errors, and output shape

- **No double-charge retries:** `ApifyClient` only retries pre-run failures where no Actor run started (HTTP `429` rate limits and connection failures, up to 2 attempts), honoring numeric and HTTP-date `Retry-After` headers capped at 30s. Network errors after a request is sent are never auto-retried.
- **No silent caching:** Every call runs fresh against your `APIFY_TOKEN` (empty runs are not charged per result). For free, keyless, edge-cached lookups (9 tools including USGS Earthquakes), use the remote MCP server at `https://mcp.pandafederation.com/mcp` (policy & examples at `https://mcp.pandafederation.com/metadata.json`).
- **Worked JSON output shape (success):**

```json
{
  "actor": "pandadad0214/academic-reference-checker",
  "count": 1,
  "agentSummary": "reference_checker: returned 1 item(s) from pandadad0214/academic-reference-checker.",
  "items": [
    {
      "status": "verified",
      "doi": "10.1038/nature12373",
      "title": "Nanometre-scale thermometry in a living cell"
    }
  ]
}
```

- **Structured error payload (`isError: true`):**

```json
{
  "error": "Apify rate limit reached. Retry after 12s.",
  "code": "rate_limited",
  "status": 429,
  "retryable": true,
  "retry_after_seconds": 12.0,
  "actor": "pandadad0214/academic-reference-checker"
}
```

## Reading checker results

The tool response includes `verdictCounts` when returned items have a headline `verdict`. These counts cover every returned item, even if the text response is shortened. Citation tools also return `safeToCite` per item; only `true` means that the item passed with no blocking or unresolved issue. A retracted paper has `verdict: retracted` even if its title or other details also differ; `metadataVerdict` keeps the metadata comparison. An empty result or a failed check is not a clean result.
