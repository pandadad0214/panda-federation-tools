#!/usr/bin/env python3
"""Generate and check catalog surfaces from src/panda_federation_tools/catalog.json.

    python scripts/catalog_sync.py
    python scripts/catalog_sync.py --check
    python scripts/catalog_sync.py --check --site ../pandafederation.github.io
    python scripts/catalog_sync.py --refresh-visibility
    python scripts/catalog_sync.py --report-only --report-dir /tmp/catalog-report --live-diff

Only the Python standard library is required.
"""

from __future__ import annotations

import argparse
import ast
import copy
import difflib
import html
import http.client
import json
import math
import random
import re
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "src/panda_federation_tools/catalog.json"
OWNER = "pandadad0214"
API = "https://api.apify.com/v2/"
START = "<!-- catalog:readme:start -->"
END = "<!-- catalog:readme:end -->"
PRIVATE_LABEL = "Private — not public on the Apify Store"
# These Actors remain marked private until an explicit repository change.
HELD_PRIVATE = frozenset({"international-public-tenders", "bulk-file-image-downloader"})
DOMAINS = {
    "research": ("Research", "panda-research-tools", "research"),
    "public-funding": ("Public funding", "panda-public-funding-tools", "funding"),
    "leads": ("Leads", "panda-leads-tools", "leads"),
    "web-security": ("Web security", "panda-web-security-tools", "security"),
}
FULL_NOTE = f"Visibility: {PRIVATE_LABEL}."
APIFY_LINK = re.compile(r"apify\.com/pandadad0214/([a-z0-9_-]+)")
CARD = re.compile(r'<article\b[^>]*class="[^"]*\bcard\b[^"]*"[^>]*>.*?</article>', re.S)

Json = dict[str, Any]


class CatalogError(ValueError):
    pass


def dumps(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def slug_of(tool: Json) -> str:
    return str(tool["actor"]).split("/", 1)[1]


def is_public(tool: Json) -> bool:
    return tool.get("visibility") == "public" and slug_of(tool) not in HELD_PRIVATE


def money(value: Any) -> str:
    return "$" + format(value, "g")


def md(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value)).replace("|", r"\|").strip()


def default_price(tool: Json) -> str:
    parts = [
        f"{money(p['usd'])} / {str(p.get('title') or p.get('event') or 'result').lower()}"
        for p in tool.get("pricing") or []
        if p.get("usd") is not None
    ]
    if parts:
        return "; ".join(parts)
    if tool["name"] == "hidden_ai_instructions_scanner":
        return "Free"
    return "see the Apify page"


def price_text(tool: Json) -> str:
    return str((tool.get("listing") or {}).get("price") or default_price(tool))


def summary(tool: Json) -> str:
    return str((tool.get("listing") or {}).get("summary") or tool.get("storeDescription") or tool["description"])


def load(root: Path = ROOT) -> Json:
    data: Json = json.loads((root / SOURCE).read_text(encoding="utf-8"))
    validate(data)
    return data


def validate(data: Json) -> None:
    if data.get("owner") != OWNER or not isinstance(data.get("tools"), list):
        raise CatalogError(f"{SOURCE}: expected owner {OWNER} and a tools list")
    names: set[str] = set()
    for t in data["tools"]:
        name = t.get("name", "")
        actor = t.get("actor", "")
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", name):
            raise CatalogError(f"invalid tool name: {name!r}")
        if name in names:
            raise CatalogError(f"duplicate tool: {name}")
        names.add(name)
        if not isinstance(actor, str) or not actor.startswith(OWNER + "/"):
            raise CatalogError(f"{name}: unexpected Actor {actor!r}")
        actual = actor.split("/", 1)[1]
        if actual.replace("-", "_") != name or not re.fullmatch(r"[a-z0-9_-]+", actual):
            raise CatalogError(f"{name}: Actor {actor!r} does not match the tool name")
        if t.get("url") != f"https://apify.com/{OWNER}/{actual}":
            raise CatalogError(f"{name}: unexpected URL {t.get('url')!r}")
        if t.get("visibility") not in ("public", "private"):
            raise CatalogError(f"{name}: visibility must be public or private")
        if actual in HELD_PRIVATE and t["visibility"] != "private":
            raise CatalogError(f"{name}: must remain private (not public)")
        if t["visibility"] == "public" and t.get("visibilityLocked"):
            raise CatalogError(f"{name}: visibility is locked, but the tool is marked public")
        if t.get("domain") not in DOMAINS:
            raise CatalogError(f"{name}: unknown domain {t.get('domain')!r}")
        price = price_text(t)
        for p in t.get("pricing") or []:
            if p.get("usd") is not None and money(p["usd"]) not in price:
                raise CatalogError(f"{name}: listing price {price!r} does not contain {money(p['usd'])}")
    seen_extra: set[str] = set()
    for extra in data.get("additionalPublicActors", []):
        slug = extra.get("slug", "")
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            raise CatalogError(f"invalid additional Actor: {slug!r}")
        if extra.get("visibility") not in ("public", "private"):
            raise CatalogError(f"{slug}: visibility must be public or private")
        if slug in HELD_PRIVATE or slug.replace("-", "_") in names or slug in seen_extra:
            raise CatalogError(f"{slug}: duplicate additional Actor or a held-private Actor")
        seen_extra.add(slug)


