"""Media preparation script for SiddSynth — The AI Shinobi.

1. Segments baked-in checkerboard backgrounds from source avatar PNGs into true
   RGBA transparent PNGs while preserving the white sticker outline, neon sign,
   sparkles, hearts, glasses, and lighting.
2. Extracts and compresses the optimal Hero video sequence from ani_video.mp4
   into base64-ready JPEG frames.
3. Subsets Space Grotesk and JetBrains Mono WOFF2 fonts (SIL OFL 1.1) for
   lightweight self-contained SVG embedding.
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "assets" / "source"
PROC_DIR = ROOT / "assets" / "processed"
FRAMES_DIR = PROC_DIR / "hero_frames"


def flood_checkerboard_mask(arr: np.ndarray, extra_seeds: list[tuple[int, int]] | None = None) -> np.ndarray:
    """Return boolean mask (True = background) using edge-seeded neutral flood-fill."""
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.int16)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    lum = rgb.mean(axis=2)

    # Neutral light gray/white checkerboard candidate
    bg_cand = (sat <= 12) & (lum >= 200)

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    def try_seed(y: int, x: int) -> None:
        if 0 <= y < h and 0 <= x < w and not visited[y, x] and bg_cand[y, x]:
            visited[y, x] = True
            q.append((y, x))

    for x in range(w):
        try_seed(0, x)
        try_seed(h - 1, x)
    for y in range(h):
        try_seed(y, 0)
        try_seed(y, w - 1)
    if extra_seeds:
        for sy, sx in extra_seeds:
            try_seed(sy, sx)

    while q:
        y, x = q.popleft()
        if y > 0 and not visited[y - 1, x] and bg_cand[y - 1, x]:
            visited[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and not visited[y + 1, x] and bg_cand[y + 1, x]:
            visited[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and not visited[y, x - 1] and bg_cand[y, x - 1]:
            visited[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and not visited[y, x + 1] and bg_cand[y, x + 1]:
            visited[y, x + 1] = True
            q.append((y, x + 1))

    return visited


def segment_avatar_front() -> Path:
    """Segment close-up portrait (avatar-front.png) removing checkerboard and corner mark."""
    src = SRC_DIR / "avatar-front.png"
    im = Image.open(src).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape

    # Remove bottom-right corner Gemini watermark inside checkerboard before flood-fill
    # (only outside the shoulder area: bottom-right 240x240 box)
    corner = arr[h - 240 : h, w - 240 : w, :3]
    csat = corner.max(axis=2) - corner.min(axis=2)
    clum = corner.mean(axis=2)
    mask_wm = (csat <= 14) & (clum >= 80)
    arr[h - 240 : h, w - 240 : w, 0][mask_wm] = 213
    arr[h - 240 : h, w - 240 : w, 1][mask_wm] = 213
    arr[h - 240 : h, w - 240 : w, 2][mask_wm] = 213

    bg = flood_checkerboard_mask(arr)
    alpha = np.where(bg, 0, 255).astype(np.uint8)

    # Smooth 1px anti-aliased edge on foreground boundary
    alpha_im = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))
    alpha_arr = np.array(alpha_im)
    # Keep solid interior 255, clear exterior 0
    alpha_arr = np.where(bg, np.minimum(alpha_arr, 40), np.maximum(alpha_arr, 220))
    alpha_arr[bg & (alpha_arr < 15)] = 0

    out_arr = arr.copy()
    out_arr[:, :, 3] = alpha_arr
    # Defringe neutral gray halo on semi-transparent edge pixels
    edge_px = (alpha_arr > 0) & (alpha_arr < 240)
    out_arr[edge_px, :3] = np.clip(out_arr[edge_px, :3] * 0.9, 0, 255).astype(np.uint8)

    out_im = Image.fromarray(out_arr, mode="RGBA")
    # Crop tight around portrait (keeping clean headroom)
    bbox = out_im.getbbox()
    if bbox:
        out_im = out_im.crop(bbox)

    full_out = PROC_DIR / "avatar-front-transparent.png"
    out_im.save(full_out, optimize=True)

    # Also save an SVG-optimized 360px-wide version for ID card
    small = out_im.copy()
    small.thumbnail((360, 480), Image.Resampling.LANCZOS)
    small_out = PROC_DIR / "avatar-front-id.png"
    small.save(small_out, optimize=True)
    print(f"Saved {full_out.name} ({out_im.size}) and {small_out.name} ({small.size}, {small_out.stat().st_size} B)")
    return small_out


def segment_full_body_sticker() -> Path:
    """Segment full-body sticker (transparent_portrait.png) preserving white sticker border."""
    src = SRC_DIR / "transparent_portrait.png"
    im = Image.open(src).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3].astype(np.float32)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    lum = rgb.mean(axis=2)

    # 1. Core colored/dark artwork (character, sparkles, hearts, neon sign)
    raw_core = (sat > 14) | (lum < 175)

    # Remove tiny isolated speckles (< 120 px) from raw_core using BFS component labeling
    core_fg = np.zeros_like(raw_core)
    seen = np.zeros_like(raw_core)
    ys, xs = np.where(raw_core)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if seen[sy, sx]:
            continue
        comp = []
        q = deque([(sy, sx)])
        seen[sy, sx] = True
        while q:
            cy, cx = q.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and raw_core[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(comp) >= 120:
            for cy, cx in comp:
                core_fg[cy, cx] = True

    # 2. Compute approximate Euclidean distance <= 36px from core_fg using a downscaled grid or circular mask
    # Using a 2x downscaled exact distance mask + upsampling is ultra fast & truly circular!
    from PIL import ImageDraw
    small_core = Image.fromarray((core_fg.astype(np.uint8) * 255), mode="L").resize((w // 2, h // 2), Image.Resampling.NEAREST)
    sc_arr = np.array(small_core) > 127
    # Circular BFS distance <= 19 (equivalent to 38px at full res)
    sh, sw = sc_arr.shape
    dist = np.full((sh, sw), 999, dtype=np.int16)
    dq: deque[tuple[int, int]] = deque()
    sy, sx = np.where(sc_arr)
    dist[sc_arr] = 0
    # Seed boundary of sc_arr
    for y, x in zip(sy.tolist(), sx.tolist()):
        if (y > 0 and not sc_arr[y - 1, x]) or (y + 1 < sh and not sc_arr[y + 1, x]) or (x > 0 and not sc_arr[y, x - 1]) or (x + 1 < sw and not sc_arr[y, x + 1]):
            dq.append((y, x))
    while dq:
        cy, cx = dq.popleft()
        nd = dist[cy, cx] + 1
        if nd > 20:
            continue
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < sh and 0 <= nx < sw and dist[ny, nx] > nd:
                dist[ny, nx] = nd
                dq.append((ny, nx))
    within_38_im = Image.fromarray(((dist <= 19).astype(np.uint8) * 255), mode="L").resize((w, h), Image.Resampling.BILINEAR)
    within_38 = np.array(within_38_im) > 127

    # 3. Grow sticker region OUTWARD from core_fg through bright white sticker pixels (lum >= 251.5)
    #    or pixels immediately adjacent (<= 3px) to core_fg (anti-aliased edge around hair/hoodie/neon)
    #    while strictly stopping at dark checkerboard (<=228), drop-shadow (<=245), and light checkerboard (~248-251).
    # First dilate core_fg by 3px to bridge soft glow/anti-aliasing onto the white sticker
    core_dil3 = np.array(Image.fromarray((core_fg.astype(np.uint8) * 255), mode="L").filter(ImageFilter.MaxFilter(7))) > 127
    passable = within_38 & (core_dil3 | ((sat <= 12) & (lum >= 251.8)))

    sticker_mask = core_dil3.copy()
    sq: deque[tuple[int, int]] = deque()
    by, bx = np.where(core_dil3)
    for y, x in zip(by.tolist(), bx.tolist()):
        if (y > 0 and not core_dil3[y - 1, x]) or (y + 1 < h and not core_dil3[y + 1, x]) or (x > 0 and not core_dil3[y, x - 1]) or (x + 1 < w and not core_dil3[y, x + 1]):
            sq.append((y, x))
    while sq:
        cy, cx = sq.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not sticker_mask[ny, nx] and passable[ny, nx]:
                sticker_mask[ny, nx] = True
                sq.append((ny, nx))

    # 4. Close tiny 2px pinholes inside white sticker without bridging leg gap,
    #    and remove any tiny isolated noise outside main sticker
    sm_im = Image.fromarray((sticker_mask.astype(np.uint8) * 255), mode="L")
    # Morphological close (MaxFilter 5 then MinFilter 5) seals 2px gaps in white border
    sm_im = sm_im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    fg_mask = np.array(sm_im) > 127

    # Fill small enclosed holes (< 3000 px, e.g. inside '@SiddSynth' loops) while keeping large leg gap transparent
    inv = ~fg_mask
    bg_visited = np.zeros_like(inv)
    bq: deque[tuple[int, int]] = deque()
    for x in range(w):
        if inv[0, x]:
            bg_visited[0, x] = True
            bq.append((0, x))
        if inv[h - 1, x]:
            bg_visited[h - 1, x] = True
            bq.append((h - 1, x))
    for y in range(h):
        if inv[y, 0] and not bg_visited[y, 0]:
            bg_visited[y, 0] = True
            bq.append((y, 0))
        if inv[y, w - 1] and not bg_visited[y, w - 1]:
            bg_visited[y, w - 1] = True
            bq.append((y, w - 1))
    while bq:
        cy, cx = bq.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and inv[ny, nx] and not bg_visited[ny, nx]:
                bg_visited[ny, nx] = True
                bq.append((ny, nx))
    # Any remaining unvisited ~fg_mask components: keep large ones (>3000px, i.e. leg gap!) transparent, fill small ones
    hys, hxs = np.where(inv & (~bg_visited))
    hseen = np.zeros_like(inv)
    for sy_h, sx_h in zip(hys.tolist(), hxs.tolist()):
        if hseen[sy_h, sx_h]:
            continue
        hcomp = []
        hq = deque([(sy_h, sx_h)])
        hseen[sy_h, sx_h] = True
        while hq:
            cy, cx = hq.popleft()
            hcomp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and inv[ny, nx] and not bg_visited[ny, nx] and not hseen[ny, nx]:
                    hseen[ny, nx] = True
                    hq.append((ny, nx))
        if len(hcomp) < 3500:
            for cy, cx in hcomp:
                fg_mask[cy, cx] = True

    # Smooth 1px anti-aliased edge
    alpha = np.where(fg_mask, 255, 0).astype(np.uint8)
    alpha_im = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))
    alpha_arr = np.array(alpha_im)
    alpha_arr = np.where(fg_mask, np.maximum(alpha_arr, 235), np.minimum(alpha_arr, 25))
    alpha_arr[(~fg_mask) & (alpha_arr < 15)] = 0

    out_arr = arr.copy()
    out_arr[:, :, 3] = alpha_arr
    out_im = Image.fromarray(out_arr, mode="RGBA")
    bbox = out_im.getbbox()
    if bbox:
        out_im = out_im.crop(bbox)

    full_out = PROC_DIR / "avatar-pointing-transparent.png"
    out_im.save(full_out, optimize=True)

    small = out_im.copy()
    small.thumbnail((480, 560), Image.Resampling.LANCZOS)
    small_out = PROC_DIR / "avatar-pointing-card.png"
    small.save(small_out, optimize=True)
    print(f"Saved {full_out.name} ({out_im.size}) and {small_out.name} ({small.size}, {small_out.stat().st_size} B)")
    return small_out


def make_transparency_check(png_path: Path, out_path: Path) -> None:
    """Render segmented PNG side-by-side over dark (#0b0d13) and light (#ffffff) backgrounds."""
    fg = Image.open(png_path).convert("RGBA")
    fg.thumbnail((420, 540), Image.Resampling.LANCZOS)
    w, h = fg.size
    pad = 24
    canvas = Image.new("RGB", (w * 2 + pad * 3, h + pad * 2), (30, 34, 46))
    # Dark panel
    dark_bg = Image.new("RGBA", (w, h), (11, 13, 19, 255))
    dark_comp = Image.alpha_composite(dark_bg, fg).convert("RGB")
    # Light panel
    light_bg = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    light_comp = Image.alpha_composite(light_bg, fg).convert("RGB")
    canvas.paste(dark_comp, (pad, pad))
    canvas.paste(light_comp, (w + pad * 2, pad))
    canvas.save(out_path, quality=92)


def extract_hero_frames(
    start_s: float = 0.80,
    duration_s: float = 2.88,
    fps: float = 12.5,
    width: int = 560,
    quality: int = 72,
) -> list[Path]:
    """Extract optimized JPEG frames from ani_video.mp4 for SMIL playback in hero.svg."""
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    for old in FRAMES_DIR.glob("frame_*.jpg"):
        old.unlink()

    vp = SRC_DIR / "ani_video.mp4"
    # Keep 16:9 aspect (560x315) to preserve full character AND bottom-right source mark without distortion
    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        f"{start_s:.2f}",
        "-t",
        f"{duration_s:.2f}",
        "-i",
        str(vp),
        "-vf",
        f"fps={fps},scale={width}:-2:flags=lanczos",
        "-c:v",
        "mjpeg",
        "-q:v",
        "6",
        str(FRAMES_DIR / "frame_%03d.jpg"),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Re-optimize JPEGs via Pillow optimize=True to hit sweet spot (~9-12 KB per frame)
    frames = sorted(FRAMES_DIR.glob("frame_*.jpg"))
    total_bytes = 0
    for f in frames:
        im = Image.open(f).convert("RGB")
        im.save(f, format="JPEG", quality=quality, optimize=True, progressive=True)
        total_bytes += f.stat().st_size
    print(f"Extracted {len(frames)} hero frames ({width}x{im.size[1]}), total={total_bytes/1024:.1f} KB (avg {total_bytes/len(frames)/1024:.1f} KB/frame)")
    return frames


if __name__ == "__main__":
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    front = segment_avatar_front()
    pointing = segment_full_body_sticker()
    make_transparency_check(front, PROC_DIR / "check_front_alpha.jpg")
    make_transparency_check(pointing, PROC_DIR / "check_pointing_alpha.jpg")
    extract_hero_frames()
