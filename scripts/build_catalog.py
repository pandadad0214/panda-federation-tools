#!/usr/bin/env python3
"""Regenerate src/panda_federation_tools/catalog.json from the public Apify Store.

Reads each Actor's public metadata and the input schema of its default build from
the Apify API. catalog.json is the single source of the tool list, order and listing copy.
No token is needed; visibility is always checked anonymously. Run it after you publish
or change an Actor, then commit the updated catalog.json:

    python scripts/build_catalog.py
    python scripts/build_catalog.py --add-tool new-actor --domain research
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import catalog_sync

OWNER = "pandadad0214"
# Inputs an agent should not pass through a chat transcript, or that only work in the Console.
SKIP_EDITORS = {"fileupload"}
KEEP_KEYS = ("type", "enum", "default", "minimum", "maximum")
OUT = Path(__file__).resolve().parents[1] / "src" / "panda_federation_tools" / "catalog.json"
# MCP tool descriptions (TDQS standard). These replace the Apify Store blurb in tools/list;
# the Store blurb is kept as storeDescription. Every public tool must have an entry here.
DESCRIPTIONS = Path(__file__).resolve().parent / "tool_descriptions.json"
API = "https://api.apify.com/v2/acts/"


def get(url: str) -> dict:
    if not url.startswith(API):
        raise ValueError(url)
    headers = {"User-Agent": "panda-federation-tools-catalog"}
    tok = os.environ.get("APIFY_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(  # noqa: S310 (https only, checked above)
        url, headers=headers
    )
    with urllib.request.urlopen(req, timeout=30) as r:  # noqa: S310 (https only, checked above)
        return json.load(r)["data"]


def text(s: str | None) -> str:
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def convert_prop(p: dict) -> dict:
    out = {k: p[k] for k in KEEP_KEYS if k in p}
    desc = text(p.get("description"))
    title = text(p.get("title"))
    if p.get("enum") and p.get("enumTitles"):
        choices = "; ".join(f"{v} = {t}" for v, t in zip(p["enum"], p["enumTitles"], strict=False))
        desc = f"{desc} Choices: {choices}."
    out["description"] = f"{title}. {desc}".strip() if title else desc
    if p.get("type") == "array":
        items = dict(p.get("items") or {})
        if p.get("editor") in (None, "stringList") and not items:
            items = {"type": "string"}
        if p.get("editor") == "select" and "enum" in (items or {}):
            items = {"type": "string", "enum": items["enum"]}
        if items:
            out["items"] = {k: v for k, v in items.items() if k in ("type", "enum")}
    ex = p.get("example", p.get("prefill"))
    if ex is not None and p.get("type") != "boolean":
        out["examples"] = [ex]
    return out


def tool_name(slug: str) -> str:
    return slug.replace("-", "_")


def price_lines(act: dict) -> list[dict]:
    infos = act.get("pricingInfos") or []
    if not infos:
        return []
    events = (infos[-1].get("pricingPerEvent") or {}).get("actorChargeEvents") or {}
    out = []
    for name, ev in events.items():
        if name == "apify-actor-start":
            continue
        tier = (ev.get("eventTieredPricingUsd") or {}).get("FREE") or {}
        usd = tier.get("tieredEventPriceUsd", ev.get("eventPriceUsd"))
        out.append({"event": name, "title": ev.get("eventTitle", name), "usd": usd})
    return out


def source_data() -> dict:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    catalog_sync.validate(data)
    return data


def build(add_tool: str | None = None, domain: str | None = None) -> list[dict]:
    import copy

    previous_data = source_data()
    previous = {catalog_sync.slug_of(t): t for t in previous_data["tools"]}
    slugs = list(previous)
    if add_tool:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", add_tool):
            raise SystemExit(f"invalid Actor slug: {add_tool!r}")
        if add_tool in previous:
            raise SystemExit(f"{add_tool} is already in the catalog")
        if add_tool in catalog_sync.HELD_PRIVATE:
            raise SystemExit(f"{add_tool} is held private")
        if domain not in catalog_sync.DOMAINS:
            raise SystemExit("--add-tool requires --domain with a known domain")
        slugs.append(add_tool)

    overrides = {k: v for k, v in json.loads(DESCRIPTIONS.read_text(encoding="utf-8")).items() if not k.startswith("_")}
    tools = []
    for slug in slugs:
        old = previous.get(slug)
        # Always verify visibility anonymously: an APIFY_TOKEN can read private Actors.
        held = slug in catalog_sync.HELD_PRIVATE or bool(old and old.get("visibility") != "public")
        if held or not catalog_sync.live_public(slug):
            if old is not None:
                kept = copy.deepcopy(old)
                kept["visibility"] = "private"
                tools.append(kept)
                print(f"keep {slug}: private; preserved existing metadata without publishing it", file=sys.stderr)
            else:
                print(f"skip {slug}: not public yet", file=sys.stderr)
            continue
        act = get(f"{API}{OWNER}~{slug}")
        if act.get("isPublic") is not True:
            raise SystemExit(f"{slug}: visibility changed during refresh; catalog was not written")
        build_info = get(f"{API}{OWNER}~{slug}/builds/default")
        schema = (build_info.get("actorDefinition") or {}).get("input") or json.loads(
            build_info.get("inputSchema") or "{}"
        )
        props = {}
        for key, p in (schema.get("properties") or {}).items():
            if p.get("isSecret") or p.get("editor") in SKIP_EDITORS:
                continue
            props[key] = convert_prop(p)
        required = [r for r in schema.get("required") or [] if r in props]
        tool = {
            "name": tool_name(slug),
            "actor": f"{OWNER}/{slug}",
            "title": act.get("title") or slug,
            "description": overrides.get(tool_name(slug)) or text(act.get("description")),
            "storeDescription": text(act.get("description")),
            "url": f"https://apify.com/{OWNER}/{slug}",
            "pricing": price_lines(act),
            "inputSchema": {
                "type": "object",
                "properties": props,
                "required": required,
                "additionalProperties": False,
            },
        }
        if old is not None:
            # Preserve editorial listing metadata and any additional source fields.
            for key, value in old.items():
                if key not in tool:
                    tool[key] = copy.deepcopy(value)
            if old.get("pricing") != tool["pricing"]:
                listing = tool.setdefault("listing", {})
                listing.pop("price", None)
        else:
            tool["domain"] = domain
            tool["visibility"] = "public"
        tools.append(tool)
        if tool_name(slug) not in overrides:
            print(f"warn {slug}: no TDQS description in {DESCRIPTIONS.name}; using the Store blurb", file=sys.stderr)
        print(f"ok {slug}: {len(props)} inputs", file=sys.stderr)
    return tools


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--add-tool", help="slug of a newly published public Actor to add")
    parser.add_argument("--domain", choices=sorted(catalog_sync.DOMAINS), help="domain for --add-tool")
    args = parser.parse_args()
    if args.domain and not args.add_tool:
        parser.error("--domain requires --add-tool")
    data = source_data()
    data["tools"] = build(args.add_tool, args.domain)
    catalog_sync.validate(data)
    # Render all generated surfaces before writing, so a generation error leaves the source unchanged.
    catalog_sync.generated(data, OUT.parents[2])
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}", file=sys.stderr)
    for name in catalog_sync.write_all(data, OUT.parents[2]):
        print(f"updated {name}", file=sys.stderr)


if __name__ == "__main__":
    main()
