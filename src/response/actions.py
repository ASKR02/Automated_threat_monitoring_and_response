"""Response simulation actions for detected threats."""

from __future__ import annotations

from .typing import FindingLike


def simulate_responses(findings: list[FindingLike]) -> None:
    """Print simulated security actions for each finding."""
    if not findings:
        print("[INFO] No threats detected. No response actions required.")
        return

    for finding in findings:
        if finding.action == "alert_high_vulnerability":
            print(
                "[ALERT] High-risk vulnerability found: "
                f"{finding.object_id} (score={finding.score:.1f})"
            )
        elif finding.action == "simulate_block_ip":
            print(f"[ACTION] Simulated block for IP: {finding.object_id}")
        elif finding.action == "notify_repeated_alert":
            print(
                "[NOTIFY] Simulated notification sent for repeated alert: "
                f"{finding.object_id}"
            )
        else:
            print(
                f"[ACTION] Simulated generic response for {finding.object_id}: "
                f"{finding.action}"
            )

