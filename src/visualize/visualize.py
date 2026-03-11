"""Build a threat overview chart as PNG."""

from __future__ import annotations

import base64
from collections import Counter
from pathlib import Path
from typing import Any

try:
    import matplotlib.pyplot as plt
except ImportError:  # pragma: no cover - optional dependency fallback
    plt = None


def build_threat_chart(findings: list[Any], output_path: Path) -> Path:
    """Generate and save a chart for threat categories and top objects."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if plt is None:
        _write_placeholder_png(output_path)
        print(
            "[WARN] matplotlib is not installed. "
            "Saved placeholder threats_chart.png instead."
        )
        return output_path

    category_counts = Counter(finding.threat_type for finding in findings)
    top_object_counts = Counter(finding.object_id for finding in findings).most_common(5)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle("Threat Monitoring Overview", fontsize=14)

    if category_counts:
        axes[0].bar(category_counts.keys(), category_counts.values(), color="#D9534F")
        axes[0].set_title("Threats By Category")
        axes[0].set_ylabel("Count")
        axes[0].tick_params(axis="x", rotation=25)
    else:
        axes[0].text(0.5, 0.5, "No threats detected", ha="center", va="center")
        axes[0].set_axis_off()

    if top_object_counts:
        labels = [item[0] for item in top_object_counts]
        values = [item[1] for item in top_object_counts]
        axes[1].bar(labels, values, color="#F0AD4E")
        axes[1].set_title("Top Threat Objects")
        axes[1].set_ylabel("Occurrences")
        axes[1].tick_params(axis="x", rotation=25)
    else:
        axes[1].text(0.5, 0.5, "No objects to display", ha="center", va="center")
        axes[1].set_axis_off()

    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return output_path


def _write_placeholder_png(output_path: Path) -> None:
    """Write a tiny valid PNG as fallback when matplotlib is unavailable."""
    tiny_png_base64 = (
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMA"
        "AWgmWQ0AAAAASUVORK5CYII="
    )
    output_path.write_bytes(base64.b64decode(tiny_png_base64))

