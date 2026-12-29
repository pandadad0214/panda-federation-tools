# Contributing

Thanks for helping improve Panda Federation Tools. Issues, bug reports and pull requests are welcome.

## Ground rules
- Be kind and specific. Describe the problem, what you expected, and how to reproduce it.
- Never paste an API token into an issue, PR, test or log. Tests must not need a token or network access.
- Security problems go through [SECURITY.md](SECURITY.md), not public issues.

## Set up

```bash
git clone https://github.com/pandadad0214/panda-federation-tools && cd panda-federation-tools
uv sync            # Python 3.11+; installs the pinned versions from uv.lock
```

## Before you open a pull request

```bash
uv run ruff format .
uv run ruff check .
uv run mypy
uv run pytest
```

CI runs the same checks on Python 3.11, 3.12 and 3.13, plus `pip-audit` and CodeQL. Keep pull requests small and focused, and add a line to [CHANGELOG.md](CHANGELOG.md) under "Unreleased".

## Adding or updating a tool
Tools are generated from the public Apify Store, so the MCP schema always matches the Actor.
`src/panda_federation_tools/catalog.json` is the single source for the tool list and generated listings.

1. Run `python scripts/build_catalog.py --add-tool <slug> --domain <domain>` to add a public Actor,
   or `python scripts/build_catalog.py` to refresh `src/panda_federation_tools/catalog.json`.
2. Add a new tool to `src/panda_federation_tools/domains.py` and its description to `scripts/tool_descriptions.json`.
3. To change listing copy or visibility, edit `catalog.json` and run `python scripts/catalog_sync.py`.
   This updates `README.md`, `llms.txt`, `llms-full.txt` and `docs/catalog/`.
4. Run `python scripts/catalog_sync.py --check` and the checks above, then open a pull request.

See [docs/catalog-sync.md](docs/catalog-sync.md) for the website, Monday checks and Mini-Money reports.
Existing detailed listings in `llms-full.txt` may still need manual detail updates.

## Dependencies
Pin new dependencies exactly in `pyproject.toml`, run `uv lock`, and commit `uv.lock`. Dependabot proposes updates weekly.

## Releases
Bump the version in `pyproject.toml`, `src/panda_federation_tools/__init__.py` and `server.json` together (a test checks they match), update the changelog, run `bash scripts/check-release.sh`, then tag `vX.Y.Z`. Pushing the tag publishes `server.json` to the official MCP Registry through GitHub OIDC (`.github/workflows/publish-mcp-registry.yml`); no registry token is stored. The same tag push runs `release.yml`: tests, builds the wheel, sdist and Claude Desktop `.mcpb`, creates the GitHub Release (notes from `.github/release-notes.md`, where `{{VERSION}}` is filled in; put this release's Added/Changed lines there before tagging) and publishes to PyPI through Trusted Publishing. Nothing is uploaded by hand.
