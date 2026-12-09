#!/usr/bin/env python3
"""Download the pinned sing-box rule-set sources into the repository."""
from pathlib import Path
from urllib.request import Request, urlopen
import json

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "sing-box" / "upstream-sources.json").read_text(encoding="utf-8"))
target = ROOT / "sing-box" / "upstream"
target.mkdir(parents=True, exist_ok=True)
for tag, url in manifest.items():
    destination = target / f"{tag}.srs"
    request = Request(url, headers={"User-Agent": "suixin-rules-updater"})
    with urlopen(request, timeout=60) as response:
        data = response.read()
    if not data or data[:3] != b"SRS":
        raise RuntimeError(f"{tag}: upstream is not a valid SRS binary")
    destination.write_bytes(data)
    print(f"updated {destination} ({len(data)} bytes)")