def ordered(data: Json) -> list[Json]:
    tools: list[Json] = data["tools"]
    return [
        t
        for _, t in sorted(
            enumerate(tools),
            key=lambda pair: (int((pair[1].get("listing") or {}).get("order", 10000 + pair[0])), pair[0]),
        )
    ]


def count_label(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def render_readme(data: Json) -> str:
    tools = ordered(data)
    public = sum(is_public(t) for t in tools)
    private = len(tools) - public
    out = [
        START,
        "<!-- Generated by scripts/catalog_sync.py from src/panda_federation_tools/catalog.json. -->",
        "",
        f"**Apify Store visibility:** {count_label(public, 'public Actor')}; {private} not public. "
        "[Full visibility list](https://github.com/pandadad0214/panda-federation-tools/blob/main/"
        "docs/catalog/visibility.json) · "
        "[Public MCP catalog](https://github.com/pandadad0214/panda-federation-tools/blob/main/"
        "docs/catalog/mcp-catalog.json).",
        "",
    ]
    for domain, (title, package, _) in DOMAINS.items():
        group = [t for t in tools if t["domain"] == domain]
        n_public = sum(is_public(t) for t in group)
        n_private = len(group) - n_public
        heading = count_label(n_public, "public tool")
        if n_private:
            heading += f", {n_private} not public"
        out += [
            f"#### {title} (`{package}`) — {heading}",
            "",
            "| MCP tool | Apify Actor | What it does | Price (Apify free plan) |",
            "|---|---|---|---|",
        ]
        for t in group:
            slug = slug_of(t)
            actor = f"[{slug}]({t['url']})" if is_public(t) else f"{slug} **({PRIVATE_LABEL})**"
            out.append(f"| `{t['name']}` | {actor} | {md(summary(t))} | {md(price_text(t))} |")
        out.append("")
    out.append(END)
    return "\n".join(out)


def replace_readme(text: str, data: Json) -> str:
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise CatalogError("README.md must contain exactly one ordered pair of catalog:readme markers")
    a = text.index(START)
    b = text.index(END) + len(END)
    return text[:a] + render_readme(data) + text[b:]


def llms_line(t: Json) -> str:
    listing = t.get("listing") or {}
    label = md(listing.get("llmsLabel") or t["title"]).replace("[", "(").replace("]", ")")
    suffix = str(listing.get("llmsSuffix") or "")
    desc = re.sub(r"\s+", " ", str(listing.get("llmsDescription") or summary(t))).strip()
    prefix = f"- [{label}]({t['url']})" if is_public(t) else f"- {label} — **{PRIVATE_LABEL}**"
    return f"{prefix}{suffix} [MCP tool `{t['name']}`]: {desc}"


def render_llms(text: str, data: Json) -> str:
    tools = {t["name"]: t for t in data["tools"]}
    seen: set[str] = set()
    out: list[str] = []
    start, end = "<!-- catalog:llms:start -->", "<!-- catalog:llms:end -->"
    if start in text or end in text:
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
            raise CatalogError("llms.txt has invalid catalog markers")
        a, b = text.index(start), text.index(end)
        rest = text[b + len(end) :]
        text = text[:a] + rest.lstrip("\n")
    for line in text.splitlines(keepends=True):
        m = re.search(r"\[MCP tool `([a-z0-9_]+)`\]", line) if line.startswith("- ") else None
        if not m:
            out.append(line)
            continue
        name = m.group(1)
        if name not in tools:
            raise CatalogError(f"llms.txt lists unknown tool {name}; remove that line or restore the tool")
        if name in seen:
            raise CatalogError(f"llms.txt lists {name} more than once")
        seen.add(name)
        out.append(llms_line(tools[name]) + ("\n" if line.endswith("\n") else ""))
    missing = [t for t in ordered(data) if t["name"] not in seen]
    result = "".join(out)
    if missing:
        block = start + "\n## Additional tools\n\n" + "\n".join(llms_line(t) for t in missing) + "\n" + end + "\n\n"
        marker = "## Typical workflows"
        if marker in result:
            result = result.replace(marker, block + marker, 1)
        else:
            result = result.rstrip("\n") + "\n\n" + block.rstrip("\n") + "\n"
    return result


def render_full(text: str, data: Json) -> str:
    tools: dict[str, Json] = {t["name"]: t for t in data["tools"]}
    chunks = re.split(r"(?m)(?=^## )", text)
    seen: set[str] = set()
    out: list[str] = []
    for chunk in chunks:
        m = re.search(r"(?m)^MCP tool \(this repo\): `([a-z0-9_]+)`$", chunk)
        if not m:
            out.append(chunk)
            continue
        name = m.group(1)
        if name not in tools:
            raise CatalogError(f"llms-full.txt lists unknown tool {name}")
        if name in seen:
            raise CatalogError(f"llms-full.txt lists {name} more than once")
        seen.add(name)
        t = tools[name]
        chunk = re.sub(r"(?m)^Visibility: .*\n", "", chunk)
        url_line = re.search(r"(?m)^URL: .*$", chunk)
        if not url_line:
            raise CatalogError(f"llms-full.txt section for {name} has no URL line")
        chunk = chunk[: url_line.start()] + f"URL: {t['url']}" + chunk[url_line.end() :]
        if not is_public(t):
            m = re.search(r"(?m)^MCP tool \(this repo\): .*$", chunk)
            if m is None:
                raise CatalogError(f"llms-full.txt section for {name} lost its tool line")
            chunk = chunk[: m.end()] + "\n" + FULL_NOTE + chunk[m.end() :]
        out.append(chunk)
    result = "".join(out)
    missing = [t for t in ordered(data) if t["name"] not in seen]
    if missing:
        additions = []
        for t in missing:
            inputs = list((t.get("inputSchema") or {}).get("properties") or {})
            lines = [
                "## " + " ".join(t["title"].split()),
                "",
                f"URL: {t['url']}",
                f"MCP tool (this repo): `{t['name']}`",
            ]
            if not is_public(t):
                lines.append(FULL_NOTE)
            lines += [
                "Use when: " + " ".join(summary(t).split()),
                "Input: " + (", ".join(f"`{x}`" for x in inputs) if inputs else "none"),
                f"Price: {price_text(t)}",
                "",
                "",
            ]
            additions.append("\n".join(lines))
        marker = "## Quiet File Team MCP"
        block = "".join(additions)
        if marker in result:
            result = result.replace(marker, block + marker, 1)
        else:
            result = result.rstrip("\n") + "\n\n" + block.rstrip("\n") + "\n"
    return result


def render_card(t: Json) -> str:
    if not is_public(t):
        raise CatalogError(f"refusing to render a public site card for {t['name']}")
    slug = slug_of(t)
    e = html.escape
    domain_title, package, family = DOMAINS[t["domain"]]
    return (
        f'<article class="card" data-family="{family}" id="card-{e(slug)}">'
        f'<div class="meta"><span class="pill">{family}</span></div>'
        f"<h3>{e(t['title'])}</h3><p>{e(summary(t))}</p>\n"
        f"<p>{e(price_text(t))}</p>"
        f'<div class="links"><a href="{e(t["url"], quote=True)}" rel="noopener">Apify Store</a> '
        f'<a href="mcp/{package}/">{e(domain_title)} MCP</a></div></article>'
    )


def visibility_data(data: Json) -> Json:
    tools = []
    for t in data["tools"]:
        public = is_public(t)
        row: Json = {
            "name": t["name"],
            "slug": slug_of(t),
            "domain": t["domain"],
            "visibility": "public" if public else "private",
            "public": public,
        }
        if public:
            row["url"] = t["url"]
        tools.append(row)
    return {
        "source": SOURCE,
        "counts": {
            "total": len(tools),
            "public": sum(t["public"] for t in tools),
            "private": sum(not t["public"] for t in tools),
        },
        "tools": tools,
        "additionalActors": data.get("additionalPublicActors", []),
    }


def generated(data: Json, root: Path = ROOT) -> dict[str, str]:
    validate(data)

    def read(name: str) -> str:
        return (root / name).read_text(encoding="utf-8")

    mcp = {
        "source": SOURCE,
        "tools": [
            {
                "name": t["name"],
                "title": t["title"],
                "description": t["description"],
                "inputSchema": t["inputSchema"],
                "actor": t["actor"],
                "url": t["url"],
                "domain": t["domain"],
                "visibility": "public",
                "pricing": t.get("pricing") or [],
            }
            for t in data["tools"]
            if is_public(t)
        ],
    }
    cards = (
        "<!-- Generated by scripts/catalog_sync.py. Public Actors only. -->\n"
        + "\n".join(render_card(t) for t in ordered(data) if is_public(t))
        + "\n"
    )
    return {
        "README.md": replace_readme(read("README.md"), data),
        "llms.txt": render_llms(read("llms.txt"), data),
        "llms-full.txt": render_full(read("llms-full.txt"), data),
        "docs/catalog/mcp-catalog.json": dumps(mcp),
        "docs/catalog/visibility.json": dumps(visibility_data(data)),
        "docs/catalog/site-cards.html": cards,
    }


def compare(expected: set[str], actual: list[str] | set[str]) -> Json:
    items = list(actual)
    actual_set = set(items)
    duplicates = sorted({x for x in items if items.count(x) > 1})
    return {
        "missing": sorted(expected - actual_set),
        "unexpected": sorted(actual_set - expected),
        "duplicates": duplicates,
    }


def has_diff(diff: Json) -> bool:
    return bool(diff.get("missing") or diff.get("unexpected") or diff.get("duplicates"))


def format_diff(d: Json) -> str:
    parts = [f"{key}: {', '.join(d[key])}" for key in ("missing", "unexpected", "duplicates") if d.get(key)]
    return "; ".join(parts) or "no differences"


def domain_check(data: Json, root: Path) -> list[str]:
    path = root / "src/panda_federation_tools/domains.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    actual: dict[str, list[str]] = {}
    found = False
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "DOMAINS":
            value = node.value
            if not isinstance(value, ast.Dict):
                return ["domains.py: DOMAINS is not a dictionary"]
            found = True
            for key, val in zip(value.keys, value.values, strict=True):
                if key is None:
                    return ["domains.py: unexpected dictionary expansion"]
                domain = str(ast.literal_eval(key))
                for n in ast.walk(val):
                    if isinstance(n, ast.Constant) and isinstance(n.value, str):
                        actual.setdefault(n.value, []).append(domain)
    if not found:
        return ["domains.py: DOMAINS not found"]
    expected = {t["name"]: t["domain"] for t in data["tools"]}
    errors = []
    for name in sorted(set(expected) | set(actual)):
        want = [expected[name]] if name in expected else []
        if actual.get(name, []) != want:
            errors.append(f"domains.py: {name} is in {actual.get(name, [])}, catalog says {want}")
    return errors


def public_slugs(data: Json) -> set[str]:
    result = {slug_of(t) for t in data["tools"] if is_public(t)}
    result.update(
        x["slug"]
        for x in data.get("additionalPublicActors", [])
        if x["visibility"] == "public" and x["slug"] not in HELD_PRIVATE
    )
    return result


def private_slugs(data: Json) -> set[str]:
    result = {slug_of(t) for t in data["tools"] if not is_public(t)}
    result.update(x["slug"] for x in data.get("additionalPublicActors", []) if x["visibility"] != "public")
    return result | set(HELD_PRIVATE)


def primary_card_slug(card: str) -> str | None:
    m = re.search(r'<a\b[^>]*href="https://apify\.com/pandadad0214/([a-z0-9_-]+)', card)
    return m.group(1) if m else None


def check_site(data: Json, site: Path) -> tuple[list[str], Json]:
    errors: list[str] = []
    diffs: Json = {}
    if not (site / "apify.html").is_file():
        return [f"{site}: apify.html not found"], diffs
    page = (site / "apify.html").read_text(encoding="utf-8")
    cards = [primary_card_slug(m.group(0)) or "(card without Apify Actor link)" for m in CARD.finditer(page)]
    diff = compare(public_slugs(data), cards)
    diffs["site/apify.html"] = diff
    if has_diff(diff):
        errors.append(f"site/apify.html: {format_diff(diff)}")
    private = private_slugs(data)
    for name in [
        "apify.html",
        "mcp.html",
        "index.html",
        "apify.md",
        "mcp.md",
        "llms.txt",
        "inventory.json",
        "webmcp-catalog.json",
    ]:
        path = site / name
        if path.is_file():
            found = sorted(set(APIFY_LINK.findall(path.read_text(encoding="utf-8"))) & private)
            if found:
                errors.append(f"site/{name}: links to private Actors: {', '.join(found)}")
    for name, key in [("inventory.json", "apify_actors"), ("webmcp-catalog.json", "actors")]:
        path = site / name
        if path.is_file():
            rows = json.loads(path.read_text(encoding="utf-8")).get(key)
            if isinstance(rows, list):
                d = compare(public_slugs(data), [str(x.get("id")) for x in rows])
                diffs[f"site/{name}"] = d
                if has_diff(d):
                    errors.append(f"site/{name}: {format_diff(d)}")
    return errors, diffs


def sync_site(data: Json, site: Path) -> bool:
    """Reconcile site cards and their two data inventories, preserving curated public entries."""
    validate(data)
    planned: dict[Path, str] = {}
    if not (site / "apify.html").is_file():
        raise CatalogError(f"{site}: apify.html not found")
    path = site / "apify.html"
    page = path.read_text(encoding="utf-8")
    matches = list(CARD.finditer(page))
    if not matches:
        raise CatalogError("site/apify.html: no tool cards found; refusing to change the page")
    allowed = public_slugs(data)
    known = {slug_of(t) for t in data["tools"]} | {x["slug"] for x in data.get("additionalPublicActors", [])}
    seen: set[str] = set()
    pieces: list[str] = []
    cursor = 0
    families: dict[str, str] = {}
    for m in matches:
        pieces.append(page[cursor : m.start()])
        card = m.group(0)
        slug = primary_card_slug(card)
        if slug is None:
            raise CatalogError("site/apify.html: card without an Apify Actor link; refusing to guess")
        if slug not in known:
            raise CatalogError(f"site/apify.html: unknown Actor card {slug}; add it to the catalog or remove the card")
        family = re.search(r'data-family="([^"]+)"', card)
        if family:
            families[slug] = html.unescape(family.group(1))
        if slug in allowed and slug not in seen:
            pieces.append(card)
            seen.add(slug)
        cursor = m.end()
    pieces.extend(render_card(t) for t in ordered(data) if is_public(t) and slug_of(t) not in seen)
    pieces.append(page[cursor:])
    planned[path] = "".join(pieces)

    for name, key, field in [
        ("inventory.json", "apify_actors", "blurb"),
        ("webmcp-catalog.json", "actors", "description"),
    ]:
        file = site / name
        if not file.is_file():
            continue
        raw = file.read_text(encoding="utf-8")
        doc = json.loads(raw)
        rows = doc.get(key)
        if not isinstance(rows, list):
            raise CatalogError(f"site/{name}: {key} is not a list")
        kept = []
        present: set[str] = set()
        for row in rows:
            slug = str(row.get("id"))
            if slug not in known:
                raise CatalogError(f"site/{name}: unknown Actor {slug}; add it to the catalog or remove the entry")
            if slug in allowed and slug not in present:
                kept.append(row)
                present.add(slug)
        for t in data["tools"]:
            slug = slug_of(t)
            if is_public(t) and slug not in present:
                entry = {
                    "id": slug,
                    "title": t["title"],
                    field: summary(t),
                    "family": families.get(slug, DOMAINS[t["domain"]][2]),
                    "url": t["url"],
                }
                kept.append(entry)
                present.add(slug)
        if kept != rows:
            doc[key] = kept
            planned[file] = dumps(doc)
    changed = False
    for file, content in planned.items():
        if file.read_text(encoding="utf-8") != content:
            file.write_text(content, encoding="utf-8")
            changed = True
    return changed


def read_optional(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def surface_diffs(data: Json, root: Path) -> Json:
    tools = data["tools"]
    names = {t["name"] for t in tools}
    public = {slug_of(t) for t in tools if is_public(t)}
    readme = read_optional(root / "README.md")
    block = readme.split(START, 1)[1].split(END, 1)[0] if START in readme and END in readme else ""
    result: Json = {
        "README.md": compare(names, re.findall(r"(?m)^\| `([a-z0-9_]+)` \|", block)),
        "llms.txt": compare(
            names, re.findall(r"(?m)^- .*\[MCP tool `([a-z0-9_]+)`\]:", read_optional(root / "llms.txt"))
        ),
        "llms-full.txt": compare(
            names,
            re.findall(r"(?m)^MCP tool \(this repo\): `([a-z0-9_]+)`$", read_optional(root / "llms-full.txt")),
        ),
    }
    mcp_path = root / "docs/catalog/mcp-catalog.json"
    mcp = json.loads(mcp_path.read_text(encoding="utf-8")) if mcp_path.exists() else {"tools": []}
    result["docs/catalog/mcp-catalog.json"] = compare(
        public, [str(t["actor"]).split("/", 1)[1] for t in mcp.get("tools", [])]
    )
    cards = [
        primary_card_slug(m.group(0)) or "(unknown)"
        for m in CARD.finditer(read_optional(root / "docs/catalog/site-cards.html"))
    ]
    result["docs/catalog/site-cards.html"] = compare(public, cards)
    return result


def check(data: Json, root: Path = ROOT, site: Path | None = None, verbose: bool = False) -> list[str]:
    errors: list[str] = []
    for name, expected in generated(data, root).items():
        actual = read_optional(root / name)
        if actual != expected:
            errors.append(f"{name}: out of date; run python scripts/catalog_sync.py")
            if verbose:
                diff = difflib.unified_diff(
                    actual.splitlines(),
                    expected.splitlines(),
                    fromfile=name,
                    tofile=name + " (generated)",
                    lineterm="",
                )
                errors.extend(list(diff)[:80])
    for name, d in surface_diffs(data, root).items():
        if has_diff(d):
            errors.append(f"{name}: {format_diff(d)}")
    private = private_slugs(data)
    for name in ["README.md", "llms.txt", "docs/catalog/mcp-catalog.json", "docs/catalog/site-cards.html"]:
        found = sorted(set(APIFY_LINK.findall(read_optional(root / name))) & private)
        if found:
            errors.append(f"{name}: links to private Actors: {', '.join(found)}")
    errors.extend(domain_check(data, root))
    if site is not None:
        errors.extend(check_site(data, site)[0])
    return errors


def write_all(data: Json, root: Path = ROOT) -> list[str]:
    outputs = generated(data, root)  # render everything before writing anything
    changed = []
    for name, content in outputs.items():
        path = root / name
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            changed.append(name)
    return changed


HTTP_ATTEMPTS = 4
RETRYABLE_HTTP = frozenset({408, 429, 500, 502, 503, 504, 520, 521, 522, 523, 524})
MAX_RETRY_WAIT = 60.0
_cooldown_lock = threading.Lock()
_cooldown_until: dict[tuple[str, bool], float] = {}


def _retry_after(value: str | None) -> float | None:
    """Parse seconds or an HTTP date; ignore missing or invalid values."""
    if not value:
        return None
    try:
        seconds = float(value.strip())
    except ValueError:
        try:
            date = parsedate_to_datetime(value.strip())
        except (TypeError, ValueError, IndexError, OverflowError):
            return None
        if date.tzinfo is None:
            date = date.replace(tzinfo=UTC)
        seconds = (date - datetime.now(UTC)).total_seconds()
    if math.isnan(seconds) or seconds < 0:
        return None
    return min(seconds, MAX_RETRY_WAIT)


def _rate_limit_wait(headers: Any) -> float | None:
    if not headers:
        return None
    retry_after = _retry_after(headers.get("Retry-After"))
    if retry_after is not None:
        return retry_after
    if str(headers.get("X-RateLimit-Remaining", "")).strip() == "0":
        return _retry_after(headers.get("X-RateLimit-Reset"))
    return None


def _set_cooldown(key: tuple[str, bool], seconds: float) -> None:
    with _cooldown_lock:
        _cooldown_until[key] = max(_cooldown_until.get(key, 0.0), time.monotonic() + seconds)


def _wait_for_cooldown(key: tuple[str, bool]) -> None:
    while True:
        with _cooldown_lock:
            remaining = _cooldown_until.get(key, 0.0) - time.monotonic()
        if remaining <= 0:
            return
        time.sleep(min(remaining, MAX_RETRY_WAIT))


def fetch_apify_json(req: urllib.request.Request) -> Any:
    """Read an idempotent Apify GET, retrying only transient failures a bounded number of times."""
    key = (urllib.parse.urlsplit(req.full_url).netloc, req.has_header("Authorization"))
    for attempt in range(1, HTTP_ATTEMPTS + 1):
        _wait_for_cooldown(key)
        server_wait: float | None = None
        error: Exception
        try:
            with urllib.request.urlopen(req, timeout=30) as response:  # noqa: S310 - fixed HTTPS API
                data = json.load(response)["data"]
                headers = getattr(response, "headers", None)
                if headers and str(headers.get("X-RateLimit-Remaining", "")).strip() == "0":
                    reset = _retry_after(headers.get("X-RateLimit-Reset"))
                    if reset:
                        _set_cooldown(key, reset)
                return data
        except urllib.error.HTTPError as e:
            try:
                headers = e.headers
                server_wait = _rate_limit_wait(headers)
            finally:
                e.close()
            if e.code not in RETRYABLE_HTTP:
                raise
            if e.code == 429 or (server_wait is not None):
                shared = server_wait if server_wait is not None else float(2 ** (attempt - 1))
                _set_cooldown(key, shared)
            error = e
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
            reason = e.reason if isinstance(e, urllib.error.URLError) else e
            if isinstance(reason, ssl.SSLCertVerificationError):
                raise
            error = e

        if attempt == HTTP_ATTEMPTS:
            print(f"Apify request failed after {attempt} attempts: {req.full_url}: {error}", file=sys.stderr)
            raise error
        # HTTP 404 and other permanent errors are raised above; only transient errors reach this point.
        delay = float(2 ** (attempt - 1)) + random.SystemRandom().uniform(0, 0.5)
        if server_wait is not None:
            delay = max(delay, server_wait)
        delay = min(delay, MAX_RETRY_WAIT)
        print(
            f"Apify request failed: {req.full_url}: {error}; "
            f"retrying in {delay:.1f}s (attempt {attempt + 1}/{HTTP_ATTEMPTS})",
            file=sys.stderr,
        )
        time.sleep(delay)
    raise AssertionError("unreachable")


def anonymous_get(url: str) -> Any:
    if not url.startswith(API):
        raise CatalogError(f"unexpected URL: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "panda-federation-tools-catalog"})  # noqa: S310
    return fetch_apify_json(req)


def live_public(slug: str) -> bool:
    """Anonymous check. Only HTTP 404 means not public; other failures abort."""
    try:
        actor = anonymous_get(f"{API}acts/{OWNER}~{urllib.parse.quote(slug, safe='')}")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise
    if not isinstance(actor, dict) or not isinstance(actor.get("isPublic"), bool):
        raise CatalogError(f"{slug}: Apify response did not include a boolean isPublic")
    return bool(actor["isPublic"])


def live_store() -> set[str]:
    result: set[str] = set()
    offset = 0
    while True:
        query = urllib.parse.urlencode({"username": OWNER, "limit": 100, "offset": offset})
        data = anonymous_get(f"{API}store?{query}")
        items = data["items"]
        result.update(str(i["name"]) for i in items if i.get("username") == OWNER)
        offset += len(items)
        if offset >= int(data.get("total", offset)):
            return result
        if not items:
            raise CatalogError("Apify Store returned an incomplete result")


def live_visibility(data: Json) -> dict[str, bool]:
    slugs = [slug_of(t) for t in data["tools"]]
    slugs += [x["slug"] for x in data.get("additionalPublicActors", [])]
    with ThreadPoolExecutor(max_workers=6) as pool:
        return dict(zip(slugs, pool.map(live_public, slugs), strict=True))


def apply_visibility(data: Json, live: dict[str, bool]) -> tuple[Json, list[str]]:
    """Demote anything no longer public. Never promote an Actor automatically."""
    demotions = [slug_of(t) for t in data["tools"] if t["visibility"] == "public" and not live[slug_of(t)]]
    if len(demotions) > 3:
        raise CatalogError(
            "refusing to mark more than 3 Actors private in one refresh: "
            + ", ".join(demotions)
            + "; verify Apify and edit the catalog manually if this is real"
        )
    result = copy.deepcopy(data)
    notes: list[str] = []
    entries: list[tuple[str, Json]] = [(slug_of(t), t) for t in result["tools"]]
    entries += [(x["slug"], x) for x in result.get("additionalPublicActors", [])]
    for slug, entry in entries:
        if not live[slug] and entry["visibility"] == "public":
            entry["visibility"] = "private"
            notes.append(f"{slug}: no longer public; marked private")
        elif live[slug] and entry["visibility"] == "private":
            notes.append(f"{slug}: public on Apify but private in the catalog; left private for manual review")
    return result, notes


def normalize_name(name: str) -> str:
    return name.split("/")[-1].replace("-", "_")


def baseline_entries(data: Any) -> dict[str, Json]:
    """Accept a source catalog, a visibility snapshot, an MCP catalog, or a list of names."""
    rows = data
    additional: list[Json] = []
    if isinstance(data, dict):
        rows = data.get("tools")
        additional = data.get("additionalActors") or data.get("additionalPublicActors") or []
    if not isinstance(rows, list):
        raise CatalogError("baseline must be a catalog object or a list of tool names")
    out: dict[str, Json] = {}
    for row in rows:
        if isinstance(row, str):
            out[normalize_name(row)] = {"visibility": None}
            continue
        name = normalize_name(str(row.get("name") or row.get("slug") or ""))
        visibility = row.get("visibility")
        if visibility is None and "public" in row:
            visibility = "public" if row["public"] else "private"
        out[name] = {
            "visibility": visibility,
            **{key: row.get(key) for key in ("title", "domain", "pricing", "description")},
        }
    for row in additional:
        out[normalize_name(str(row["slug"]))] = {"visibility": row.get("visibility")}
    return out


def current_entries(data: Json) -> dict[str, Json]:
    snapshot = copy.deepcopy(data)
    for t in snapshot["tools"]:
        t["visibility"] = "public" if is_public(t) else "private"
    return baseline_entries(snapshot)


def diff_entries(before: dict[str, Json], after: dict[str, Json]) -> Json:
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    visibility = []
    changed = []
    for name in sorted(set(before) & set(after)):
        a, b = before[name], after[name]
        if a.get("visibility") is not None and a.get("visibility") != b.get("visibility"):
            visibility.append({"name": name, "from": a["visibility"], "to": b.get("visibility")})
        fields = [
            key
            for key in ("title", "domain", "pricing", "description")
            if a.get(key) is not None and b.get(key) is not None and a.get(key) != b.get(key)
        ]
        if fields:
            changed.append({"name": name, "fields": fields})
    return {
        "added": added,
        "removed": removed,
        "visibilityChanged": visibility,
        "changed": changed,
        "sameNames": not added and not removed,
    }


def git(root: Path, args: list[str]) -> str:
    result = subprocess.run(  # noqa: S603 - fixed executable, no shell
        ["git", *args],  # noqa: S607
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise CatalogError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def baseline_from_git(root: Path, ref: str | None, days: int) -> tuple[Any, str]:
    if ref is None:
        commit = git(root, ["rev-list", "-1", f"--before={days} days ago", "HEAD", "--", SOURCE]).strip()
        if not commit:
            commits = git(root, ["rev-list", "--reverse", "HEAD", "--", SOURCE]).splitlines()
            if not commits:
                raise CatalogError("no catalog history found")
            commit = commits[0]
    else:
        if ref.startswith("-"):
            raise CatalogError("invalid baseline ref")
        commit = git(root, ["rev-parse", "--verify", f"{ref}^{{commit}}"]).strip()
    return json.loads(git(root, ["show", f"{commit}:{SOURCE}"])), commit


def make_report(
    data: Json, root: Path, baseline: Any, baseline_label: str, live: bool = False, site: Path | None = None
) -> Json:
    current = current_entries(data)
    changes = diff_entries(baseline_entries(baseline), current)
    surfaces = surface_diffs(data, root)
    errors = check(data, root)
    if site is not None:
        site_errors, site_diffs = check_site(data, site)
        errors += site_errors
        surfaces.update(site_diffs)

    by_name = {t["name"]: t for t in data["tools"]}
    extras = {normalize_name(x["slug"]): x for x in data.get("additionalPublicActors", [])}
    actions: list[Json] = []

    def add_action(name: str, reason: str, force_remove: bool = False) -> None:
        t = by_name.get(name)
        extra = extras.get(name)
        public = bool(t and is_public(t)) or bool(extra and extra.get("visibility") == "public")
        if force_remove:
            public = False
        item: Json = {
            "name": name,
            "reason": reason,
            "action": "update or list publicly" if public else "remove from public listings; do not publish",
            "visibility": "public" if public else "private",
        }
        if public and t:
            item.update(title=t["title"], url=t["url"], summary=summary(t), price=price_text(t))
        elif public and extra:
            item.update(title=extra.get("title", name), url=f"https://apify.com/{OWNER}/{extra['slug']}")
        actions.append(item)

    for name in changes["added"]:
        add_action(name, "added since baseline")
    for name in changes["removed"]:
        add_action(name, "removed since baseline", force_remove=True)
    changed_visibility = {c["name"] for c in changes["visibilityChanged"]}
    for c in changes["visibilityChanged"]:
        add_action(c["name"], f"visibility changed from {c['from']} to {c['to']}")
    for c in changes["changed"]:
        if current[c["name"]]["visibility"] == "public" and c["name"] not in changed_visibility:
            add_action(c["name"], "changed: " + ", ".join(c["fields"]))

    live_report: Json | None = None
    if live:
        visibility = live_visibility(data)
        store = live_store()
        entries = [(slug_of(t), is_public(t)) for t in data["tools"]]
        entries += [(x["slug"], x["visibility"] == "public") for x in data.get("additionalPublicActors", [])]
        mismatches = [
            {
                "slug": slug,
                "catalog": "public" if public else "private",
                "apify": "public" if visibility[slug] else "private",
            }
            for slug, public in entries
            if visibility[slug] != public
        ]
        for m in mismatches:
            # Do not recommend publishing either way: a human reviews live visibility mismatches first.
            add_action(
                normalize_name(m["slug"]),
                f"catalog is {m['catalog']}; Apify is {m['apify']}; review before syncing",
                force_remove=True,
            )
        live_report = {
            "visibilityMismatches": mismatches,
            "storeNotInCatalog": sorted(store - {slug for slug, _ in entries}),
            "storeDiffersFromPublicCatalog": compare(public_slugs(data), sorted(store)),
        }

    # The Apify Store search listing can lag behind an Actor that is already public
    # according to the direct Actor endpoint. Keep that listing difference in the
    # report, but only fail on direct visibility mismatches or uncatalogued Store Actors.
    live_drift = bool(live_report and (live_report["visibilityMismatches"] or live_report["storeNotInCatalog"]))
    return {
        "source": SOURCE,
        "baseline": baseline_label,
        "counts": visibility_data(data)["counts"],
        "drift": bool(errors or live_drift or any(has_diff(d) for d in surfaces.values())),
        "errors": errors,
        "changes": changes,
        "surfaces": surfaces,
        "live": live_report,
        "miniMoney": {
            "consumer": "Mini-Money weekly sync",
            "actions": actions,
            "doNotList": sorted(private_slugs(data)),
        },
    }


def report_markdown(report: Json) -> str:
    c = report["counts"]
    lines = [
        "# Catalog check",
        "",
        f"Source: `{report['source']}`. Baseline: `{report['baseline']}`.",
        f"Tools: {c['total']} total, {c['public']} public, {c['private']} not public.",
        f"Drift: **{'yes' if report['drift'] else 'no'}**.",
        "",
        "## Tool-name differences by surface",
        "",
    ]
    for name, d in report["surfaces"].items():
        lines.append(f"- `{name}`: {format_diff(d)}")
    ch = report["changes"]
    visibility = [f"{x['name']} ({x['from']} -> {x['to']})" for x in ch["visibilityChanged"]]
    other = [f"{x['name']} ({', '.join(x['fields'])})" for x in ch["changed"]]
    lines += [
        "",
        "## Changes since baseline",
        "",
        f"- Added: {', '.join(ch['added']) or 'none'}",
        f"- Removed: {', '.join(ch['removed']) or 'none'}",
        f"- Visibility changed: {', '.join(visibility) or 'none'}",
        f"- Other changes: {', '.join(other) or 'none'}",
    ]
    live = report.get("live")
    if live is not None:
        lines += ["", "## Live Apify Store", ""]
        for m in live["visibilityMismatches"]:
            lines.append(f"- {m['slug']}: catalog {m['catalog']}, Apify {m['apify']}")
        lines.append(
            "- Public Store Actors missing from the catalog: " + (", ".join(live["storeNotInCatalog"]) or "none")
        )
        lines.append(
            "- Store listing versus catalog public Actors (Store search can lag): "
            + format_diff(live["storeDiffersFromPublicCatalog"])
        )
    if report["errors"]:
        lines += ["", "## Errors", ""] + [f"- {e}" for e in report["errors"]]
    lines += ["", "## Mini-Money weekly sync", ""]
    actions = report["miniMoney"]["actions"]
    if actions:
        lines += ["| Tool | Action | Reason |", "|---|---|---|"]
        lines += [f"| `{a['name']}` | {a['action']} | {md(a['reason'])} |" for a in actions]
    else:
        lines.append("No changed tools to sync.")
    private = ", ".join(f"`{s}`" for s in report["miniMoney"]["doNotList"])
    lines += ["", f"Do not list as public: {private}.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="fail if generated files or tool names differ")
    mode.add_argument("--report-only", action="store_true", help="write a report without changing generated files")
    parser.add_argument(
        "--refresh-visibility", action="store_true", help="mark Actors private if Apify no longer serves them publicly"
    )
    parser.add_argument("--site", type=Path, help="local PandaFederation/pandafederation.github.io checkout")
    parser.add_argument(
        "--write-site", action="store_true", help="reconcile only apify.html cards in --site; no commit or publish"
    )
    parser.add_argument("--report-dir", type=Path, help="write Monday and Mini-Money reports here")
    baseline = parser.add_mutually_exclusive_group()
    baseline.add_argument("--baseline", type=Path, help="previous catalog JSON or list of names")
    baseline.add_argument("--baseline-ref", help="git revision to compare with")
    parser.add_argument("--days", type=int, default=7, help="default comparison window in days (7)")
    parser.add_argument("--live-diff", action="store_true", help="compare with the live public Apify Store")
    parser.add_argument("--fail-on-drift", action="store_true", help="exit 1 if a report finds drift")
    args = parser.parse_args(argv)
    root: Path = args.root.resolve()
    try:
        data = load(root)
        if args.write_site and (args.site is None or args.check or args.report_only):
            raise CatalogError("--write-site requires --site and cannot be combined with --check or --report-only")
        if args.refresh_visibility and (args.check or args.report_only):
            raise CatalogError("--refresh-visibility cannot be combined with --check or --report-only")
        if args.report_dir is None and (args.live_diff or args.baseline or args.baseline_ref or args.report_only):
            raise CatalogError("reporting options require --report-dir")
        if args.refresh_visibility:
            data, notes = apply_visibility(data, live_visibility(data))
            for note in notes:
                print(note)
            source = root / SOURCE
            if json.loads(source.read_text(encoding="utf-8")) != data:
                generated(data, root)
                source.write_text(dumps(data), encoding="utf-8")

        if args.check:
            errors = check(data, root, args.site, verbose=True)
        elif not args.report_only:
            changed = write_all(data, root)
            print("updated: " + (", ".join(changed) if changed else "nothing"))
            if args.write_site:
                print("site/apify.html: " + ("updated" if sync_site(data, args.site) else "nothing"))
            errors = check(data, root, args.site)
        else:
            errors = []

        drift = False
        if args.report_dir is not None:
            if args.baseline:
                base = json.loads(args.baseline.read_text(encoding="utf-8"))
                label = str(args.baseline)
            else:
                base, label = baseline_from_git(root, args.baseline_ref, args.days)
            report = make_report(data, root, base, label, live=args.live_diff, site=args.site)
            args.report_dir.mkdir(parents=True, exist_ok=True)
            (args.report_dir / "catalog-report.json").write_text(dumps(report), encoding="utf-8")
            (args.report_dir / "mini-money-sync.json").write_text(
                dumps({"baseline": label, **report["miniMoney"]}), encoding="utf-8"
            )
            (args.report_dir / "catalog-report.md").write_text(report_markdown(report), encoding="utf-8")
            print(f"wrote catalog report to {args.report_dir}")
            drift = bool(report["drift"])

        for error in errors:
            print(error, file=sys.stderr)
        if errors or (drift and args.fail_on_drift):
            return 1
        if args.check:
            print("catalog surfaces are in sync")
        return 0
    except (CatalogError, OSError, ValueError, KeyError, urllib.error.URLError, http.client.HTTPException) as e:
        print(f"catalog error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
