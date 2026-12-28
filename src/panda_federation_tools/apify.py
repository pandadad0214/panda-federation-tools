"""Minimal async client for Apify's run-sync-get-dataset-items endpoint."""

from __future__ import annotations

import asyncio
import random
import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any

import httpx2 as httpx

from panda_federation_tools import __version__

# Only retry when we know no Actor run was started, so a retry can never double-charge:
# 429 (request rejected by the rate limiter) and connection failures (request never sent).
RETRY_STATUSES = {429}
MAX_ATTEMPTS = 2
MAX_RETRY_AFTER_SECS = 30.0
_RNG = random.SystemRandom()
_TOKEN_RE = re.compile(r"apify_api_[A-Za-z0-9]+")


class ApifyError(Exception):
    """An error safe to show to the user or agent (contains no secrets)."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "apify_error",
        status_code: int | None = None,
        retryable: bool = False,
        retry_after_seconds: float | None = None,
        actor: str | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code
        self.retryable = retryable
        self.retry_after_seconds = retry_after_seconds
        self.actor = actor


def redact(text: str, token: str = "") -> str:
    if token:
        text = text.replace(token, "[REDACTED]")
    return _TOKEN_RE.sub("[REDACTED]", text)


def _error_message(resp: httpx.Response) -> str:
    try:
        err = resp.json().get("error") or {}
        return str(err.get("message") or err.get("type") or "")
    except (ValueError, AttributeError):
        return ""


def _parse_retry_after(header_value: str | None) -> float | None:
    if not header_value:
        return None
    raw = header_value.strip()
    if not raw:
        return None
    try:
        secs = float(raw)
    except ValueError:
        try:
            dt = parsedate_to_datetime(raw)
        except (TypeError, ValueError, IndexError):
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        secs = (dt - datetime.now(UTC)).total_seconds()
    if secs < 0:
        return None
    return min(secs, MAX_RETRY_AFTER_SECS)


class ApifyClient:
    def __init__(
        self,
        token: str,
        *,
        api_base: str = "https://api.apify.com",
        transport: httpx.AsyncBaseTransport | None = None,
        retry_delay: float = 1.0,
    ) -> None:
        self._token = token
        self._api_base = api_base.rstrip("/")
        self._transport = transport
        self._retry_delay = retry_delay

    def __repr__(self) -> str:  # never show the token
        return f"ApifyClient(api_base={self._api_base!r})"

    def _retry_wait_secs(self, attempt: int, retry_after: str | None = None) -> float:
        if self._retry_delay <= 0:
            return 0.0
        parsed = _parse_retry_after(retry_after)
        base = parsed if parsed is not None else self._retry_delay * attempt
        jitter = _RNG.uniform(0.75, 1.25)
        return min(base * jitter, MAX_RETRY_AFTER_SECS)

    async def run_actor(
        self, actor: str, run_input: dict[str, Any], *, timeout_secs: int, max_items: int, max_charge_usd: float
    ) -> list[dict[str, Any]]:
        if not self._token:
            raise ApifyError(
                "APIFY_TOKEN is not set. Add your Apify API token (https://console.apify.com/settings/integrations) "
                "to this MCP server's environment and restart it.",
                code="missing_token",
                actor=actor,
            )
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_-]*", actor):
            raise ApifyError(f"Invalid Actor id: {actor!r}", code="invalid_actor", actor=actor)
        url = f"{self._api_base}/v2/acts/{actor.replace('/', '~')}/run-sync-get-dataset-items"
        params: dict[str, str | int | float] = {
            "timeout": timeout_secs,
            "maxItems": max_items,
            "limit": max_items,  # dataset items returned to the caller
            "maxTotalChargeUsd": max_charge_usd,
            "format": "json",
            "clean": 1,
        }
        headers = {
            "Authorization": f"Bearer {self._token}",
            "User-Agent": f"panda-federation-tools/{__version__}",
        }
        timeout = httpx.Timeout(timeout_secs + 30, connect=15)
        async with httpx.AsyncClient(transport=self._transport, timeout=timeout) as http:
            for attempt in range(1, MAX_ATTEMPTS + 1):
                try:
                    resp = await http.post(url, params=params, json=run_input, headers=headers)
                except httpx.TimeoutException as exc:
                    if isinstance(exc, httpx.ConnectTimeout) and attempt < MAX_ATTEMPTS:
                        await asyncio.sleep(self._retry_wait_secs(attempt))
                        continue
                    raise ApifyError(
                        f"Timed out after {timeout_secs}s waiting for {actor}. "
                        "Try a smaller input or a larger run_timeout_secs (max 300).",
                        code="timeout",
                        retryable=isinstance(exc, httpx.ConnectTimeout),
                        actor=actor,
                    ) from exc
                except httpx.ConnectError as exc:
                    if attempt < MAX_ATTEMPTS:
                        await asyncio.sleep(self._retry_wait_secs(attempt))
                        continue
                    raise ApifyError(
                        f"Could not connect to Apify: {redact(type(exc).__name__, self._token)}",
                        code="connect_error",
                        retryable=True,
                        actor=actor,
                    ) from exc
                except httpx.HTTPError as exc:
                    # The request may have reached Apify and started a run; do not retry (no double charge).
                    raise ApifyError(
                        f"Network error calling Apify ({redact(type(exc).__name__, self._token)}). "
                        "Check your Apify Console before retrying: the run may have started.",
                        code="network_error",
                        retryable=False,
                        actor=actor,
                    ) from exc
                if resp.status_code in RETRY_STATUSES and attempt < MAX_ATTEMPTS:
                    await asyncio.sleep(self._retry_wait_secs(attempt, resp.headers.get("retry-after")))
                    continue
                return self._handle(resp, actor, timeout_secs)
        raise ApifyError("Apify request failed.", code="apify_error", actor=actor)  # pragma: no cover

    def _handle(self, resp: httpx.Response, actor: str, timeout_secs: int) -> list[dict[str, Any]]:
        status = resp.status_code
        detail = redact(_error_message(resp), self._token)
        if 200 <= status < 300:
            try:
                data = resp.json()
            except ValueError as exc:
                raise ApifyError(
                    "Apify returned a response that is not JSON.",
                    code="invalid_response",
                    status_code=status,
                    actor=actor,
                ) from exc
            if not isinstance(data, list):
                raise ApifyError(
                    "Apify returned an unexpected response shape.",
                    code="invalid_response",
                    status_code=status,
                    actor=actor,
                )
            return [d if isinstance(d, dict) else {"value": d} for d in data]
        if status == 400:
            raise ApifyError(
                f"{actor} rejected the input: {detail or 'invalid input'}",
                code="invalid_input",
                status_code=status,
                actor=actor,
            )
        if status in (401, 403):
            raise ApifyError(
                "Apify rejected the token (check APIFY_TOKEN and its permissions).",
                code="unauthorized",
                status_code=status,
                actor=actor,
            )
        if status == 402:
            raise ApifyError(
                "Your Apify account is out of credit or over its usage limit.",
                code="payment_required",
                status_code=status,
                actor=actor,
            )
        if status == 404:
            raise ApifyError(
                f"Actor {actor} was not found on Apify.",
                code="not_found",
                status_code=status,
                actor=actor,
            )
        if status == 408:
            raise ApifyError(
                f"{actor} did not finish within {timeout_secs}s and was stopped. Narrow the input or raise "
                "run_timeout_secs (max 300). Results found before the stop are in the run's dataset "
                "in your Apify Console.",
                code="run_timeout",
                status_code=status,
                actor=actor,
            )
        if status == 429:
            retry_after = _parse_retry_after(resp.headers.get("retry-after"))
            hint = (
                f" Retry after {round(retry_after)}s."
                if retry_after is not None
                else " Wait a moment and try again."
            )
            raise ApifyError(
                f"Apify rate limit reached.{hint}",
                code="rate_limited",
                status_code=status,
                retryable=True,
                retry_after_seconds=retry_after,
                actor=actor,
            )
        raise ApifyError(
            f"Apify error {status}: {detail or 'unexpected error'}",
            code="upstream_error",
            status_code=status,
            retryable=status >= 500,
            actor=actor,
        )
