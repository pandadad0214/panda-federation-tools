# Glama releases

Checked on December 28, 2026.

`glama.json` only declares the GitHub users who maintain a server
([Glama schema](https://glama.ai/mcp/schemas/server.json)). It has no release setting.

Glama re-scans repositories after new commits ([Glama FAQ](https://glama.ai/mcp/faq)).
A Glama release is a separate container build from a GitHub release
([How to Make a Release](https://glama.ai/blog/2026-03-15-how-to-make-a-release)).
For the five Panda Federation tool repositories, Glama has been publishing these releases automatically:
each recent "Build succeeded" email was followed within minutes by a "Release ... published" email,
including Panda Federation Tools 1.9.6 on December 28, 2026.
The public Glama pages for all five servers showed the latest versions that day
(panda-federation-tools 1.9.6; the four domain servers 0.2.3).

The documented [Glama MCP API](https://glama.ai/api/mcp/openapi.json) consists of read endpoints,
which require an API key, plus a usage-telemetry endpoint. It documents no endpoint for creating or
publishing a release. Therefore the release workflows do not call Glama, and no Glama secret is needed.

## Handling notices

- Treat "Build succeeded" and "Release ... published" emails as informational when the matching release
  confirmation arrives.
- Group notices for one release cycle into a single weekly Glama review, and act only if a published
  confirmation is missing or a build failed.
- If a release does not appear automatically, check the server's Glama admin Releases page in a signed-in browser.
