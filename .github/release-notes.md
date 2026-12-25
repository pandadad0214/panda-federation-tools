**Prefer a focused domain server** (TDQS). From [PyPI](https://pypi.org/project/panda-federation-tools/) (needs [uv](https://docs.astral.sh/uv/) and a free [Apify token](https://console.apify.com/settings/integrations)):

```bash
uvx --from panda-federation-tools@{{VERSION}} panda-research-tools
uvx --from panda-federation-tools@{{VERSION}} panda-public-funding-tools
uvx --from panda-federation-tools@{{VERSION}} panda-leads-tools
uvx --from panda-federation-tools@{{VERSION}} panda-web-security-tools
```

Compatibility mega-server (all tools): `uvx panda-federation-tools@{{VERSION}}`

- **Claude Desktop:** download `panda-federation-tools-{{VERSION}}.mcpb` below and double-click it (umbrella).
- **Cursor:** see domain examples in the [README](https://github.com/pandadad0214/panda-federation-tools#install-for-your-client-focused-servers).
- **Helper scripts:** `install.sh` (macOS/Linux) or `install.ps1` (Windows). Verify with `SHA256SUMS.txt`.

### Fixed
- `only_new_digest_alerts` and `bulk_file_image_downloader` are no longer marked read-only. Their descriptions now say what they write: Apify Key-Value Store state and files, `DIGEST.md`, and optional Slack, Discord, or JSON webhook posts.

### Changed
- The `io.github.pandadad0214/panda-research-mcp` registry entry is marked as a compatibility alias kept for existing installs. New installs should use the four focused domain servers.

48 tools in total, unchanged from 1.9.2.

Full history: [CHANGELOG.md](https://github.com/pandadad0214/panda-federation-tools/blob/main/CHANGELOG.md).
