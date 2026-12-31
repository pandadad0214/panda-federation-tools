"""Keep the LobeHub owner manifest consistent with the package."""

import json
import tomllib
from pathlib import Path

from panda_federation_tools.catalog import load_catalog

ROOT = Path(__file__).resolve().parents[1]


def test_lobehub_manifest_matches_package():
    manifest = json.loads((ROOT / "lhm.plugin.json").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    assert manifest["identifier"] == "pandadad0214-panda-federation-tools"
    assert manifest["version"] == project["version"]
    assert manifest["artifacts"]["pypi"] == {"packageName": project["name"], "version": project["version"]}

    names = [tool["name"] for tool in manifest["tools"]]
    assert len(names) == len(set(names))
    assert set(names) == {tool.name for tool in load_catalog()}
    assert all(tool["inputSchema"]["type"] == "object" for tool in manifest["tools"])

    options = manifest["deploymentOptions"]
    recommended = [option for option in options if option.get("isRecommended")]
    assert len(recommended) == 1
    # Only the combined server exposes every tool declared in this manifest.
    assert recommended[0]["connection"]["args"] == [project["name"]]

    scripts = set()
    for option in options:
        connection = option["connection"]
        assert connection["type"] == "stdio"
        assert connection["command"] == "uvx"
        args = connection["args"]
        if len(args) == 1:
            scripts.add(args[0])
        else:
            assert len(args) == 3 and args[:2] == ["--from", project["name"]]
            scripts.add(args[2])
        assert connection["configSchema"]["required"] == ["APIFY_TOKEN"]
    assert scripts == set(project["scripts"])
