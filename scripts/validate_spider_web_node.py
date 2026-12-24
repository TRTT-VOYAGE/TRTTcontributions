"""Validate TRTTcontributions Spider Web node metadata without third-party dependencies."""
from __future__ import annotations

import json
import re
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / ".github" / "TRTT-SPIDER-WEB-NODE.yml"
EXPECTED = {
    ("", "schema_version"): "1.0.0",
    ("", "node_id"): "TRTT-VOYAGE/TRTTcontributions",
    ("", "visibility"): "public",
    ("spider_web", "role"): "repository-spoke",
    ("spider_web", "node_manifest_status"): "PRESENT_ON_MAIN",
    ("spider_web", "technical_edge_status"): "NOT_RUNTIME_TESTED",
    ("validation", "workflow_status"): "CONFIGURED_RESULTS_TRACKED_PER_COMMIT",
    ("validation", "integration_status"): (
        "PUBLIC_NAVIGATION_ONLY; RUNTIME_API_DATABASE_AND_DEPLOYMENT_LINKS_NOT_VERIFIED"
    ),
}


def scalar(text: str, section: str, key: str) -> str | None:
    if section:
        header = re.search(rf"^{re.escape(section)}:\s*$", text, re.MULTILINE)
        if not header:
            return None
        tail = text[header.end():]
        match = re.search(rf"^  {re.escape(key)}:\s*(.*?)\s*$", tail, re.MULTILINE)
    else:
        match = re.search(rf"^{re.escape(key)}:\s*(.*?)\s*$", text, re.MULTILINE)
    if not match:
        return None
    raw = match.group(1)
    if raw.startswith('"'):
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            return None
        return value if isinstance(value, str) else None
    return raw


def validate_text(text: str) -> list[str]:
    errors: list[str] = []
    for (section, key), expected in EXPECTED.items():
        actual = scalar(text, section, key)
        if actual != expected:
            name = f"{section}.{key}" if section else key
            errors.append(f"{name}: expected {expected!r}")
    for key in (
        "append_only",
        "deletion_zero",
        "owner_review_required",
        "no_credential_exchange",
        "no_runtime_activation",
        "preserve_repository_ownership_and_release_process",
    ):
        if scalar(text, "operating_contract", key) != "true":
            errors.append(f"operating_contract.{key}: expected true")
    if not scalar(text, "validation", "metadata_source"):
        errors.append("validation.metadata_source: required")
    return errors


def main() -> int:
    try:
        text = MANIFEST.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"FAIL: cannot read node manifest: {exc}")
        return 1
    errors = validate_text(text)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: TRTTcontributions Spider Web node manifest checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
