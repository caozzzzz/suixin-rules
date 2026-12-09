#!/usr/bin/env python3
"""Convert the portable part of this repository's Surge lists to sing-box source rule-sets."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "rules"
TARGET = ROOT / "sing-box" / "rules"

SUPPORTED = {
    "DOMAIN": "domain",
    "DOMAIN-SUFFIX": "domain_suffix",
    "DOMAIN-KEYWORD": "domain_keyword",
    "IP-CIDR": "ip_cidr",
    "IP-CIDR6": "ip_cidr",
}


def convert(path: Path) -> tuple[dict, dict[str, int]]:
    values: dict[str, list[str]] = {key: [] for key in SUPPORTED.values()}
    skipped: dict[str, int] = {}
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [part.strip() for part in line.split(",", 2)]
        kind = parts[0].upper()
        if kind not in SUPPORTED or len(parts) < 2 or not parts[1]:
            skipped[kind] = skipped.get(kind, 0) + 1
            continue
        value = parts[1]
        if value not in values[SUPPORTED[kind]]:
            values[SUPPORTED[kind]].append(value)
    rule = {key: value for key, value in values.items() if value}
    return {"version": 3, "rules": [rule] if rule else []}, skipped


def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    report: dict[str, dict[str, int]] = {}
    for source in sorted(SOURCE.glob("*.list")):
        result, skipped = convert(source)
        (TARGET / f"{source.stem}.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        report[source.name] = skipped
    (TARGET / "conversion-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
