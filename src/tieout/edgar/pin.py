"""Rate-limited, SEC-compliant immutable EDGAR accession pinner.

Fetches primary SEC EDGAR HTML/iXBRL documents with a mandatory ``User-Agent``
loaded from ``.env`` (per SEC fair-access policy) and writes immutable raw bytes
plus SHA-256 ``PinnedFiling`` JSON manifests under ``data/cache/``. Optionally
pins XBRL companion linkbases (``.xsd``, ``_pre.xml``, ``_lab.xml``, ``_cal.xml``,
``_def.xml``, ``_htm.xml``, ``MetaLinks.json``, ``FilingSummary.xml``) and the
accession exhibit index so Track A (``edgartools``) and ``NotReadManifest`` run
100% offline from immutable cached files.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
from collections.abc import Callable
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Self

import httpx
from dotenv import load_dotenv

from tieout.schemas import PinnedFiling

SEC_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
SEC_ARCHIVES_DIR_URL = "https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession_nodash}"
SEC_ARCHIVES_DOC_URL = (
    "https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession_nodash}/{primary_doc}"
)
_PLACEHOLDER_MARKERS = ("your-email@example.com", "example.com", "changeme")
_XBRL_COMPANION_SUFFIXES = (
    ".xsd",
    "_pre.xml",
    "_lab.xml",
    "_cal.xml",
    "_def.xml",
    "_htm.xml",
)
_XBRL_COMPANION_EXACT = {"metalinks.json", "filingsummary.xml"}
_EXHIBIT_4_10_RE = re.compile(r"(?:^|[^a-z0-9])ex(?:hibit)?[-_.]?(4|10)(?:[-_.]\d+[a-z]?)?", re.IGNORECASE)


class EdgarPinError(RuntimeError):
    """Raised when SEC EDGAR pinning fails or violates immutability/policy checks."""


def normalize_cik(cik: str | int) -> str:
    """Normalize a CIK into a 10-digit zero-padded string."""
    digits = str(cik).strip().lstrip("0") or "0"
    if not digits.isdigit() or len(digits) > 10:
        raise ValueError(f"Invalid CIK: {cik!r}")
    return digits.zfill(10)


def load_sealed_reserve_ciks(
    reserve_split_path: Path = Path("data/splits/reserve_v2_30.json"),
) -> frozenset[str]:
    """Load CIKs from the active sealed reserve split to prevent accidental peeking."""
    if not reserve_split_path.exists():
        return frozenset()
    data = json.loads(reserve_split_path.read_text(encoding="utf-8"))
    if data.get("status", "").startswith("SEALED"):
        return frozenset(normalize_cik(item["cik"]) for item in data.get("issuers", []))
    return frozenset()


def load_sec_user_agent(env_path: Path | None = None) -> str:
    """Load and validate ``SEC_USER_AGENT`` from environment or ``.env``."""
    load_dotenv(dotenv_path=env_path, override=False)
    ua = os.getenv("SEC_USER_AGENT", "").strip()
    if not ua:
        raise EdgarPinError(
            "SEC_USER_AGENT is not set. Set SEC_USER_AGENT='AppName contact@domain' in .env "
            "(see .env.example and https://www.sec.gov/os/accessing-edgar-data)."
        )
    if "@" not in ua or any(marker in ua.lower() for marker in _PLACEHOLDER_MARKERS):
        raise EdgarPinError(
            f"SEC_USER_AGENT ({ua!r}) must include a real contact email per SEC EDGAR policy."
        )
    return ua


class RateLimiter:
    """Thread-safe minimum-interval rate limiter (default 8 req/s < SEC 10 req/s cap)."""

    def __init__(
        self,
        max_requests_per_second: float = 8.0,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        if max_requests_per_second <= 0 or max_requests_per_second > 10.0:
            raise ValueError("max_requests_per_second must be in (0, 10.0] per SEC fair-access cap")
        self._min_interval = 1.0 / max_requests_per_second
        self._clock = clock
        self._sleeper = sleeper
        self._lock = threading.Lock()
        self._last_request_ts: float | None = None

    def acquire(self) -> None:
        with self._lock:
            now = self._clock()
            if self._last_request_ts is not None:
                elapsed = now - self._last_request_ts
                remaining = self._min_interval - elapsed
                if remaining > 0:
                    self._sleeper(remaining)
                    now = self._clock()
            self._last_request_ts = now


class EdgarPinner:
    """Pins immutable SEC EDGAR primary filings into a SHA-256-verified local cache."""

    def __init__(
        self,
        cache_dir: Path = Path("data/cache"),
        *,
        user_agent: str | None = None,
        max_requests_per_second: float = 8.0,
        client: httpx.Client | None = None,
        rate_limiter: RateLimiter | None = None,
        blocked_ciks: frozenset[str] | None = None,
        allow_reserve: bool = False,
    ) -> None:
        self.cache_dir = Path(cache_dir)
        self.user_agent = user_agent if user_agent is not None else load_sec_user_agent()
        if not self.user_agent.strip() or "@" not in self.user_agent:
            raise EdgarPinError("A valid SEC User-Agent containing contact email is required.")
        self._rate_limiter = rate_limiter or RateLimiter(max_requests_per_second)
        self._owns_client = client is None
        if blocked_ciks is not None:
            self._blocked_ciks = blocked_ciks
        elif allow_reserve:
            self._blocked_ciks = frozenset()
        else:
            self._blocked_ciks = load_sealed_reserve_ciks()
        self._client = client or httpx.Client(
            headers={
                "User-Agent": self.user_agent,
                "Accept-Encoding": "gzip, deflate",
            },
            timeout=60.0,
            follow_redirects=True,
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _assert_not_sealed(self, cik_padded: str) -> None:
        if cik_padded in self._blocked_ciks:
            raise EdgarPinError(
                f"REFUSED: CIK {cik_padded} belongs to sealed reserve_v2_30.json. "
                "Do not pin or inspect reserve issuers before m1-freeze-v2."
            )

    def _get(self, url: str) -> httpx.Response:
        self._rate_limiter.acquire()
        resp = self._client.get(url, headers={"User-Agent": self.user_agent})
        if resp.status_code != 200:
            raise EdgarPinError(f"SEC EDGAR GET {url} failed with HTTP {resp.status_code}")
        return resp

    def fetch_latest_10k_metadata(self, cik: str | int) -> dict[str, str | None]:
        """Query SEC submissions JSON for an issuer's latest primary 10-K filing metadata."""
        cik_padded = normalize_cik(cik)
        self._assert_not_sealed(cik_padded)
        url = SEC_SUBMISSIONS_URL.format(cik=cik_padded)
        payload = self._get(url).json()
        recent = payload.get("filings", {}).get("recent", {})
        forms: list[str] = recent.get("form", [])
        accessions: list[str] = recent.get("accessionNumber", [])
        filing_dates: list[str] = recent.get("filingDate", [])
        report_dates: list[str] = recent.get("reportDate", [])
        primary_docs: list[str] = recent.get("primaryDocument", [])

        for idx, form in enumerate(forms):
            if form == "10-K":
                return {
                    "cik": cik_padded,
                    "accession_number": accessions[idx],
                    "form_type": form,
                    "filing_date": filing_dates[idx],
                    "period_end": report_dates[idx] or None,
                    "primary_document": primary_docs[idx],
                }
        raise EdgarPinError(f"No primary 10-K found in recent SEC submissions for CIK {cik_padded}")

    def pin_accession(
        self,
        *,
        cik: str | int,
        accession_number: str,
        primary_document: str,
        form_type: str = "10-K",
        filing_date: date | str,
        period_end: date | str | None = None,
        filing_id: str | None = None,
        include_xbrl_companions: bool = False,
    ) -> PinnedFiling:
        """Download (or verify cached) primary filing bytes and write an immutable manifest."""
        cik_padded = normalize_cik(cik)
        self._assert_not_sealed(cik_padded)
        cik_int = str(int(cik_padded))
        accession_nodash = accession_number.replace("-", "")
        target_dir = self.cache_dir / cik_padded / accession_nodash
        raw_path = target_dir / primary_document
        manifest_path = target_dir / "manifest.json"

        pinned: PinnedFiling | None = None
        if manifest_path.exists() and raw_path.exists():
            pinned = PinnedFiling.model_validate_json(manifest_path.read_text(encoding="utf-8"))
            actual_bytes = raw_path.read_bytes()
            actual_hash = hashlib.sha256(actual_bytes).hexdigest()
            if actual_hash != pinned.sha256 or len(actual_bytes) != pinned.byte_length:
                raise EdgarPinError(
                    f"Cached filing integrity check failed for {raw_path}: "
                    f"expected sha256={pinned.sha256}, got {actual_hash}"
                )

        if pinned is None:
            source_url = SEC_ARCHIVES_DOC_URL.format(
                cik_int=cik_int,
                accession_nodash=accession_nodash,
                primary_doc=primary_document,
            )
            raw_bytes = self._get(source_url).content
            if not raw_bytes:
                raise EdgarPinError(f"Empty response body from {source_url}")

            digest = hashlib.sha256(raw_bytes).hexdigest()
            f_date = date.fromisoformat(filing_date) if isinstance(filing_date, str) else filing_date
            p_end = (
                date.fromisoformat(period_end)
                if isinstance(period_end, str) and period_end
                else (period_end if isinstance(period_end, date) else None)
            )
            resolved_filing_id = filing_id or f"{form_type}_{cik_padded}_{accession_nodash}"

            target_dir.mkdir(parents=True, exist_ok=True)
            tmp_raw = raw_path.with_suffix(raw_path.suffix + ".tmp")
            tmp_raw.write_bytes(raw_bytes)
            tmp_raw.replace(raw_path)

            pinned = PinnedFiling(
                filing_id=resolved_filing_id,
                cik=cik_padded,
                accession_number=accession_number,
                form_type=form_type,
                filing_date=f_date,
                period_end=p_end,
                primary_document=primary_document,
                source_url=source_url,
                sha256=digest,
                byte_length=len(raw_bytes),
                local_path=raw_path.as_posix(),
                pinned_at=datetime.now(UTC),
            )
            tmp_manifest = manifest_path.with_suffix(".json.tmp")
            tmp_manifest.write_text(pinned.model_dump_json(indent=2), encoding="utf-8")
            tmp_manifest.replace(manifest_path)

        if include_xbrl_companions:
            self._pin_xbrl_companions(
                cik_int=cik_int,
                accession_nodash=accession_nodash,
                target_dir=target_dir,
                primary_document=primary_document,
            )

        return pinned

    def _pin_xbrl_companions(
        self,
        *,
        cik_int: str,
        accession_nodash: str,
        target_dir: Path,
        primary_document: str,
    ) -> None:
        """Cache accession index.json, XBRL linkbases, and excluded exhibit metadata."""
        companions_manifest = target_dir / "companions.json"
        if companions_manifest.exists():
            return

        dir_url = SEC_ARCHIVES_DIR_URL.format(cik_int=cik_int, accession_nodash=accession_nodash)
        index_payload = self._get(f"{dir_url}/index.json").json()
        items = index_payload.get("directory", {}).get("item", [])

        xbrl_dir = target_dir / "xbrl"
        xbrl_dir.mkdir(parents=True, exist_ok=True)

        pinned_companions: dict[str, str] = {}
        excluded_exhibits: list[dict[str, str]] = []

        for item in items:
            name = str(item.get("name", ""))
            lower = name.lower()
            if not name or name == primary_document:
                continue

            is_xbrl_file = lower in _XBRL_COMPANION_EXACT or any(
                lower.endswith(sfx) for sfx in _XBRL_COMPANION_SUFFIXES
            )
            if is_xbrl_file:
                dest = xbrl_dir / name
                if not dest.exists():
                    content = self._get(f"{dir_url}/{name}").content
                    tmp = dest.with_suffix(dest.suffix + ".tmp")
                    tmp.write_bytes(content)
                    tmp.replace(dest)
                pinned_companions[name] = hashlib.sha256(dest.read_bytes()).hexdigest()
            elif lower.endswith((".htm", ".html", ".pdf", ".txt")) and _EXHIBIT_4_10_RE.search(lower):
                excluded_exhibits.append(
                    {
                        "filename": name,
                        "url": f"{dir_url}/{name}",
                        "size": str(item.get("size", "")),
                    }
                )

        summary = {
            "xbrl_dir": xbrl_dir.as_posix(),
            "companions": pinned_companions,
            "excluded_exhibits": excluded_exhibits,
        }
        tmp_comp = companions_manifest.with_suffix(".json.tmp")
        tmp_comp.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        tmp_comp.replace(companions_manifest)

    def pin_latest_10k(
        self,
        cik: str | int,
        *,
        filing_id: str | None = None,
        include_xbrl_companions: bool = True,
    ) -> PinnedFiling:
        """Resolve and pin an issuer's latest primary 10-K filing."""
        meta = self.fetch_latest_10k_metadata(cik)
        assert meta["cik"] is not None
        assert meta["accession_number"] is not None
        assert meta["primary_document"] is not None
        assert meta["filing_date"] is not None
        return self.pin_accession(
            cik=meta["cik"],
            accession_number=meta["accession_number"],
            primary_document=meta["primary_document"],
            form_type=meta["form_type"] or "10-K",
            filing_date=meta["filing_date"],
            period_end=meta["period_end"],
            filing_id=filing_id,
            include_xbrl_companions=include_xbrl_companions,
        )
