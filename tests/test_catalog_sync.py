"""Offline tests for the single-source catalog generator, drift checks and reports."""

from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import sys
import urllib.error
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_script(name: str) -> ModuleType:
    scripts = str(ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


sync = load_script("catalog_sync")
build = load_script("build_catalog")
PRIVATE = ("international-public-tenders", "bulk-file-image-downloader")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for name in [
        sync.SOURCE,
        "README.md",
        "llms.txt",
        "llms-full.txt",
        "src/panda_federation_tools/domains.py",
        "docs/catalog/mcp-catalog.json",
        "docs/catalog/visibility.json",
        "docs/catalog/site-cards.html",
    ]:
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    return tmp_path


def save(root: Path, data: dict[str, Any]) -> None:
    (root / sync.SOURCE).write_text(sync.dumps(data), encoding="utf-8")


def tool(data: dict[str, Any], slug: str) -> dict[str, Any]:
    return next(t for t in data["tools"] if t["actor"] == f"pandadad0214/{slug}")


def test_repository_surfaces_are_generated_and_private_tools_stay_private() -> None:
    data = sync.load(ROOT)
    assert sync.check(data, ROOT) == []
    visibility = json.loads((ROOT / "docs/catalog/visibility.json").read_text(encoding="utf-8"))
    rows = {row["slug"]: row for row in visibility["tools"]}
    mcp = json.loads((ROOT / "docs/catalog/mcp-catalog.json").read_text(encoding="utf-8"))
    public_names = {t["name"] for t in mcp["tools"]}
    cards = (ROOT / "docs/catalog/site-cards.html").read_text(encoding="utf-8")
    for slug in PRIVATE:
        assert rows[slug]["visibility"] == "private"
        assert rows[slug]["public"] is False
        assert "url" not in rows[slug]
        assert slug.replace("-", "_") not in public_names
        assert slug not in cards


def test_generation_is_idempotent(repo: Path) -> None:
    assert sync.write_all(sync.load(repo), repo) == []


@pytest.mark.parametrize(
    "name",
    [
        "README.md",
        "llms.txt",
        "llms-full.txt",
        "docs/catalog/mcp-catalog.json",
        "docs/catalog/visibility.json",
        "docs/catalog/site-cards.html",
    ],
)
def test_check_fails_on_drift_without_writing(repo: Path, name: str) -> None:
    path = repo / name
    original = path.read_text(encoding="utf-8")
    if name == "docs/catalog/mcp-catalog.json":
        value = json.loads(original)
        value["tools"].pop()
        changed = json.dumps(value)
    elif name == "docs/catalog/visibility.json":
        changed = ""
    else:
        # Removing a generated entry must be detected.
        lines = original.splitlines(keepends=True)
        idx = next(i for i, line in enumerate(lines) if "reference" in line.lower() and "checker" in line.lower())
        if name == "README.md":
            idx = next(i for i, line in enumerate(lines) if line.startswith("| `reference_checker` |"))
        elif name == "llms.txt":
            idx = next(i for i, line in enumerate(lines) if "[MCP tool `reference_checker`]" in line)
        elif name == "llms-full.txt":
            idx = next(
                i
                for i, line in enumerate(lines)
                if line.startswith("URL: https://apify.com/pandadad0214/reference-checker")
            )
        elif name.endswith("site-cards.html"):
            idx = next(i for i, line in enumerate(lines) if "<article" in line)
        lines[idx] = lines[idx].replace("reference", "changed-reference") if name.endswith("llms-full.txt") else ""
        changed = "".join(lines)
    path.write_text(changed, encoding="utf-8")
    assert sync.main(["--root", str(repo), "--check"]) == 1
    assert path.read_text(encoding="utf-8") == changed


@pytest.mark.parametrize("slug", PRIVATE)
def test_held_private_actors_cannot_be_marked_public(slug: str) -> None:
    data = sync.load(ROOT)
    entry = tool(data, slug)
    entry["visibility"] = "public"
    entry.pop("visibilityLocked", None)
    with pytest.raises(sync.CatalogError, match="must remain private"):
        sync.validate(data)


def test_visibility_change_removes_tool_from_public_outputs(repo: Path) -> None:
    data = sync.load(repo)
    entry = tool(data, "reference-checker")
    entry["visibility"] = "private"
    save(repo, data)
    before = (repo / "README.md").read_text(encoding="utf-8")
    sync.write_all(data, repo)
    after = (repo / "README.md").read_text(encoding="utf-8")
    assert before.split(sync.START)[0] == after.split(sync.START)[0]
    assert before.split(sync.END)[1] == after.split(sync.END)[1]
    assert entry["url"] not in after
    assert entry["url"] not in (repo / "docs/catalog/site-cards.html").read_text(encoding="utf-8")
    assert sync.check(data, repo) == []


def make_site(tmp_path: Path, data: dict[str, Any]) -> Path:
    site = tmp_path / "site"
    site.mkdir()
    cards = "".join(sync.render_card(t) for t in data["tools"] if sync.is_public(t))
    for extra in data["additionalPublicActors"]:
        slug = extra["slug"]
        cards += f'<article class="card"><a href="https://apify.com/pandadad0214/{slug}">Store</a></article>'
    (site / "apify.html").write_text("<header>keep</header>" + cards + "<footer>keep too</footer>", encoding="utf-8")
    (site / "index.html").write_text("unrelated", encoding="utf-8")
    return site


def test_site_sync_removes_private_cards_and_adds_new_public_cards(tmp_path: Path) -> None:
    data = sync.load(ROOT)
    site = make_site(tmp_path, data)
    assert sync.check_site(data, site)[0] == []
    assert sync.sync_site(data, site) is False

    changed = copy.deepcopy(data)
    tool(changed, "citation-formatter")["visibility"] = "private"
    page = site / "apify.html"
    original = page.read_text(encoding="utf-8")
    start = original.index('<article class="card" data-family="research" id="card-reference-checker">')
    end = original.index("</article>", start) + len("</article>")
    page.write_text(original[:start] + original[end:], encoding="utf-8")
    errors, diffs = sync.check_site(changed, site)
    assert errors
    assert diffs["site/apify.html"]["missing"] == ["reference-checker"]
    assert diffs["site/apify.html"]["unexpected"] == ["citation-formatter"]

    assert sync.sync_site(changed, site) is True
    result = page.read_text(encoding="utf-8")
    assert result.startswith("<header>keep</header>") and result.endswith("<footer>keep too</footer>")
    assert (site / "index.html").read_text(encoding="utf-8") == "unrelated"
    assert sync.check_site(changed, site)[0] == []


def test_unknown_site_card_is_not_silently_removed(tmp_path: Path) -> None:
    data = sync.load(ROOT)
    site = make_site(tmp_path, data)
    page = site / "apify.html"
    content = page.read_text(encoding="utf-8").replace(
        "<footer>",
        '<article class="card"><a href="https://apify.com/pandadad0214/unknown-tool">x</a></article><footer>',
    )
    page.write_text(content, encoding="utf-8")
    with pytest.raises(sync.CatalogError, match="unknown Actor"):
        sync.sync_site(data, site)
    assert page.read_text(encoding="utf-8") == content


def test_live_refresh_only_demotes_and_aborts_on_mass_change() -> None:
    data = sync.load(ROOT)
    live = {sync.slug_of(t): True for t in data["tools"]}
    live.update({x["slug"]: True for x in data["additionalPublicActors"]})
    updated, notes = sync.apply_visibility(data, live)
    assert all(tool(updated, slug)["visibility"] == "private" for slug in PRIVATE)
    assert len(notes) == 2

    live["reference-checker"] = False
    updated, _ = sync.apply_visibility(data, live)
    assert tool(updated, "reference-checker")["visibility"] == "private"
    assert tool(data, "reference-checker")["visibility"] == "public"

    for slug in ["citation-formatter", "literature-search", "grants-finder"]:
        live[slug] = False
    with pytest.raises(sync.CatalogError, match="refusing"):
        sync.apply_visibility(data, live)


def test_live_check_does_not_treat_server_errors_as_private(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(url: str) -> Any:
        raise urllib.error.HTTPError(url, 503, "unavailable", {}, None)  # type: ignore[arg-type]

    monkeypatch.setattr(sync, "anonymous_get", fail)
    with pytest.raises(urllib.error.HTTPError):
        sync.live_public("reference-checker")


def test_refresh_preserves_private_tools_and_never_fetches_their_metadata(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = sync.load(repo)
    calls: list[str] = []

    def fake_get(url: str) -> dict[str, Any]:
        calls.append(url)
        slug = url.split("~", 1)[1].split("/", 1)[0]
        assert slug not in PRIVATE
        entry = tool(data, slug)
        if url.endswith("/builds/default"):
            return {"actorDefinition": {"input": entry["inputSchema"]}}
        return {"title": entry["title"], "description": entry["storeDescription"], "isPublic": True}

    monkeypatch.setattr(build, "OUT", repo / sync.SOURCE)
    monkeypatch.setattr(build, "get", fake_get)
    monkeypatch.setattr(build.catalog_sync, "live_public", lambda slug: slug not in PRIVATE)
    monkeypatch.setattr(
        build,
        "price_lines",
        lambda act: next(t["pricing"] for t in data["tools"] if t["title"] == act["title"]),
    )
    monkeypatch.setattr(sys, "argv", ["build_catalog.py"])
    build.main()
    refreshed = sync.load(repo)
    assert [t["name"] for t in refreshed["tools"]] == [t["name"] for t in data["tools"]]
    for before, after in zip(data["tools"], refreshed["tools"], strict=True):
        for key in ("visibility", "domain", "listing", "pricing"):
            assert after.get(key) == before.get(key)
        if before["visibility"] == "private":
            assert after == before
    assert calls


def test_diff_compares_names_even_when_counts_match() -> None:
    before = sync.baseline_entries(["alpha-tool", "beta-tool"])
    after = sync.baseline_entries(["alpha_tool", "gamma_tool"])
    diff = sync.diff_entries(before, after)
    assert diff["added"] == ["gamma_tool"]
    assert diff["removed"] == ["beta_tool"]
    assert diff["sameNames"] is False


def test_report_for_monday_and_mini_money(repo: Path, tmp_path: Path) -> None:
    data = sync.load(repo)
    baseline = copy.deepcopy(data)
    removed = baseline["tools"].pop(0)
    baseline["tools"].append({"name": "retired_tool", "visibility": "public"})
    base_file = tmp_path / "baseline.json"
    base_file.write_text(json.dumps(baseline), encoding="utf-8")
    out = tmp_path / "report"
    assert (
        sync.main(["--root", str(repo), "--report-only", "--report-dir", str(out), "--baseline", str(base_file)]) == 0
    )
    report = json.loads((out / "catalog-report.json").read_text(encoding="utf-8"))
    assert report["changes"]["added"] == [removed["name"]]
    assert report["changes"]["removed"] == ["retired_tool"]
    mini = json.loads((out / "mini-money-sync.json").read_text(encoding="utf-8"))
    actions = {a["name"]: a for a in mini["actions"]}
    assert actions[removed["name"]]["action"] == "update or list publicly"
    assert actions["retired_tool"]["visibility"] == "private"
    assert set(PRIVATE) <= set(mini["doNotList"])
    assert "Mini-Money weekly sync" in (out / "catalog-report.md").read_text(encoding="utf-8")


def test_new_tool_is_added_to_every_generated_surface(repo: Path) -> None:
    data = sync.load(repo)
    new = copy.deepcopy(data["tools"][0])
    new.update(
        name="example_new_tool",
        actor="pandadad0214/example-new-tool",
        url="https://apify.com/pandadad0214/example-new-tool",
        title="Example <new> tool",
        domain="research",
        visibility="public",
    )
    new.pop("listing")
    data["tools"].append(new)
    save(repo, data)
    sync.write_all(data, repo)
    assert sync.write_all(data, repo) == []
    for name in ["README.md", "llms.txt", "llms-full.txt", "docs/catalog/mcp-catalog.json"]:
        assert "example_new_tool" in (repo / name).read_text(encoding="utf-8")
    assert "Example &lt;new&gt; tool" in (repo / "docs/catalog/site-cards.html").read_text(encoding="utf-8")
    # The runtime domain map must also be updated; the check reports it.
    assert sync.check(data, repo) == ["domains.py: example_new_tool is in [], catalog says ['research']"]
