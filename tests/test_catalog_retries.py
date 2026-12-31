"""Offline regression tests for transient Apify failures during catalog sync."""

from __future__ import annotations

import http.client
import io
import json
import ssl
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta
from email.message import Message
from email.utils import format_datetime
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_catalog as build
import catalog_sync as sync

URL = f"{sync.API}acts/pandadad0214~reference-checker"


class Response(io.BytesIO):
    def __init__(self, payload: Any, headers: dict[str, str] | None = None) -> None:
        super().__init__(payload if isinstance(payload, bytes) else json.dumps(payload).encode())
        self.headers = message(headers or {})


def message(headers: dict[str, str]) -> Message:
    result = Message()
    for key, value in headers.items():
        result[key] = value
    return result


def http_error(code: int, headers: dict[str, str] | None = None) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(URL, code, "test error", message(headers or {}), io.BytesIO(b""))


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.sleeps: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds

    def monotonic(self) -> float:
        return self.now


class FakeApify:
    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.events: list[Any] = []
        self.requests: list[Any] = []
        self.responses: list[Response] = []
        self.clock = Clock()
        monkeypatch.setattr(sync.urllib.request, "urlopen", self.open)
        monkeypatch.setattr(sync.time, "sleep", self.clock.sleep)
        monkeypatch.setattr(sync.time, "monotonic", self.clock.monotonic)
        monkeypatch.setattr(sync, "_cooldown_until", {})

    def open(self, req: Any, timeout: float) -> Response:
        self.requests.append(req)
        assert timeout == 30
        assert self.events, "unexpected extra request"
        event = self.events.pop(0)
        if isinstance(event, Exception):
            raise event
        response = event if isinstance(event, Response) else Response({"data": event})
        self.responses.append(response)
        return response


@pytest.fixture
def api(monkeypatch: pytest.MonkeyPatch) -> FakeApify:
    # The two scripts can load separate module instances in other tests.
    monkeypatch.setattr(build, "catalog_sync", sync)
    return FakeApify(monkeypatch)


@pytest.mark.parametrize("code", [408, 429, 500, 502, 503, 504])
def test_transient_http_error_then_success(api: FakeApify, code: int, capsys: pytest.CaptureFixture[str]) -> None:
    api.events = [http_error(code), http_error(code), {"isPublic": True}]
    assert sync.live_public("reference-checker") is True
    assert len(api.requests) == 3
    assert len(api.clock.sleeps) == 2
    assert 1 <= api.clock.sleeps[0] <= 1.5
    assert 2 <= api.clock.sleeps[1] <= 2.5
    assert all(not req.has_header("Authorization") for req in api.requests)
    assert all(response.closed for response in api.responses)
    assert URL in capsys.readouterr().err


def test_persistent_failure_stops_and_does_not_demote(api: FakeApify, capsys: pytest.CaptureFixture[str]) -> None:
    api.events = [http_error(502) for _ in range(sync.HTTP_ATTEMPTS)]
    with pytest.raises(urllib.error.HTTPError) as caught:
        sync.live_public("reference-checker")
    assert caught.value.code == 502
    assert len(api.requests) == sync.HTTP_ATTEMPTS == 4
    assert len(api.clock.sleeps) == 3
    assert f"Apify request failed after 4 attempts: {URL}" in capsys.readouterr().err


@pytest.mark.parametrize("code", [400, 401, 403, 404, 422])
def test_permanent_http_errors_are_not_retried(api: FakeApify, code: int) -> None:
    api.events = [http_error(code)]
    with pytest.raises(urllib.error.HTTPError) as caught:
        sync.anonymous_get(URL)
    assert caught.value.code == code
    assert len(api.requests) == 1
    assert api.clock.sleeps == []


def test_404_means_not_public_including_after_transient_error(api: FakeApify) -> None:
    api.events = [http_error(404), http_error(502), http_error(404)]
    assert sync.live_public("reference-checker") is False
    assert api.clock.sleeps == []
    assert sync.live_public("reference-checker") is False
    assert len(api.requests) == 3


@pytest.mark.parametrize(
    "error",
    [
        urllib.error.URLError("temporary DNS failure"),
        TimeoutError("timed out"),
        ConnectionResetError("reset"),
        http.client.IncompleteRead(b"partial"),
    ],
)
def test_network_errors_are_retried(api: FakeApify, error: Exception) -> None:
    api.events = [error, {"items": []}]
    assert sync.anonymous_get(URL) == {"items": []}
    assert len(api.requests) == 2


def test_certificate_errors_are_not_retried(api: FakeApify) -> None:
    api.events = [urllib.error.URLError(ssl.SSLCertVerificationError("bad certificate"))]
    with pytest.raises(urllib.error.URLError):
        sync.anonymous_get(URL)
    assert len(api.requests) == 1
    assert api.clock.sleeps == []


@pytest.mark.parametrize("payload", [b"not json", b"{}"])
def test_malformed_success_is_not_retried(api: FakeApify, payload: bytes) -> None:
    api.events = [Response(payload)]
    with pytest.raises((ValueError, KeyError)):
        sync.anonymous_get(URL)
    assert len(api.requests) == 1


