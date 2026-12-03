"""Subset SIL OFL fonts (Space Grotesk & JetBrains Mono) and cache vector tech icons."""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path
from fontTools.subset import main as subset_main

ROOT = Path(__file__).resolve().parent.parent
OUT_FONTS = ROOT / "assets" / "processed" / "fonts"
ICONS_OUT = ROOT / "assets" / "processed" / "icons.json"

FONT_URLS = {
    "SpaceGrotesk-500.woff2": "https://cdn.jsdelivr.net/fontsource/fonts/space-grotesk@latest/latin-500-normal.woff2",
    "SpaceGrotesk-700.woff2": "https://cdn.jsdelivr.net/fontsource/fonts/space-grotesk@latest/latin-700-normal.woff2",
    "JetBrainsMono-400.woff2": "https://cdn.jsdelivr.net/fontsource/fonts/jetbrains-mono@latest/latin-400-normal.woff2",
    "JetBrainsMono-700.woff2": "https://cdn.jsdelivr.net/fontsource/fonts/jetbrains-mono@latest/latin-700-normal.woff2",
}

FONT_MAP = {
    "SpaceGrotesk-500.woff2": "sg500.woff2",
    "SpaceGrotesk-700.woff2": "sg700.woff2",
    "JetBrainsMono-400.woff2": "jbm400.woff2",
    "JetBrainsMono-700.woff2": "jbm700.woff2",
}

SIMPLE_ICON_SLUGS = {
    "Python": ("python", "#3776AB"),
    "Gemini": ("googlegemini", "#8E75B2"),
    "LangChain": ("langchain", "#2fd48a"),
    "OpenAI": ("openai", "#eef1f7"),
    "Hugging Face": ("huggingface", "#FFD21E"),
    "Pandas": ("pandas", "#818cf8"),
    "NumPy": ("numpy", "#4DABCF"),
    "Scikit-learn": ("scikitlearn", "#F7931E"),
    "TensorFlow": ("tensorflow", "#FF6F00"),
    "Power BI": ("powerbi", "#F2C811"),
    "Tableau": ("tableau", "#E97627"),
    "React": ("react", "#61DAFB"),
    "Next.js": ("nextdotjs", "#eef1f7"),
    "TypeScript": ("typescript", "#3178C6"),
    "JavaScript": ("javascript", "#F7DF1E"),
    "Node.js": ("nodedotjs", "#5FA04E"),
    "NestJS": ("nestjs", "#E0234E"),
    "Tailwind CSS": ("tailwindcss", "#06B6D4"),
    "PostgreSQL": ("postgresql", "#4169E1"),
    "SQLite": ("sqlite", "#4aa8ff"),
    "Git": ("git", "#F05032"),
    "GitHub": ("github", "#eef1f7"),
    "Vercel": ("vercel", "#eef1f7"),
}


def prepare_fonts() -> None:
    OUT_FONTS.mkdir(parents=True, exist_ok=True)
    raw_dir = OUT_FONTS / "raw"
    raw_dir.mkdir(exist_ok=True)
    unicodes = "U+0020-007E,U+00A0,U+00B7,U+014C,U+014D,U+2013,U+2014,U+2018-201D,U+2022,U+2026,U+2192,U+25C6,U+2605,U+00D7"

    for raw_name, dst_name in FONT_MAP.items():
        raw_path = raw_dir / raw_name
        if not raw_path.exists():
            raw_path.write_bytes(urllib.request.urlopen(FONT_URLS[raw_name], timeout=15).read())
        dst_path = OUT_FONTS / dst_name
        subset_main([
            str(raw_path),
            f"--output-file={dst_path}",
            f"--unicodes={unicodes}",
            "--flavor=woff2",
            "--layout-features=kern,liga",
        ])
        print(f"Font {dst_name}: {dst_path.stat().st_size} B")


def prepare_icons() -> None:
    icons: dict[str, dict[str, str]] = {}
    for label, (slug, color) in SIMPLE_ICON_SLUGS.items():
        url = f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg"
        svg = urllib.request.urlopen(url, timeout=10).read().decode("utf-8")
        m = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S)
        inner = m.group(1) if m else ""
        inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S).strip()
        icons[label] = {"color": color, "inner": inner, "source": f"simple-icons/{slug}"}

    icons["SQL"] = {
        "color": "#6fb3ff",
        "inner": '<g fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"><ellipse cx="12" cy="5.5" rx="8.5" ry="3.2"/><path d="M3.5 5.5v13c0 1.8 3.8 3.2 8.5 3.2s8.5-1.4 8.5-3.2v-13M3.5 12c0 1.8 3.8 3.2 8.5 3.2s8.5-1.4 8.5-3.2"/></g>',
        "source": "custom-vector",
    }
    icons["ChromaDB"] = {
        "color": "#ff7a1a",
        "inner": '<path fill="currentColor" d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3.2a6.8 6.8 0 0 1 5.88 3.4H12a3.4 3.4 0 0 0-3.4 3.4c0 1.88 1.52 3.4 3.4 3.4h5.88A6.8 6.8 0 1 1 12 5.2z"/>',
        "source": "custom-vector",
    }
    ICONS_OUT.parent.mkdir(parents=True, exist_ok=True)
    ICONS_OUT.write_text(json.dumps(icons, indent=2), encoding="utf-8")
    print(f"Saved {len(icons)} icons to {ICONS_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    prepare_fonts()
    prepare_icons()
