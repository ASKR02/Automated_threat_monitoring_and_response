"""Load and normalize vulnerability data from Vulners."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Пробуем импортировать requests
try:
    import requests
except ImportError:  # pragma: no cover - optional dependency fallback
    requests = None

# Задаем переменную с эндпоинтом
VULNERS_SEARCH_ENDPOINT = "https://vulners.com/api/v3/search/lucene/"


# Функция, которая обращается с определенным запросом к vulner, получает данные в определенном формате и преобразует их, выделяя
# нужные поля
def load_vulners_data(
    api_key: str | None,
    sample_path: Path,
    query: str = "type:cve",
    limit: int = 30,
) -> tuple[list[dict[str, Any]], str]:
    """
    Load vulnerabilities from Vulners API.

    If API key is missing or request fails, fallback to local sample data.
    Returns a tuple: (normalized_records, source_label).
    """
    if not api_key:
        print("[WARN] VULNERS_API_KEY is missing. Using sample Vulners data.")
        return _load_vulners_sample(sample_path), "vulners_sample"

    if requests is None:
        print("[WARN] requests is not installed. Using sample Vulners data.")
        return _load_vulners_sample(sample_path), "vulners_sample"

    headers = {"Accept": "application/json", "X-Api-Key": api_key}
    payload = {"query": query, "size": limit}

    try:
        response = requests.post(
            VULNERS_SEARCH_ENDPOINT,
            headers=headers,
            json=payload,
            timeout=20,
        )
        response.raise_for_status()
        raw_payload = response.json()
        records = _extract_vulnerabilities(raw_payload)
        if records:
            return records, "vulners_api"
        print("[WARN] Vulners API response had no usable records. Using sample data.")
    except (requests.RequestException, ValueError) as exc:
        print(f"[WARN] Vulners API request failed ({exc}). Using sample data.")

    return _load_vulners_sample(sample_path), "vulners_sample"


def _load_vulners_sample(sample_path: Path) -> list[dict[str, Any]]:
    """Load fallback vulnerability data from local JSON file."""
    if not sample_path.exists():
        print(f"[WARN] Vulners sample file not found: {sample_path}")
        return []

    try:
        payload = json.loads(sample_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"[WARN] Failed to parse Vulners sample file ({exc}).")
        return []

    return _extract_vulnerabilities(payload)


def _extract_vulnerabilities(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract a normalized vulnerability list from different payload shapes."""
    candidates = []
    data = payload.get("data", {}) if isinstance(payload, dict) else {}

    if isinstance(data.get("search"), list):
        candidates = data["search"]
    elif isinstance(data.get("documents"), list):
        candidates = data["documents"]
    elif isinstance(payload.get("search"), list):
        candidates = payload["search"]

    normalized: list[dict[str, Any]] = []
    for item in candidates:
        if not isinstance(item, dict):
            continue

        source = item.get("_source", item)
        if not isinstance(source, dict):
            continue

        vuln_id = (
            source.get("id")
            or source.get("cve")
            or source.get("cve_id")
            or source.get("bulletinId")
            or "UNKNOWN-ID"
        )

        title = source.get("title") or source.get("description") or "No title"
        # severity = str(
        #     source.get("severity")
        #     or source.get("cvssSeverity")
        #     or source.get("impact")
        #     or "unknown"
        # ).lower()

        score, severity = _extract_cvss_score(source)

        normalized.append(
            {
                "id": str(vuln_id),
                "title": str(title),
                "score": score,
                "severity": severity,
                "published": source.get("published")
                or source.get("publishedDate")
                or "",
                "href": source.get("href") or "",
            }
        )

    return normalized


def _extract_cvss_score(source: dict[str, Any]) -> tuple[float, str]:
    """Extract a CVSS score from common Vulners fields."""
    cvss = source.get("cvss")

    if isinstance(cvss, dict):
        score_candidate = cvss.get("score")
        if score_candidate is None and isinstance(cvss.get("cvssV3"), dict):
            score_candidate = cvss["cvssV3"].get("baseScore")
        severity = str(cvss.get("severity")).lower()
    else:
        score_candidate = cvss
        severity = cvss

    if score_candidate is None:
        score_candidate = source.get("score") or source.get("cvssScore")

    try:
        return float(score_candidate), severity
    except (TypeError, ValueError):
        return 0.0, ""