@pytest.mark.parametrize(
    ("headers", "expected"),
    [
        ({"Retry-After": "7"}, 7.0),
        ({"Retry-After": "99999"}, 60.0),
        ({"Retry-After": "inf"}, 60.0),
        ({"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "9"}, 9.0),
    ],
)
def test_honors_and_caps_server_wait(api: FakeApify, headers: dict[str, str], expected: float) -> None:
    api.events = [http_error(429, headers), {"ok": True}]
    assert sync.anonymous_get(URL) == {"ok": True}
    assert api.clock.sleeps[0] == expected
    assert sum(api.clock.sleeps) == expected


@pytest.mark.parametrize("value", [None, "", "invalid", "nan", "-1"])
def test_invalid_retry_after_uses_backoff(api: FakeApify, value: str | None) -> None:
    headers = {} if value is None else {"Retry-After": value}
    api.events = [http_error(503, headers), {"ok": True}]
    assert sync.anonymous_get(URL) == {"ok": True}
    assert 1 <= api.clock.sleeps[0] <= 1.5


def test_retry_after_http_date(api: FakeApify) -> None:
    date = format_datetime(datetime.now(UTC) + timedelta(seconds=20), usegmt=True)
    api.events = [http_error(503, {"Retry-After": date}), {"ok": True}]
    assert sync.anonymous_get(URL) == {"ok": True}
    assert 15 <= api.clock.sleeps[0] <= 20


def test_rate_limit_carries_to_later_requests_per_credential_mode(api: FakeApify) -> None:
    api.events = [http_error(429, {"Retry-After": "10"}) for _ in range(sync.HTTP_ATTEMPTS)]
    with pytest.raises(urllib.error.HTTPError):
        sync.anonymous_get(URL)
    assert len(api.clock.sleeps) == 3

    # A separate credential mode is not blocked by the anonymous cooldown.
    api.events = [{"ok": "keyed"}, {"ok": "anonymous"}]
    keyed = urllib.request.Request(URL, headers={"Authorization": "Bearer test"})  # noqa: S310
    assert sync.fetch_apify_json(keyed) == {"ok": "keyed"}
    assert len(api.clock.sleeps) == 3
    assert sync.anonymous_get(URL) == {"ok": "anonymous"}
    assert api.clock.sleeps[-1] == 10


def test_build_catalog_retries_and_keeps_its_request_headers(api: FakeApify, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APIFY_TOKEN", "test-token")
    api.events = [http_error(502), {"isPublic": True}]
    assert build.get(URL) == {"isPublic": True}
    assert len(api.requests) == 2
    assert all(req.get_header("Authorization") == "Bearer test-token" for req in api.requests)


def test_live_store_retries_same_page(api: FakeApify) -> None:
    store = {"items": [{"name": "reference-checker", "username": sync.OWNER}], "total": 1}
    api.events = [http_error(502), store]
    assert sync.live_store() == {"reference-checker"}
    assert [req.full_url for req in api.requests] == [api.requests[0].full_url] * 2


def test_report_recovers_and_persistent_outage_still_fails(
    api: FakeApify, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = sync.load(sync.ROOT)
    monkeypatch.setattr(sync, "baseline_from_git", lambda root, ref, days: (data, "baseline"))

    entries = [(sync.slug_of(t), sync.is_public(t)) for t in data["tools"]]
    entries += [(x["slug"], x["visibility"] == "public") for x in data.get("additionalPublicActors", [])]

    def fake_open(req: Any, timeout: float) -> Response:
        calls.append(req.full_url)
        if mode == "down":
            raise http_error(502)
        if len(calls) == 1:
            raise http_error(502)
        if req.full_url.startswith(f"{sync.API}store?"):
            items = [{"name": slug, "username": sync.OWNER} for slug, public in entries if public]
            return Response({"data": {"items": items, "total": len(items)}})
        slug = req.full_url.split("~", 1)[1]
        if not dict(entries)[slug]:
            raise http_error(404)
        return Response({"data": {"isPublic": True}})

    # Serial execution makes the injected first failure deterministic.
    monkeypatch.setattr(sync, "live_visibility", lambda d: {slug: sync.live_public(slug) for slug, _ in entries})
    monkeypatch.setattr(sync.urllib.request, "urlopen", fake_open)
    calls: list[str] = []
    mode = "recover"
    out = tmp_path / "recovered"
    args = ["--report-only", "--live-diff", "--fail-on-drift", "--report-dir"]
    assert sync.main([*args, str(out)]) == 0
    assert (out / "catalog-report.json").is_file()
    assert (out / "catalog-report.md").is_file()
    assert (out / "mini-money-sync.json").is_file()
    report = json.loads((out / "catalog-report.json").read_text())
    assert report["drift"] is False

    mode = "down"
    failed = tmp_path / "failed"
    assert sync.main([*args, str(failed)]) == 1
    assert not failed.exists()
