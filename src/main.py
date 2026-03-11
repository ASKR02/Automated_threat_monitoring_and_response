"""Application entrypoint for automated threat monitoring and response."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from .analyze.analyze import analyze_threats
from .reporting.report import write_reports
from .response.actions import simulate_responses
from .routers.load_api_data import load_vulners_data
from .routers.load_logs import load_suricata_events
from .visualize.visualize import build_threat_chart

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency fallback
    load_dotenv = None


def main() -> int:
    """Run the full monitoring, analysis, response, and reporting pipeline."""
    project_root = Path(os.getcwd())#_resolve_runtime_root()
    print(project_root)
    _load_environment(project_root / ".env")

    data_dir = project_root / "data"
    output_dir = project_root / "output"

    suricata_log_path = _resolve_path(
        os.getenv("SURICATA_LOG_PATH"),
        data_dir / "suricata_eve_sample.json",
        project_root,
    )
    vulners_sample_path = _resolve_path(
        os.getenv("VULNERS_SAMPLE_PATH"),
        data_dir / "sample_vulners_response.json",
        project_root,
    )

    cvss_threshold = _env_float("CVSS_THRESHOLD", 7.0)
    ip_frequency_threshold = _env_int("IP_FREQUENCY_THRESHOLD", 3)
    alert_frequency_threshold = _env_int("ALERT_FREQUENCY_THRESHOLD", 2)
    vulners_limit = _env_int("VULNERS_LIMIT", 30)
    vulners_query = os.getenv("VULNERS_QUERY", "type:cve")

    print("[INFO] Loading Suricata events...")
    suricata_events = load_suricata_events(suricata_log_path)
    print(f"[INFO] Loaded {len(suricata_events)} Suricata events.")

    print("[INFO] Loading Vulners vulnerability data...")
    vulners_api_key = (
        os.getenv("VULNERS_API_KEY")
        or os.getenv("API_KEY_VULNERS")
        or os.getenv("VULNERS_KEY")
    )

    vulnerabilities, vulners_source = load_vulners_data(
        api_key=vulners_api_key,
        sample_path=vulners_sample_path,
        query=vulners_query,
        limit=vulners_limit,
    )
    print(
        f"[INFO] Loaded {len(vulnerabilities)} vulnerability records "
        f"from {vulners_source}."
    )

    findings = analyze_threats(
        vulnerabilities=vulnerabilities,
        suricata_events=suricata_events,
        cvss_threshold=cvss_threshold,
        ip_frequency_threshold=ip_frequency_threshold,
        alert_frequency_threshold=alert_frequency_threshold,
    )
    print(f"[INFO] Detected {len(findings)} potential threats.")

    simulate_responses(findings)

    csv_path, json_path = write_reports(findings=findings, output_dir=output_dir)
    chart_path = build_threat_chart(findings=findings, output_path=output_dir / "threats_chart.png")

    print("[INFO] Artifacts generated successfully:")
    print(f"  - CSV report: {csv_path}")
    print(f"  - JSON report: {json_path}")
    print(f"  - PNG chart: {chart_path}")
    return 0


def _load_environment(env_path: Path) -> None:
    """Load environment variables from .env when present."""
    if load_dotenv is not None:
        load_dotenv(dotenv_path=env_path, override=False)
        return

    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", maxsplit=1)
        os.environ.setdefault(key.strip(), value.strip())


def _resolve_path(raw_value: str | None, default_path: Path, project_root: Path) -> Path:
    if not raw_value:
        return default_path
    candidate = Path(raw_value)
    if candidate.is_absolute():
        return candidate
    return project_root / candidate


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except ValueError:
        return default


def _resolve_runtime_root() -> Path:
    """
    Resolve project root for both normal Python and Nuitka onefile execution.

    In onefile mode, __file__ points to a temporary extraction directory.
    We must use executable location (sys.argv[0]) to get persistent /app paths.
    """
    if getattr(sys, "frozen", False):
        return Path(sys.argv[0]).resolve().parent
    return Path(__file__).resolve().parent.parent


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except ValueError:
        return default


if __name__ == "__main__":
    raise SystemExit(main())
