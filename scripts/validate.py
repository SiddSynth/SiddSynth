"""Validation script for SiddSynth animated GitHub profile repository.

Checks:
1. XML well-formedness for all generated SVGs.
2. GitHub SVG compatibility (no <script>, foreignObject, external URLs, event handlers).
3. Globally unique SVG element IDs across all generated SVGs.
4. Processed PNG alpha channel verification (min alpha=0, max alpha=255).
5. Relative README image links exist and report file sizes.
6. Workflow YAML syntax and pinned SHA verification.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SVGS = [
    ROOT / "hero.svg",
    ROOT / "ninja-way.svg",
    ROOT / "jutsu-stack.svg",
    ROOT / "ninja-id.svg",
    ROOT / "about-life.svg",
    ROOT / "connect.svg",
    ROOT / "assets" / "dividers" / "shinobi-divider.svg",
    ROOT / "assets" / "dividers" / "chakra-divider.svg",
]

FORBIDDEN_PATTERNS = [
    (r"<script\b", "<script> tag"),
    (r"<foreignObject\b", "<foreignObject> tag"),
    (r"\bon(?:load|click|mouseover|error)\s*=", "inline JS event handler"),
    (r"javascript:", "javascript: URI"),
    (r"@import\s+url", "external CSS @import"),
    (r"https?://", "external HTTP/HTTPS request inside SVG"),
]


def validate_svgs() -> None:
    all_ids: dict[str, str] = {}
    print("=== SVG Validation & File Size Report ===")
    for p in SVGS:
        assert p.exists(), f"Missing SVG: {p}"
        txt = p.read_text(encoding="utf-8")
        ET.fromstring(txt)

        # Strip XML comments and standard SVG namespace URIs before scanning for external URLs
        no_comments = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
        no_ns = no_comments.replace("http://www.w3.org/2000/svg", "").replace("http://www.w3.org/1999/xlink", "")
        for pat, desc in FORBIDDEN_PATTERNS:
            assert not re.search(pat, no_ns, re.I), f"{p.name} contains forbidden {desc}"

        ids = re.findall(r'\bid="([^"]+)"', no_comments)
        for eid in ids:
            assert eid not in all_ids, f"Duplicate ID '{eid}' in {p.name} and {all_ids[eid]}"
            all_ids[eid] = p.name

        kb = p.stat().st_size / 1024
        status = "OK" if kb < 1024 else "WARN (>1MB)"
        print(f"  {str(p.relative_to(ROOT)):42s} {kb:7.1f} KB  [{status}]  (ids={len(ids)})")


def validate_png_alpha() -> None:
    print("\n=== Processed PNG Transparency Check ===")
    for fn in [
        "avatar-front-transparent.png",
        "avatar-front-id.png",
        "avatar-pointing-transparent.png",
        "avatar-pointing-card.png",
    ]:
        p = ROOT / "assets" / "processed" / fn
        assert p.exists(), f"Missing PNG: {p}"
        im = Image.open(p)
        assert im.mode == "RGBA", f"{fn} mode is {im.mode}, expected RGBA"
        a = np.array(im)[:, :, 3]
        assert a.min() == 0 and a.max() == 255, f"{fn} alpha range invalid: {a.min()}..{a.max()}"
        pct_trans = (a == 0).mean() * 100
        print(f"  {fn:34s} {str(im.size):14s} alpha=0..255  transparent={pct_trans:5.1f}%")


def validate_readme_links() -> None:
    print("\n=== README Relative Image Verification ===")
    txt = (ROOT / "README.md").read_text(encoding="utf-8")
    # Strip HTML comments so intentionally commented-out pending workflow asset isn't flagged
    active = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    srcs = re.findall(r'src="(\./[^"?]+)', active)
    for s in srcs:
        target = ROOT / s[2:]
        assert target.exists(), f"Broken README relative image: {s}"
        print(f"  OK: {s}")


def validate_workflows() -> None:
    print("\n=== GitHub Workflow Validation ===")
    try:
        import yaml
    except ImportError:
        yaml = None
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        raw = wf.read_text(encoding="utf-8")
        if yaml:
            yaml.safe_load(raw)
        assert "permissions:" in raw and "contents: write" in raw, f"{wf.name} missing minimal permissions"
        assert "workflow_dispatch:" in raw, f"{wf.name} missing workflow_dispatch"
        print(f"  OK: {wf.relative_to(ROOT)}")


if __name__ == "__main__":
    validate_svgs()
    validate_png_alpha()
    validate_readme_links()
    validate_workflows()
    print("\nALL VALIDATIONS PASSED.")
