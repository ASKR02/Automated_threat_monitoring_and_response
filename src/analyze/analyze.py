"""Threat detection rules for vulnerabilities and Suricata events."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(slots=True)
class ThreatFinding:
    """Unified threat finding model used by reports and visualization."""

    source: str
    threat_type: str
    object_id: str
    severity: str
    score: float
    action: str
    details: str

    def to_record(self) -> dict[str, Any]:
        """Convert finding into report-friendly dictionary."""
        record = asdict(self)
        record["object"] = record.pop("object_id")
        return record


def analyze_vulnerabilities(
    vulnerabilities: list[dict[str, Any]],
    cvss_threshold: float = 7.0,
) -> list[ThreatFinding]:
    """Detect high-risk vulnerabilities based on score and severity fields."""
    findings: list[ThreatFinding] = []

    for vuln in vulnerabilities:
        score = _to_float(vuln.get("score"), default=0.0)
        severity = str(vuln.get("severity", "unknown")).lower()
        is_high_risk = score >= cvss_threshold or severity in {"high", "critical"}

        if not is_high_risk:
            continue

        vuln_id = str(vuln.get("id", "UNKNOWN-ID"))
        title = str(vuln.get("title", "No title"))
        findings.append(
            ThreatFinding(
                source="vulners",
                threat_type="high_risk_vulnerability",
                object_id=vuln_id,
                severity="high" if score < 9.0 else "critical",
                score=score,
                action="alert_high_vulnerability",
                details=f"{title} (CVSS {score:.1f})",
            )
        )

    return findings


def analyze_suricata_events(
    events: list[dict[str, Any]],
    ip_frequency_threshold: int = 3,
    alert_frequency_threshold: int = 2,
) -> list[ThreatFinding]:
    """Detect suspicious IP and repeated alert patterns from Suricata events."""
    findings: list[ThreatFinding] = []
    ip_counter: Counter[str] = Counter()
    alert_counter: Counter[str] = Counter()

    for event in events:
        src_ip = str(event.get("src_ip", "")).strip()
        if src_ip:
            ip_counter[src_ip] += 1

        alert = event.get("alert")
        if isinstance(alert, dict):
            signature = str(alert.get("signature", "")).strip()
            if signature:
                alert_counter[signature] += 1

    for ip, count in ip_counter.items():
        if count < ip_frequency_threshold:
            continue
        findings.append(
            ThreatFinding(
                source="suricata",
                threat_type="suspicious_ip_activity",
                object_id=ip,
                severity="medium" if count < ip_frequency_threshold + 2 else "high",
                score=float(count),
                action="simulate_block_ip",
                details=f"Source IP seen {count} times in log window",
            )
        )

    for signature, count in alert_counter.items():
        if count < alert_frequency_threshold:
            continue
        findings.append(
            ThreatFinding(
                source="suricata",
                threat_type="repeated_alert_signature",
                object_id=signature,
                severity="medium" if count < alert_frequency_threshold + 2 else "high",
                score=float(count),
                action="notify_repeated_alert",
                details=f"Alert signature repeated {count} times",
            )
        )

    return findings


def analyze_threats(
    vulnerabilities: list[dict[str, Any]],
    suricata_events: list[dict[str, Any]],
    cvss_threshold: float = 7.0,
    ip_frequency_threshold: int = 3,
    alert_frequency_threshold: int = 2,
) -> list[ThreatFinding]:
    """Run all configured detection rules and return combined findings."""
    findings = analyze_vulnerabilities(
        vulnerabilities=vulnerabilities,
        cvss_threshold=cvss_threshold,
    )
    findings.extend(
        analyze_suricata_events(
            events=suricata_events,
            ip_frequency_threshold=ip_frequency_threshold,
            alert_frequency_threshold=alert_frequency_threshold,
        )
    )
    return findings


def _to_float(value: Any, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default

