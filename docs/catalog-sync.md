# Single-source catalog

`src/panda_federation_tools/catalog.json` is the source of truth for the tool list and its order, MCP schemas,
domains, listing copy, and public/private visibility. `scripts/catalog_sync.py` generates the published surfaces
from it. `scripts/tool_descriptions.json` remains the input used by `scripts/build_catalog.py` to refresh MCP
descriptions.

## Generated surfaces

| Surface | Behavior |
|---|---|
| `README.md` domain tables | Generated between the `catalog:readme` markers. Private Actors are marked private and are not linked. |
| `llms.txt` | Generated per-tool entries, keeping the existing categories. |
| `llms-full.txt` | Adds visibility notes and creates sections for new tools. Existing detailed input/output notes remain manual. |
| `docs/catalog/mcp-catalog.json` | Public MCP tools only. |
| `docs/catalog/visibility.json` | Public/private status of every tool. |
| `docs/catalog/site-cards.html` | HTML cards for public tools only. |
| `PandaFederation/pandafederation.github.io` | The site build reconciles cards on `apify.html`, `inventory.json` and `webmcp-catalog.json`. Existing curated public cards and prices are preserved. |

The local MCP server still bundles the wrappers for two private Actors for compatibility. Their descriptions say
that the Actors are private. `international-public-tenders` and `bulk-file-image-downloader` are held private by
`visibilityLocked` and by `HELD_PRIVATE` in `scripts/catalog_sync.py`.

## Commands

```bash
# Regenerate after editing the catalog (offline)
python3 scripts/catalog_sync.py

# Fail if any generated surface differs
python3 scripts/catalog_sync.py --check

# Refresh schemas and prices from public Apify data and regenerate
python3 scripts/build_catalog.py

# Add a newly published public Actor (then add it to src/panda_federation_tools/domains.py)
python3 scripts/build_catalog.py --add-tool example-actor --domain research

# Demote Actors that are no longer public on Apify (never promotes automatically)
python3 scripts/catalog_sync.py --refresh-visibility

# Check or reconcile a local website checkout (does not commit)
python3 scripts/catalog_sync.py --check --site ../pandafederation.github.io
python3 scripts/catalog_sync.py --site ../pandafederation.github.io --write-site

# Monday check and Mini-Money weekly sync
python3 scripts/catalog_sync.py --report-only --report-dir /tmp/catalog-report \
  --days 7 --live-diff --site ../pandafederation.github.io --fail-on-drift
```

The report directory contains:

- `catalog-report.json` and `catalog-report.md`: added, removed and changed tool names, visibility changes,
  and name-by-name differences for each surface and the live Apify Store.
- `mini-money-sync.json`: actions for Mini-Money's weekly directory sync and the list of Actors that must not be listed.

Use `--baseline-ref <revision>` or `--baseline <file.json>` to compare against a different baseline.
Temporal data is not committed, so reports do not create extra commits.

## Automation

`.github/workflows/catalog-sync.yml` runs when the catalog changes on `main`, daily, on Monday morning,
on manual dispatch, and on the repository dispatch event `catalog-changed`:

```bash
gh api repos/pandadad0214/panda-federation-tools/dispatches -f event_type=catalog-changed
```

It commits generated changes, then uploads the `catalog-sync-report` artifact and writes the report to the job summary.
The website's daily rebuild reads this repository's `main` branch and reconciles its cards.
CI and the Release workflow fail if generated files drift.

Making a private Actor public, or adding a brand-new Actor, requires an explicit catalog change.
Nothing in this automation publishes or changes an Apify Actor.

## Remaining manual surfaces

- `src/panda_federation_tools/domains.py`: the runtime domain map; drift is checked.
- Introductory counts and standalone-tool notes in `README.md`, `docs/llms.txt` and registry descriptions.
- Detailed existing sections of `llms-full.txt`.
- The legacy `docs/webmcp-catalog.json` in this repository.
- Curated website card copy and live site prices, other website pages and guides.
- README files in the four domain repositories and external directory listings.
