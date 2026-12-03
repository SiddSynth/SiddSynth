# Development & Attribution Guide

## Updating the Profile (No Manual Base64 Editing)

All SVGs and processed media are generated reproducibly by the scripts in `scripts/`:

1. **Refresh media assets** (only needed if source images or `ani_video.mp4` change):
   ```bash
   python scripts/prepare_media.py
   ```
   This segments `assets/source/avatar-front.png` and `assets/source/transparent_portrait.png` into true transparent PNGs in `assets/processed/`, verifies alpha over dark and light backgrounds, and extracts optimized 16:9 JPEG frames from `assets/source/ani_video.mp4`.

2. **Refresh embedded fonts and technology icons** (only needed when adding/changing tools or glyphs):
   ```bash
   python scripts/fetch_assets.py
   ```

3. **Refresh verified GitHub statistics & regenerate all SVGs**:
   ```bash
   python scripts/fetch_stats.py
   python scripts/generate_svgs.py
   ```
   Then bump `?v=1` -> `?v=2` in `README.md` if you want GitHub's image CDN cache to invalidate immediately.

4. **Validate XML, assets, and generate local preview**:
   ```bash
   python scripts/validate.py
   ```

## Licenses & Attributions

- **Typography**:
  - [Space Grotesk](https://github.com/floriankarsten/space-grotesk) — SIL Open Font License 1.1
  - [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) — SIL Open Font License 1.1
- **Technology Brand Icons**:
  - [Simple Icons](https://github.com/simple-icons/simple-icons) — CC0 1.0 Universal (plus custom vector paths for SQL and ChromaDB)
- **3D Contribution City**:
  - [yoshi389111/github-profile-3d-contrib](https://github.com/yoshi389111/github-profile-3d-contrib) — MIT License (automated via `.github/workflows/profile-3d.yml`)
- **Profile Architecture Inspiration**:
  - Inspired by the animated Naruto-themed GitHub profile structure by [Meghamittal0920](https://github.com/Meghamittal0920/Meghamittal0920); all SVGs, dividers, copy, video frames, and character media in this repository are original or belong to Siddharth Sharma (`SiddSynth`).
