"""Generate all self-contained animated SVGs for SiddSynth — The AI Shinobi.

Produces:
- hero.svg (1280x560)
- ninja-way.svg (1280x560)
- jutsu-stack.svg (1280x560)
- ninja-id.svg (1280x620)
- about-life.svg (1280x480)
- connect.svg (1280x440)
- assets/dividers/shinobi-divider.svg (560x56)
- assets/dividers/chakra-divider.svg (560x56)

Every SVG uses uniquely namespaced IDs, embeds subsetted SIL OFL 1.1 fonts
(Space Grotesk & JetBrains Mono) with system fallbacks, includes prefers-reduced-motion
support, and preserves useful static initial states.
"""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "assets" / "processed"
FONTS_DIR = PROC / "fonts"
FRAMES_DIR = PROC / "hero_frames"
DIVIDERS_DIR = ROOT / "assets" / "dividers"


def b64_file(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def load_fonts_css(include_sg: bool = True) -> str:
    jbm400 = b64_file(FONTS_DIR / "jbm400.woff2")
    jbm700 = b64_file(FONTS_DIR / "jbm700.woff2")
    sg_faces = ""
    if include_sg:
        sg500 = b64_file(FONTS_DIR / "sg500.woff2")
        sg700 = b64_file(FONTS_DIR / "sg700.woff2")
        sg_faces = (
            f"@font-face{{font-family:'SG';src:url(data:font/woff2;base64,{sg700}) format('woff2');font-weight:700}}"
            f"@font-face{{font-family:'SGM';src:url(data:font/woff2;base64,{sg500}) format('woff2');font-weight:500}}"
        )
    return (
        sg_faces
        + f"@font-face{{font-family:'JBM';src:url(data:font/woff2;base64,{jbm400}) format('woff2');font-weight:400}}"
        + f"@font-face{{font-family:'JBMB';src:url(data:font/woff2;base64,{jbm700}) format('woff2');font-weight:700}}\n"
        "text{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".sg{font-family:'SG','Segoe UI',Helvetica,Arial,sans-serif;font-weight:700}\n"
        ".sgm{font-family:'SGM','Segoe UI',Helvetica,Arial,sans-serif;font-weight:500}\n"
        ".jb{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace;font-weight:400}\n"
        ".jbb{font-family:'JBMB',ui-monospace,Menlo,Consolas,monospace;font-weight:700}\n"
        "@keyframes fadeUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}\n"
        "@keyframes fadeIn{from{opacity:0}to{opacity:1}}\n"
        "@keyframes fadeL{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:translateX(0)}}\n"
        "@keyframes spin{to{transform:rotate(360deg)}}\n"
        ".fu{animation:fadeUp .7s cubic-bezier(.2,.8,.2,1) both}\n"
        ".fi{animation:fadeIn .7s ease both}\n"
        ".fl{animation:fadeL .7s cubic-bezier(.2,.8,.2,1) both}\n"
        "@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.fu,.fi,.fl,.id_tile,.js_chip,.cn_card,.nw_row,.nw_seal,.nw_art,.cn_art{opacity:1!important;transform:none!important}.rm_noclip{clip-path:none!important}}\n"
    )


def leaf_emblem(color: str = "#ff7a1a", scale: float = 1.0, opacity: float = 1.0) -> str:
    """Original Hidden-Leaf-inspired spiral emblem vector."""
    return (
        f'<g transform="scale({scale:.3f})" opacity="{opacity}">'
        f'<path d="M0-11.5c5 0 9.2 3.4 9.2 7.9 0 3.4-2.4 5.9-5.6 5.9-2.4 0-4.2-1.5-4.2-3.6 0-1.7 1.2-2.9 2.8-2.9 1.1 0 2 .7 2 1.8 0 .8-.5 1.4-1.2 1.6" '
        f'fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round"/>'
        f'<path d="M-9.2-3.6C-9.2 3.9-4.6 10 1.2 11.5" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round"/>'
        f'<path d="M0-11.5c-5.1 0-9.2 3.5-9.2 7.9" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round"/>'
        f"</g>"
    )


def shuriken_glyph(color: str = "#ff7a1a", scale: float = 1.0, opacity: float = 0.9) -> str:
    return (
        f'<g transform="scale({scale:.3f})" opacity="{opacity}">'
        f'<path d="M0-11 3.2-3.2 11 0 3.2 3.2 0 11-3.2 3.2-11 0-3.2-3.2Z" '
        f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<circle r="2.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
        f"</g>"
    )


def load_stats() -> dict:
    return json.loads((PROC / "github_stats.json").read_text(encoding="utf-8"))


def load_icons() -> dict:
    return json.loads((PROC / "icons.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# 1. HERO.SVG (1280 x 560)
# ---------------------------------------------------------------------------
def build_hero(fonts_css: str, stats: dict) -> str:
    frames = sorted(FRAMES_DIR.glob("frame_*.jpg"))
    assert frames, "No hero frames found. Run prepare_media.py first."

    # 37 frames at 12.5fps = 2.88s active clip + ~1.72s final smile hold + ~0.60s smooth fade = 5.20s loop
    loop_dur = 5.20
    frame_step = 0.08
    n = len(frames)

    frame_tags = []
    # Video placement: 16:9 (588x331) at x=646, y=96 — preserves full character AND bottom-right source mark
    vx, vy, vw, vh = 646, 96, 588, 331
    for i, fp in enumerate(frames):
        b64 = b64_file(fp)
        t0 = (i * frame_step) / loop_dur
        t1 = ((i + 1) * frame_step) / loop_dur
        if i == 0:
            anim = (
                f'<animate attributeName="opacity" calcMode="discrete" '
                f'values="1;0" keyTimes="0;{t1:.4f}" dur="{loop_dur:.2f}s" repeatCount="indefinite"/>'
            )
            init_op = "1"
        elif i == n - 1:
            anim = (
                f'<animate attributeName="opacity" calcMode="discrete" '
                f'values="0;1" keyTimes="0;{t0:.4f}" dur="{loop_dur:.2f}s" repeatCount="indefinite"/>'
            )
            init_op = "0"
        else:
            anim = (
                f'<animate attributeName="opacity" calcMode="discrete" '
                f'values="0;1;0" keyTimes="0;{t0:.4f};{t1:.4f}" dur="{loop_dur:.2f}s" repeatCount="indefinite"/>'
            )
            init_op = "0"

        frame_tags.append(
            f'<image x="{vx}" y="{vy}" width="{vw}" height="{vh}" '
            f'href="data:image/jpeg;base64,{b64}" opacity="{init_op}" preserveAspectRatio="xMidYMid meet">{anim}</image>'
        )

    roles = [
        "AI Developer",
        "AI Tinkerer",
        "Creative Engineer",
        "Data Science Enthusiast",
    ]
    role_cycle = 14.0
    role_tags = []
    for idx, role in enumerate(roles):
        delay = 1.9 + idx * (role_cycle / len(roles))
        init_op = "1" if idx == 0 else "0"
        role_tags.append(
            f'<text class="h_role jb" x="78" y="302" font-size="18.5" fill="#eef1f7" '
            f'opacity="{init_op}" style="animation-delay:{delay:.2f}s">{esc(role)}</text>'
        )

    repos_val = str(stats["public_repos"])
    stars_val = str(stats["total_stars"])
    followers_val = str(stats["followers"])

    css_extra = """
.h_term_anim{animation:h_wipeR .9s cubic-bezier(.2,.8,.2,1) both}
.h_hi_anim{animation:h_wipeR .85s cubic-bezier(.2,.8,.2,1) .35s both}
.h_name_anim{animation:h_riseClip 1.1s cubic-bezier(.2,.8,.2,1) .75s both}
.h_bar_anim{animation:h_wipeR .8s cubic-bezier(.2,.8,.2,1) 1.5s both}
@keyframes h_wipeR{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes h_riseClip{from{clip-path:inset(100% 0 0 0);transform:translateY(26px)}to{clip-path:inset(0 0 0 0);transform:translateY(0)}}
.h_role{animation:h_role 14.0s cubic-bezier(.2,.8,.2,1) infinite}
@keyframes h_role{0%{opacity:0;transform:translateY(12px)}4%{opacity:1;transform:translateY(0)}21%{opacity:1;transform:translateY(0)}25%{opacity:0;transform:translateY(-12px)}100%{opacity:0;transform:translateY(-12px)}}
.h_spin{transform-box:fill-box;transform-origin:center;animation:spin 9s linear infinite}
.h_spin2{transform-box:fill-box;transform-origin:center;animation:spin 15s linear infinite reverse}
.h_chakra{animation:h_rise 5.4s ease-in-out infinite}
@keyframes h_rise{0%{transform:translateY(0);opacity:0}18%{opacity:.85}80%{opacity:.45}100%{transform:translateY(-110px);opacity:0}}
.h_corner{stroke-dasharray:56;animation:h_draw .75s ease both}
@keyframes h_draw{from{stroke-dashoffset:56}to{stroke-dashoffset:0}}
.h_blink{animation:h_bl 1.05s step-end infinite}
@keyframes h_bl{0%,50%{opacity:1}50.01%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.h_role{animation:none!important}.h_role:first-of-type{opacity:1!important}.h_term_anim,.h_hi_anim,.h_name_anim,.h_bar_anim{clip-path:none!important;transform:none!important}}
"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 560" width="1280" height="560" role="img" aria-label="Siddharth Sharma — SiddSynth, The AI Shinobi">
<!-- Fonts: Space Grotesk & JetBrains Mono (SIL Open Font License 1.1). Source video mark preserved. -->
<title>Siddharth Sharma — SiddSynth, The AI Shinobi</title>
<desc>Cinematic hero banner for Siddharth Sharma (SiddSynth): terminal summoning prompt, animated orange-gold name reveal, cycling AI engineering roles, verified GitHub metrics, and animated video viewfinder.</desc>
<defs>
<style>
{fonts_css}
{css_extra}
</style>
<linearGradient id="h_edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#4aa8ff" stop-opacity=".5"/></linearGradient>
<pattern id="h_dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".9" fill="#fff" fill-opacity=".045"/></pattern>
<linearGradient id="h_nameG" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
  <stop offset="0" stop-color="#ffb52e"/><stop offset=".5" stop-color="#ff7a1a"/><stop offset="1" stop-color="#ff5c2b"/>
  <animateTransform attributeName="gradientTransform" type="translate" values="-.25 0;.25 0;-.25 0" dur="8s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="h_barG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff7a1a"/><stop offset=".6" stop-color="#ffb52e"/><stop offset="1" stop-color="#4aa8ff"/></linearGradient>
<linearGradient id="h_vfL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset=".16" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="h_vfB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".08" stop-color="#fff"/><stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="h_vmaskL" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#h_vfL)"/></mask>
<mask id="h_vmaskB" maskUnits="userSpaceOnUse" x="{vx}" y="{vy}" width="{vw}" height="{vh}"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#h_vfB)"/></mask>
<radialGradient id="h_chakraO"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".28"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
<radialGradient id="h_chakraB"><stop offset="0" stop-color="#4aa8ff" stop-opacity=".22"/><stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/></radialGradient>
<radialGradient id="h_chakraV"><stop offset="0" stop-color="#a78bfa" stop-opacity=".18"/><stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></radialGradient>
<filter id="h_glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="h_blur70" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>
<clipPath id="h_cardClip"><rect width="1280" height="560" rx="24"/></clipPath>
</defs>

<g clip-path="url(#h_cardClip)">
  <rect width="1280" height="560" fill="#0b0d13"/>
  <rect width="1280" height="560" fill="url(#h_dots)"/>

  <!-- Atmospheric chakra lighting -->
  <g filter="url(#h_blur70)">
    <circle cx="190" cy="160" r="200" fill="url(#h_chakraO)"/>
    <circle cx="960" cy="390" r="230" fill="url(#h_chakraB)"/>
    <circle cx="940" cy="180" r="170" fill="url(#h_chakraV)"/>
  </g>

  <!-- Subtle anime speed lines on right edge -->
  <g stroke="#ff7a1a" stroke-opacity=".07" stroke-width="1">
    <line x1="1120" y1="20" x2="1280" y2="6"/>
    <line x1="1160" y1="48" x2="1280" y2="38"/>
    <line x1="1190" y1="510" x2="1280" y2="520"/>
    <line x1="1140" y1="538" x2="1280" y2="546"/>
  </g>

  <!-- Giant Hidden Leaf watermark -->
  <g transform="translate(310,320)" opacity=".035">{leaf_emblem("#ff7a1a", 13.5, 1.0)}</g>

  <!-- RIGHT COLUMN: Camera viewfinder & video frames -->
  <rect x="642" y="56" width="596" height="444" rx="18" fill="#12151f" fill-opacity=".45" stroke="#272e42" stroke-opacity=".6"/>

  <!-- Top viewfinder HUD -->
  <g class="fi" style="animation-delay:.5s">
    <circle cx="672" cy="78" r="4.2" fill="#e2383f"><animate attributeName="opacity" values="1;.15;1" dur="1.1s" repeatCount="indefinite"/></circle>
    <text class="jbb" x="684" y="82" font-size="10.5" fill="#e2383f" letter-spacing="1.6">REC</text>
    <text class="jb" x="722" y="82" font-size="10.5" fill="#8b93a7" letter-spacing="1.4">CAM 01 &#183; AI SHINOBI</text>
    <g transform="translate(1204,78)" opacity=".65"><g class="h_spin2">{shuriken_glyph("#4aa8ff", 0.85, 1.0)}</g></g>
  </g>

  <!-- Video frames with soft edge masks -->
  <g mask="url(#h_vmaskL)"><g mask="url(#h_vmaskB)">
    <g>
      <animate attributeName="opacity" values="1;1;0.08;1" keyTimes="0;0.87;0.95;1" dur="{loop_dur:.2f}s" repeatCount="indefinite"/>
      {''.join(frame_tags)}
    </g>
  </g></g>

  <!-- Animated camera corner brackets -->
  <path class="h_corner" d="M656 102V68H690" fill="none" stroke="#ff7a1a" stroke-opacity=".88" stroke-width="2.4" stroke-linecap="round" style="animation-delay:.3s"/>
  <path class="h_corner" d="M1224 102V68H1190" fill="none" stroke="#ff7a1a" stroke-opacity=".88" stroke-width="2.4" stroke-linecap="round" style="animation-delay:.38s"/>
  <path class="h_corner" d="M656 446V480H690" fill="none" stroke="#ff7a1a" stroke-opacity=".88" stroke-width="2.4" stroke-linecap="round" style="animation-delay:.46s"/>
  <path class="h_corner" d="M1224 446V480H1190" fill="none" stroke="#ff7a1a" stroke-opacity=".88" stroke-width="2.4" stroke-linecap="round" style="animation-delay:.54s"/>

  <!-- Bottom viewfinder HUD + synced scrubber -->
  <g class="fi" style="animation-delay:.65s">
    <g transform="translate(674,454)"><g class="h_spin">{shuriken_glyph("#ff7a1a", 0.72, 0.92)}</g></g>
    <text class="jbb" x="692" y="458" font-size="11.5" fill="#eef1f7" letter-spacing="1.9">SHINOBI.MP4</text>
    <text class="jb" x="1210" y="458" font-size="10.2" fill="#8b93a7" text-anchor="end" letter-spacing="1.3">KONOHA &#183; 12.5FPS &#183; 37F</text>
    <rect x="668" y="472" width="544" height="3" rx="1.5" fill="#fff" fill-opacity=".1"/>
    <rect x="668" y="472" width="0" height="3" rx="1.5" fill="url(#h_barG)">
      <animate attributeName="width" values="0;544" dur="{loop_dur:.2f}s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- LEFT COLUMN -->
  <text class="h_term_anim rm_noclip" x="52" y="66" font-size="13">
    <tspan class="jbb" fill="#2fd48a">shinobi@siddsynth</tspan><tspan fill="#8b93a7">:~$ </tspan><tspan fill="#eef1f7">summon </tspan><tspan fill="#ff7a1a">--profile</tspan>
  </text>
  <rect class="h_blink" x="372" y="54" width="7" height="15" fill="#2fd48a"/>

  <text class="sgm h_hi_anim rm_noclip" x="52" y="136" font-size="24" fill="#eef1f7">Hi, I'm</text>
  <g class="h_name_anim rm_noclip">
    <text class="sg" x="48" y="212" font-size="58" letter-spacing="-1.2" fill="url(#h_nameG)" filter="url(#h_glow)">Siddharth Sharma</text>
  </g>
  <rect class="h_bar_anim rm_noclip" x="52" y="232" width="136" height="3.5" rx="1.75" fill="url(#h_barG)"/>

  <!-- Role cycling -->
  <g class="fi" style="animation-delay:1.8s">
    <g transform="translate(60,296)">{leaf_emblem("#ff7a1a", 0.8, 1.0)}</g>
  </g>
  {''.join(role_tags)}

  <!-- Signature & supporting statements -->
  <text class="sgm fu" x="52" y="336" font-size="15.5" fill="#eef1f7" style="animation-delay:2.3s">&#8220;Curiosity is my chakra. Code is my jutsu.&#8221;</text>
  <text class="jb fu" x="52" y="362" font-size="11.5" fill="#8b93a7" style="animation-delay:2.45s">I experiment with AI, turn ideas into working systems,</text>
  <text class="jb fu" x="52" y="380" font-size="11.5" fill="#8b93a7" style="animation-delay:2.55s">and occasionally convince machines to behave.</text>

  <!-- Verified GitHub stats + availability badge -->
  <g class="fu" style="animation-delay:2.85s">
    <rect x="52" y="402" width="96" height="54" rx="12" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="sg" x="66" y="431" font-size="22" fill="#ff7a1a">{repos_val}</text>
    <text class="jb" x="66" y="447" font-size="9" fill="#8b93a7" letter-spacing="1.4">REPOS</text>
  </g>
  <g class="fu" style="animation-delay:2.97s">
    <rect x="158" y="402" width="96" height="54" rx="12" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="sg" x="172" y="431" font-size="22" fill="#ffb52e">{stars_val}</text>
    <text class="jb" x="172" y="447" font-size="9" fill="#8b93a7" letter-spacing="1.4">STARS</text>
  </g>
  <g class="fu" style="animation-delay:3.09s">
    <rect x="264" y="402" width="104" height="54" rx="12" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="sg" x="278" y="431" font-size="22" fill="#4aa8ff">{followers_val}</text>
    <text class="jb" x="278" y="447" font-size="9" fill="#8b93a7" letter-spacing="1.4">FOLLOWERS</text>
  </g>
  <g class="fu" style="animation-delay:3.25s">
    <rect x="378" y="402" width="234" height="54" rx="12" fill="#2fd48a" fill-opacity=".08" stroke="#2fd48a" stroke-opacity=".42"/>
    <circle cx="398" cy="429" r="4.5" fill="#2fd48a"><animate attributeName="opacity" values="1;.2;1" dur="1.7s" repeatCount="indefinite"/></circle>
    <circle cx="398" cy="429" r="4.5" fill="none" stroke="#2fd48a" stroke-width="1.2"><animate attributeName="r" values="4.5;12" dur="1.7s" repeatCount="indefinite"/><animate attributeName="opacity" values=".75;0" dur="1.7s" repeatCount="indefinite"/></circle>
    <text class="jbb" x="414" y="424" font-size="9.5" fill="#2fd48a" letter-spacing="1.1">OPEN TO MISSIONS</text>
    <text class="jbb" x="414" y="441" font-size="9.5" fill="#2fd48a" letter-spacing="1.1">&amp; COLLABORATIONS</text>
  </g>

  <!-- Chakra embers -->
  <circle class="h_chakra" cx="110" cy="485" r="2.2" fill="#ff7a1a" opacity="0" style="animation-delay:0s"/>
  <circle class="h_chakra" cx="290" cy="515" r="1.6" fill="#ffb52e" opacity="0" style="animation-delay:1.3s"/>
  <circle class="h_chakra" cx="615" cy="515" r="1.8" fill="#4aa8ff" opacity="0" style="animation-delay:2.2s"/>
  <circle class="h_chakra" cx="560" cy="525" r="1.5" fill="#ff7a1a" opacity="0" style="animation-delay:3.1s"/>

  <!-- Bottom Nindo tag -->
  <g transform="translate(52,504)" class="fi" style="animation-delay:3.4s">
    <text class="jb" x="0" y="0" font-size="10.5" fill="#8b93a7" letter-spacing="1.2">NIND&#332; &#183; </text>
    <text class="jbb" x="72" y="0" font-size="10.5" fill="#ff7a1a" letter-spacing="1.2">SIDDSYNTH &#183; THE AI SHINOBI &#183; LUCKNOW, IN</text>
  </g>
</g>
<rect x=".75" y=".75" width="1278.5" height="558.5" rx="23.25" fill="none" stroke="url(#h_edge)" stroke-width="1.5"/>
</svg>"""
    return svg


# ---------------------------------------------------------------------------
# 2. NINJA-WAY.SVG (1280 x 560)
# ---------------------------------------------------------------------------
def build_ninja_way(fonts_css: str) -> str:
    # Embed processed close-up portrait inside original shinobi chakra aura
    portrait_b64 = b64_file(PROC / "avatar-front-id.png")

    css_extra = """
.nw_row{animation:fadeL .7s cubic-bezier(.2,.8,.2,1) both}
.nw_seal{animation:fadeUp .7s cubic-bezier(.2,.8,.2,1) both}
.nw_art{animation:fadeIn 1s ease .15s both}
.nw_flt{animation:nw_flt 6.8s ease-in-out infinite}
@keyframes nw_flt{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.nw_spin{transform-box:fill-box;transform-origin:center;animation:spin 18s linear infinite}
.nw_spin_rev{transform-box:fill-box;transform-origin:center;animation:spin 26s linear infinite reverse}
.nw_pulse{animation:nw_p 3.2s ease-in-out infinite}
@keyframes nw_p{0%,100%{opacity:.35}50%{opacity:.85}}
"""

    caps = [
        (
            "#ff7a1a",
            "Intelligence through experimentation",
            "Building & testing AI agents, LLM apps, retrieval systems & gen-AI workflows.",
            '<rect x="-8" y="-8" width="16" height="16" rx="3"/><circle cx="0" cy="0" r="3"/><path d="M0-11v3M0 8v3M-11 0h3M8 0h3"/>',
            0.45,
        ),
        (
            "#4aa8ff",
            "Engineering with purpose",
            "Turning ideas into functional full-stack applications, reliable APIs & useful products.",
            '<rect x="-9" y="-7" width="18" height="14" rx="2.5"/><path d="M-9-2.5h18M-3.5-2.5V7"/>',
            0.62,
        ),
        (
            "#ffb52e",
            "Finding stories inside data",
            "Exploring datasets, identifying meaningful patterns & turning complexity into insight.",
            '<path d="M-8 6l4.5-6 4 3.5L6-6"/><circle cx="-8" cy="6" r="1.4" fill="currentColor"/><circle cx="6" cy="-6" r="1.4" fill="currentColor"/>',
            0.79,
        ),
    ]

    cap_svg = []
    for idx, (col, title, sub, ico, delay) in enumerate(caps):
        y = 148 + idx * 72
        cap_svg.append(
            f'<g class="nw_row" style="animation-delay:{delay:.2f}s">'
            f'<rect x="520" y="{y}" width="42" height="42" rx="12" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".38"/>'
            f'<g transform="translate(541,{y+21})" fill="none" stroke="{col}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" color="{col}">{ico}</g>'
            f'<text class="sg" x="576" y="{y+17}" font-size="16.5" fill="#eef1f7">{esc(title)}</text>'
            f'<text class="jb" x="576" y="{y+36}" font-size="11.2" fill="#8b93a7">{esc(sub)}</text>'
            f"</g>"
        )

    traits = [
        ("CURIOUS", "#ff7a1a", ["I ask why,", "then ask what if."], 1.0),
        ("CREATIVE", "#4aa8ff", ["Connecting ideas", "that shouldn't work,", "until they do."], 1.12),
        ("RELENTLESS", "#e2383f", ["If it breaks,", "I learn. Then", "I rebuild."], 1.24),
        ("WITTY", "#ffb52e", ["Serious about", "building. Not always", "serious about self."], 1.36),
    ]
    # Note: exact wording requested in prompt:
    # CURIOUS — I ask why, then ask what if.
    # CREATIVE — I enjoy connecting ideas that shouldn't work together, until they do.
    # RELENTLESS — If it breaks, I learn. Then I rebuild.
    # WITTY — Serious about building. Not always serious about myself.
    traits = [
        ("CURIOUS", "#ff7a1a", ["I ask why, then", "ask what if."], 1.0),
        ("CREATIVE", "#4aa8ff", ["I enjoy connecting", "ideas that shouldn't", "work together,", "until they do."], 1.12),
        ("RELENTLESS", "#e2383f", ["If it breaks,", "I learn. Then", "I rebuild."], 1.24),
        ("WITTY", "#ffb52e", ["Serious about", "building. Not always", "serious about", "myself."], 1.36),
    ]

    seal_svg = []
    for i, (label, col, lines, delay) in enumerate(traits):
        sx = 520 + i * 184
        sy = 376
        sw = 172
        sh = 150
        lines_svg = "".join(
            f'<text class="jb" x="{sx+14}" y="{sy+74+li*16}" font-size="10.4" fill="#c3c9d8">{esc(ln)}</text>'
            for li, ln in enumerate(lines)
        )
        seal_svg.append(
            f'<g class="nw_seal" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14" fill="#0b0d13" fill-opacity=".65" stroke="{col}" stroke-opacity=".35"/>'
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="3.5" rx="1.75" fill="{col}" fill-opacity=".85"/>'
            f'<g transform="translate({sx+sw-22},{sy+24})"><g class="nw_spin">'
            f'<circle r="11" fill="none" stroke="{col}" stroke-opacity=".4" stroke-width="1.2" stroke-dasharray="4 3"/>'
            f'{leaf_emblem(col, 0.55, 0.95)}'
            f'</g></g>'
            f'<text class="jbb" x="{sx+14}" y="{sy+28}" font-size="11" fill="{col}" letter-spacing="1.6">{esc(label)}</text>'
            f'<line x1="{sx+14}" y1="{sy+42}" x2="{sx+sw-42}" y2="{sy+42}" stroke="#272e42"/>'
            f'{lines_svg}'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 560" width="1280" height="560" role="img" aria-label="My Ninja Way — Capabilities and Shinobi Traits">
<!-- Fonts: Space Grotesk & JetBrains Mono (SIL OFL 1.1). Original vector shinobi artwork. -->
<title>My Ninja Way — SiddSynth</title>
<desc>Siddharth Sharma's AI engineering philosophy, core capabilities, and four animated chakra personality seals.</desc>
<defs>
<style>
{fonts_css}
{css_extra}
</style>
<linearGradient id="nw_panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171b28"/><stop offset="1" stop-color="#12151f"/></linearGradient>
<linearGradient id="nw_edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e2383f" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#ff7a1a" stop-opacity=".55"/></linearGradient>
<pattern id="nw_dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".9" fill="#fff" fill-opacity=".045"/></pattern>
<radialGradient id="nw_warm"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".28"/><stop offset=".6" stop-color="#a78bfa" stop-opacity=".12"/><stop offset="1" stop-color="#0b0d13" stop-opacity="0"/></radialGradient>
<linearGradient id="nw_fadeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="nw_pmask" maskUnits="userSpaceOnUse" x="78" y="88" width="350" height="430"><rect x="78" y="88" width="350" height="430" fill="url(#nw_fadeB)"/></mask>
<filter id="nw_b60" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
<clipPath id="nw_cardClip"><rect width="1280" height="560" rx="24"/></clipPath>
</defs>

<g clip-path="url(#nw_cardClip)">
  <rect width="1280" height="560" fill="url(#nw_panel)"/>
  <rect width="1280" height="560" fill="url(#nw_dots)"/>
  <circle cx="255" cy="280" r="240" fill="url(#nw_warm)" filter="url(#nw_b60)"/>

  <!-- LEFT STAGE: Original Japanese Sealing Circle + Shinobi Silhouettes + Avatar -->
  <g transform="translate(256,282)">
    <!-- Rotating chakra sealing array -->
    <g class="nw_spin">
      <circle r="210" fill="none" stroke="#ff7a1a" stroke-opacity=".22" stroke-width="1.5" stroke-dasharray="10 8"/>
      <circle r="196" fill="none" stroke="#ffb52e" stroke-opacity=".16" stroke-width="1"/>
      <path d="M0-210 L6-196 L-6-196 Z M210 0 L196 6 L196-6 Z M0 210 L6 196 L-6 196 Z M-210 0 L-196 6 L-196-6 Z" fill="#ff7a1a" fill-opacity=".45"/>
    </g>
    <g class="nw_spin_rev">
      <circle r="168" fill="none" stroke="#4aa8ff" stroke-opacity=".26" stroke-width="1.5" stroke-dasharray="28 12 4 12"/>
      <polygon points="0,-168 145,84 -145,84" fill="none" stroke="#4aa8ff" stroke-opacity=".12" stroke-width="1.2"/>
      <polygon points="0,168 145,-84 -145,-84" fill="none" stroke="#ff7a1a" stroke-opacity=".12" stroke-width="1.2"/>
    </g>

    <!-- Stylized Japanese Torii + Moon silhouette behind character -->
    <circle cy="-36" r="118" fill="#ff7a1a" fill-opacity=".07" stroke="#ffb52e" stroke-opacity=".18"/>
    <path d="M-138 -96 Q0 -116 138 -96 L128 -82 Q0 -98 -128 -82 Z" fill="#171b28" stroke="#ff7a1a" stroke-opacity=".22"/>
    <rect x="-102" y="-82" width="12" height="190" fill="#171b28" opacity=".65"/>
    <rect x="90" y="-82" width="12" height="190" fill="#171b28" opacity=".65"/>

    <!-- Original vector shinobi shadow silhouettes flanking the seal -->
    <g opacity=".35" fill="#0b0d13" stroke="#4aa8ff" stroke-opacity=".4" stroke-width="1">
      <path d="M-185 170 L-168 95 L-184 72 L-162 42 L-144 58 L-134 92 L-120 170 Z"/>
      <path d="M185 170 L166 90 L182 65 L160 38 L142 56 L134 92 L118 170 Z"/>
    </g>

    <!-- Floating kunai ornaments -->
    <g transform="translate(-172,-112) rotate(-32)" class="nw_pulse">
      <path d="M0-18 L5 0 L2 2 L2 14 L-2 14 L-2 2 L-5 0 Z" fill="none" stroke="#ff7a1a" stroke-width="1.5"/>
      <circle cx="0" cy="18" r="3.5" fill="none" stroke="#ff7a1a" stroke-width="1.4"/>
    </g>
    <g transform="translate(174,-108) rotate(32)" class="nw_pulse">
      <path d="M0-18 L5 0 L2 2 L2 14 L-2 14 L-2 2 L-5 0 Z" fill="none" stroke="#4aa8ff" stroke-width="1.5"/>
      <circle cx="0" cy="18" r="3.5" fill="none" stroke="#4aa8ff" stroke-width="1.4"/>
    </g>
  </g>

  <!-- Processed transparent avatar centerpiece -->
  <g class="nw_art"><g class="nw_flt" mask="url(#nw_pmask)">
    <image x="98" y="88" width="316" height="418" href="data:image/png;base64,{portrait_b64}" preserveAspectRatio="xMidYMid meet"/>
  </g></g>

  <!-- Bottom seal label under portrait -->
  <g transform="translate(256,506)" class="fi" style="animation-delay:.5s">
    <rect x="-132" y="-16" width="264" height="30" rx="15" fill="#0b0d13" fill-opacity=".85" stroke="#ff7a1a" stroke-opacity=".35"/>
    <text class="jbb" x="0" y="3" font-size="10.2" fill="#ffb52e" text-anchor="middle" letter-spacing="1.6">HIDDEN LEAF &#183; AI DIVISION</text>
  </g>

  <!-- RIGHT COLUMN: Heading, Capabilities, 4 Chakra Seals -->
  <g class="fu" style="animation-delay:.15s">
    <text class="jbb" x="520" y="56" font-size="12" fill="#ff7a1a" letter-spacing="2.1">// MY NINJA WAY</text>
    <text class="sg" x="520" y="96" font-size="25.5" fill="#eef1f7" letter-spacing="-.4">Stay curious. Keep building. Never stop evolving.</text>
    <text class="jb" x="520" y="122" font-size="12" fill="#8b93a7">AI Developer &amp; Creative Engineer blending intelligent systems with craft.</text>
  </g>

  {''.join(cap_svg)}

  <!-- Four Animated Chakra Seals -->
  {''.join(seal_svg)}
</g>
<rect x=".75" y=".75" width="1278.5" height="558.5" rx="23.25" fill="none" stroke="url(#nw_edge)" stroke-width="1.5"/>
</svg>"""


# ---------------------------------------------------------------------------
# 3. JUTSU-STACK.SVG (1280 x 560)
# ---------------------------------------------------------------------------
def build_jutsu_stack(fonts_css: str, icons: dict) -> str:
    groups = [
        ("AI & GENERATIVE AI", "#ff7a1a", ["Python", "Gemini", "LangChain", "OpenAI", "Hugging Face", "ChromaDB"]),
        ("DATA & MACHINE LEARNING", "#ffb52e", ["Pandas", "NumPy", "Scikit-learn", "TensorFlow", "SQL", "Power BI", "Tableau"]),
        ("FULL-STACK ENGINEERING", "#4aa8ff", ["React", "Next.js", "TypeScript", "JavaScript", "Node.js", "NestJS", "Tailwind CSS"]),
        ("DATABASES & INFRASTRUCTURE", "#2fd48a", ["PostgreSQL", "SQLite", "Git", "GitHub", "Vercel"]),
    ]

    css_extra = """
.js_chip{animation:js_pop .55s cubic-bezier(.2,.8,.3,1.2) both}
@keyframes js_pop{0%{opacity:0;transform:translateX(-16px) scale(.86)}75%{opacity:1;transform:translateX(2px) scale(1.03)}100%{opacity:1;transform:translateX(0) scale(1)}}
.js_beam{animation:js_flick 4.6s ease-in-out infinite}
@keyframes js_flick{0%,100%{opacity:.52}25%{opacity:.8}55%{opacity:.45}80%{opacity:.75}}
.js_spin{transform-box:fill-box;transform-origin:center;animation:spin 5.5s linear infinite}
.js_spin_rev{transform-box:fill-box;transform-origin:center;animation:spin 8.5s linear infinite reverse}
.js_dust{animation:js_drift 6.8s linear infinite}
@keyframes js_drift{0%{transform:translate(0,0);opacity:0}15%{opacity:.8}85%{opacity:.5}100%{transform:translate(48px,-24px);opacity:0}}
"""

    chips_svg = []
    start_x = 344
    chip_w = 122
    chip_h = 46
    gap_x = 8
    total_chips = sum(len(g[2]) for g in groups)
    cycle_dur = 7.5
    idx_global = 0

    for g_idx, (g_title, g_col, items) in enumerate(groups):
        row_y = 116 + g_idx * 102
        chips_svg.append(
            f'<g class="fi" style="animation-delay:{0.25 + g_idx * 0.12:.2f}s">'
            f'<circle cx="{start_x+4}" cy="{row_y}" r="3" fill="{g_col}"/>'
            f'<text class="jbb" x="{start_x+14}" y="{row_y+4}" font-size="10.2" fill="{g_col}" letter-spacing="1.6">{esc(g_title)}</text>'
            f"</g>"
        )
        cy = row_y + 16
        for c_idx, name in enumerate(items):
            cx = start_x + c_idx * (chip_w + gap_x)
            icon_info = icons[name]
            icol = icon_info["color"]
            inner = icon_info["inner"]
            pop_delay = 0.12 + g_idx * 0.10 + c_idx * 0.05
            glow_begin = 1.0 + (idx_global / total_chips) * cycle_dur
            idx_global += 1

            # Slightly smaller font for longest label so everything fits comfortably
            fs = "10.6" if len(name) >= 11 else "11.5"
            chips_svg.append(
                f'<g class="js_chip" style="animation-delay:{pop_delay:.2f}s">'
                f'<rect x="{cx}" y="{cy}" width="{chip_w}" height="{chip_h}" rx="12" fill="{icol}" fill-opacity=".08"/>'
                f'<rect x="{cx+0.6}" y="{cy+0.6}" width="{chip_w-1.2}" height="{chip_h-1.2}" rx="11.4" fill="none" stroke="{icol}" stroke-opacity=".30">'
                f'<animate attributeName="stroke-opacity" values=".30;.95;.30;.30" keyTimes="0;.06;.18;1" dur="{cycle_dur:.2f}s" begin="{glow_begin:.2f}s" repeatCount="indefinite"/>'
                f'</rect>'
                f'<g transform="translate({cx+18},{cy+chip_h/2:.1f})"><g transform="translate(-9,-9) scale(0.75)" color="{icol}" style="color:{icol}">{inner}</g></g>'
                f'<text class="jb" x="{cx+34}" y="{cy+27}" font-size="{fs}" fill="#eef1f7">{esc(name)}</text>'
                f"</g>"
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 560" width="1280" height="560" role="img" aria-label="Jutsu Arsenal — Tools I Work With">
<!-- Fonts: Space Grotesk & JetBrains Mono (SIL OFL 1.1). Icons: Simple Icons (CC0 1.0) & custom vectors. -->
<title>Jutsu Arsenal — Tools I Work With</title>
<desc>Animated Rasengan chakra sphere illuminating Siddharth Sharma's 25-tool stack across AI &amp; Generative AI, Data &amp; ML, Full-Stack Engineering, and Databases &amp; Infrastructure.</desc>
<defs>
<style>
{fonts_css}
{css_extra}
</style>
<linearGradient id="js_panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171b28"/><stop offset="1" stop-color="#12151f"/></linearGradient>
<linearGradient id="js_edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4aa8ff" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#ffb52e" stop-opacity=".55"/></linearGradient>
<pattern id="js_dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".9" fill="#fff" fill-opacity=".045"/></pattern>
<linearGradient id="js_beamG" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#d8f2ff" stop-opacity=".85"/><stop offset=".16" stop-color="#4aa8ff" stop-opacity=".28"/><stop offset=".65" stop-color="#ffb52e" stop-opacity=".08"/><stop offset="1" stop-color="#ff7a1a" stop-opacity=".01"/>
</linearGradient>
<radialGradient id="js_rasengan">
  <stop offset="0" stop-color="#ffffff" stop-opacity=".98"/>
  <stop offset=".25" stop-color="#9ee6ff" stop-opacity=".88"/>
  <stop offset=".55" stop-color="#4aa8ff" stop-opacity=".45"/>
  <stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/>
</radialGradient>
<filter id="js_softb" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>
<filter id="js_glow"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="js_cardClip"><rect width="1280" height="560" rx="24"/></clipPath>
</defs>

<g clip-path="url(#js_cardClip)">
  <rect width="1280" height="560" fill="url(#js_panel)"/>
  <rect width="1280" height="560" fill="url(#js_dots)"/>

  <!-- Rasengan Chakra Beam illuminating the arsenal -->
  <g class="js_beam">
    <path d="M186 276 L1264 46 L1264 516 Z" fill="url(#js_beamG)"/>
    <path d="M186 276 L1264 140 L1264 420 Z" fill="url(#js_beamG)" opacity=".55" filter="url(#js_softb)"/>
  </g>

  <!-- LEFT: Animated Rasengan Sphere + Shinobi Stance Silhouette -->
  <g transform="translate(176,276)">
    <!-- Outer seal ring -->
    <g class="js_spin_rev">
      <circle r="118" fill="none" stroke="#4aa8ff" stroke-opacity=".24" stroke-width="1.3" stroke-dasharray="16 10 4 10"/>
      <circle r="98" fill="none" stroke="#ffb52e" stroke-opacity=".18" stroke-width="1.1" stroke-dasharray="6 8"/>
    </g>
    <!-- Swirling Rasengan sphere -->
    <circle r="86" fill="url(#js_rasengan)" filter="url(#js_softb)"/>
    <g class="js_spin" filter="url(#js_glow)">
      <ellipse rx="56" ry="22" fill="none" stroke="#9ee6ff" stroke-width="2" stroke-opacity=".85" transform="rotate(24)"/>
      <ellipse rx="56" ry="22" fill="none" stroke="#4aa8ff" stroke-width="2" stroke-opacity=".75" transform="rotate(-36)"/>
      <ellipse rx="54" ry="20" fill="none" stroke="#ffffff" stroke-width="1.4" stroke-opacity=".7" transform="rotate(84)"/>
    </g>
    <g class="js_spin_rev">
      <circle r="40" fill="none" stroke="#d8f2ff" stroke-width="1.6" stroke-dasharray="18 8"/>
      <circle cx="46" cy="0" r="3" fill="#ffb52e"/>
      <circle cx="-46" cy="0" r="2.5" fill="#4aa8ff"/>
    </g>
    <circle r="22" fill="url(#js_rasengan)"/>

    <!-- Stylized shinobi hand / forearm channeling the Rasengan -->
    <path d="M-90 198 L-48 112 Q-28 84 0 76 Q28 74 44 92 L24 128 L-10 198 Z" fill="#0b0d13" fill-opacity=".85" stroke="#4aa8ff" stroke-opacity=".45" stroke-width="1.4"/>
    <path d="M-32 96 Q0 76 34 94" fill="none" stroke="#9ee6ff" stroke-opacity=".65" stroke-width="1.6"/>
  </g>

  <!-- Floating chakra sparks in beam -->
  <circle class="js_dust" cx="420" cy="240" r="1.6" fill="#4aa8ff" opacity="0" style="animation-delay:0s"/>
  <circle class="js_dust" cx="620" cy="340" r="1.4" fill="#ffb52e" opacity="0" style="animation-delay:1.4s"/>
  <circle class="js_dust" cx="840" cy="180" r="1.5" fill="#4aa8ff" opacity="0" style="animation-delay:2.8s"/>
  <circle class="js_dust" cx="1020" cy="310" r="1.3" fill="#ff7a1a" opacity="0" style="animation-delay:4.1s"/>

  <!-- Top left Leaf seal & label -->
  <g transform="translate(56,512)" class="fi" style="animation-delay:.8s">
    {leaf_emblem("#ff7a1a", 0.85, 0.85)}
    <text class="jb" x="20" y="4" font-size="10" fill="#8b93a7" letter-spacing="1.4">CHAKRA NATURE &#183; TOOLS I WORK WITH</text>
  </g>

  <!-- RIGHT: Header & 4 Technology Groups -->
  <g class="fu" style="animation-delay:.15s">
    <text class="jbb" x="344" y="54" font-size="12" fill="#4aa8ff" letter-spacing="2.1">// JUTSU ARSENAL</text>
    <text class="sg" x="344" y="92" font-size="27" fill="#eef1f7" letter-spacing="-.4">Tools I fight with.</text>
  </g>
  <g class="fi" style="animation-delay:.35s">
    <rect x="1032" y="38" width="218" height="28" rx="14" fill="#4aa8ff" fill-opacity=".09" stroke="#4aa8ff" stroke-opacity=".35"/>
    <text class="jbb" x="1141" y="56" font-size="10" fill="#4aa8ff" text-anchor="middle" letter-spacing="1.4">ACTIVE TOOLKIT &#183; 25 TOOLS</text>
  </g>

  {''.join(chips_svg)}
</g>
<rect x=".75" y=".75" width="1278.5" height="558.5" rx="23.25" fill="none" stroke="url(#js_edge)" stroke-width="1.5"/>
</svg>"""


# ---------------------------------------------------------------------------
# 4. NINJA-ID.SVG (1280 x 620)
# ---------------------------------------------------------------------------
def build_ninja_id(fonts_css: str, stats: dict) -> str:
    avatar_b64 = b64_file(PROC / "avatar-front-id.png")

    repos_n = stats["public_repos"]
    stars_n = stats["total_stars"]
    forks_n = stats["total_forks"]
    followers_n = stats["followers"]
    snapshot_label = stats["snapshot_label"]

    css_extra = """
.id_swing{transform-box:view-box;transform-origin:212px -40px;animation:id_drop 2.4s cubic-bezier(.3,1,.5,1) both, id_sway 6.4s ease-in-out 2.4s infinite}
@keyframes id_drop{0%{transform:translateY(-650px)}22%{transform:translateY(0) rotate(0deg)}42%{transform:rotate(3deg)}62%{transform:rotate(-2deg)}80%{transform:rotate(1deg)}100%{transform:rotate(0deg)}}
@keyframes id_sway{0%,100%{transform:rotate(-1.7deg)}50%{transform:rotate(1.7deg)}}
.id_foil{animation:id_foil 6.2s ease-in-out infinite}
@keyframes id_foil{0%{transform:translateX(-340px)}55%,100%{transform:translateX(380px)}}
.id_scan{animation:id_scan 3.4s ease-in-out infinite}
@keyframes id_scan{0%,100%{transform:translateY(0);opacity:.75}50%{transform:translateY(144px);opacity:.95}}
.id_tile{animation:fadeUp .7s cubic-bezier(.2,.8,.2,1) both}
.id_spin{transform-box:fill-box;transform-origin:center;animation:spin 11s linear infinite}
@media (prefers-reduced-motion:reduce){.id_swing,.id_foil,.id_scan,.id_spin{animation:none!important;transform:none!important}}
"""

    def kpi_tile(x: float, val: int, label: str, col: str, ico: str, delay: float) -> str:
        # Discrete count-up animation with static final fallback (opacity=1 on final value)
        steps = [0, max(0, val // 4), max(0, val // 2), max(0, (val * 4) // 5)] if val > 0 else [0]
        dur = 1.9 + delay * 0.4
        if val == 0:
            val_svg = f'<text class="sg" x="{x+18}" y="190" font-size="32" fill="#eef1f7">0</text>'
        else:
            parts = []
            t_start = 0.45
            span = (1.0 - t_start) / len(steps)
            for si, sv in enumerate(steps):
                ks = t_start + si * span
                ke = ks + span
                parts.append(
                    f'<text class="sg" x="{x+18}" y="190" font-size="32" fill="#eef1f7" opacity="0">{sv}'
                    f'<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;{ks:.3f};{ke:.3f}" dur="{dur:.2f}s" fill="freeze"/></text>'
                )
            kf = t_start + len(steps) * span
            if kf >= 0.99:
                kf = 0.92
            parts.append(
                f'<text class="sg" x="{x+18}" y="190" font-size="32" fill="#eef1f7" opacity="1">{val}'
                f'<animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;{kf:.3f}" dur="{dur:.2f}s" fill="freeze"/></text>'
            )
            val_svg = "".join(parts)

        return (
            f'<g class="id_tile" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x}" y="128" width="194" height="92" rx="15" fill="#fff" fill-opacity=".03" stroke="#272e42"/>'
            f'<rect x="{x+18}" y="142" width="22" height="3" rx="1.5" fill="{col}"/>'
            f'<g transform="translate({x+164},158)" color="{col}" style="color:{col}" opacity=".9">{ico}</g>'
            f'{val_svg}'
            f'<text class="jb" x="{x+18}" y="209" font-size="9.6" fill="#8b93a7" letter-spacing="1.4">{label}</text>'
            f"</g>"
        )

    kpis = "".join([
        kpi_tile(418, repos_n, "PUBLIC REPOS", "#ff7a1a", '<path d="M-8-9h11l3 3h5v15h-19z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>', 0.15),
        kpi_tile(626, stars_n, "PUBLIC STARS", "#ffb52e", '<path d="M0-9l2.7 5.6 6.1.8-4.5 4.2 1.2 6L0 4.1-5.5 6.6l1.2-6-4.5-4.2 6.1-.8z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>', 0.25),
        kpi_tile(834, forks_n, "PUBLIC FORKS", "#4aa8ff", '<g fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="-6" cy="-6" r="3"/><circle cx="6" cy="-6" r="3"/><circle cx="0" cy="8" r="3"/><path d="M-6-3v2a4 4 0 0 0 4 4h4a4 4 0 0 0 4-4v-2M0 1v4"/></g>', 0.35),
        kpi_tile(1042, followers_n, "FOLLOWERS", "#2fd48a", '<g fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="0" cy="-4" r="4.5"/><path d="M-8 9a8 8 0 0 1 16 0"/></g>', 0.45),
    ])

    # Top starred repos bar chart (honest real values, zero fabricated numbers)
    featured_order = [
        "AI-Sentinal",
        "Podcast-OS",
        "querymate-ai-business-intelligence",
        "agentic-rag-financial-analyst",
        "EV-Charger-Operations-Platform",
        "SiddSynthh",
    ]
    repo_map = {r["name"]: r for r in stats["repos"]}
    chart_repos = []
    # Prefer highest starred repos first; when tied (e.g. 0 stars), show featured order
    starred = [r for r in stats["repos"] if r["stars"] > 0]
    if starred:
        chart_repos = starred[:6]
    else:
        for name in featured_order:
            if name in repo_map:
                chart_repos.append(repo_map[name])

    max_stars = max((r["stars"] for r in chart_repos), default=0)
    bar_rows = []
    for idx, r in enumerate(chart_repos[:6]):
        ry = 308 + idx * 36
        short_name = r["name"]
        if len(short_name) > 20:
            short_name = short_name[:18] + ".."
        st = r["stars"]
        lang = r.get("language") or "Code"
        if lang == "Jupyter Notebook":
            lang = "Notebook"
        if max_stars > 0 and st > 0:
            bw = max(12.0, (st / max_stars) * 140.0)
            bar_elem = (
                f'<rect x="594" y="{ry-10}" width="{bw:.1f}" height="12" rx="6" fill="url(#id_mbar)">'
                f'<animate attributeName="width" values="0;0;{bw:.1f}" keyTimes="0;.55;1" dur="{2.1+idx*0.12:.2f}s" fill="freeze"/>'
                f"</rect>"
            )
            val_txt = f"{st} &#9733;"
            val_x = 594 + bw + 10
        else:
            # Honest zero-star baseline pulse marker
            bar_elem = (
                f'<rect x="594" y="{ry-10}" width="8" height="12" rx="4" fill="#ff7a1a" fill-opacity=".75">'
                f'<animate attributeName="opacity" values=".35;.95;.35" dur="2.8s" begin="{idx*0.25:.2f}s" repeatCount="indefinite"/>'
                f"</rect>"
            )
            val_txt = f"0 &#9733; &#183; {lang}"
            val_x = 746
        bar_rows.append(
            f'<text class="jb" x="438" y="{ry}" font-size="11" fill="#c3c9d8">{esc(short_name)}</text>'
            f'<rect x="594" y="{ry-10}" width="140" height="12" rx="6" fill="#fff" fill-opacity=".04"/>'
            f'{bar_elem}'
            f'<text class="jb" x="{val_x:.1f}" y="{ry}" font-size="10.2" fill="#8b93a7">{val_txt}</text>'
        )

    # Chakra Natures (all 4 from prompt)
    natures = [
        ("NINJUTSU", "#ff7a1a", "AI agents, LLMs, RAG systems"),
        ("TAIJUTSU", "#4aa8ff", "Full-stack engineering"),
        ("GENJUTSU", "#a78bfa", "Creative interfaces &amp; storytelling"),
        ("SENJUTSU", "#ffb52e", "Data science &amp; experimentation"),
    ]
    nature_svg = []
    for ni, (nt, ncol, ndesc) in enumerate(natures):
        ny = 314 + ni * 56
        nature_svg.append(
            f'<circle cx="922" cy="{ny}" r="3.8" fill="{ncol}"><animate attributeName="opacity" values="1;.25;1" dur="{2.2+ni*0.3:.1f}s" repeatCount="indefinite"/></circle>'
            f'<text class="jbb" x="936" y="{ny+4}" font-size="10" fill="{ncol}" letter-spacing="1.5">{nt}</text>'
            f'<text class="sgm" x="936" y="{ny+22}" font-size="12.2" fill="#eef1f7">{ndesc}</text>'
        )

    # Barcode lines
    widths = [2.4, 1.4, 1.4, 3.2, 1.4, 2.8, 1.4, 3.2, 1.4, 2.2, 1.4, 1.4, 2.4, 2.4, 1.4, 1.4, 3.2, 1.4, 2.2, 1.4, 3.2, 1.4, 2.4, 1.4, 3.2, 1.4, 1.4, 2.4, 3.2, 1.4, 2.4, 3.2]
    bx = 78.0
    barcode = []
    for bw in widths:
        if bx > 246:
            break
        barcode.append(f'<rect x="{bx:.1f}" y="536" width="{bw:.1f}" height="15" fill="#f0e3c4" fill-opacity=".75"/>')
        bx += bw + 2.4

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 620" width="1280" height="620" role="img" aria-label="Shinobi Registration and Mission Dashboard">
<!-- Fonts: Space Grotesk & JetBrains Mono (SIL OFL 1.1). Verified GitHub API snapshot. -->
<title>Shinobi Registration &amp; Mission Dashboard — SiddSynth</title>
<desc>Swinging holographic Shinobi ID badge for Siddharth Sharma (SiddSynth) beside verified GitHub API statistics ({repos_n} repos, {stars_n} stars, {forks_n} forks, {followers_n} followers) and Chakra Nature breakdown.</desc>
<defs>
<style>
{fonts_css}
{css_extra}
</style>
<linearGradient id="id_panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171b28"/><stop offset="1" stop-color="#12151f"/></linearGradient>
<linearGradient id="id_edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#4aa8ff" stop-opacity=".55"/></linearGradient>
<pattern id="id_dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".9" fill="#fff" fill-opacity=".045"/></pattern>
<linearGradient id="id_strapG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8d1f26"/><stop offset=".5" stop-color="#e2383f"/><stop offset="1" stop-color="#8d1f26"/></linearGradient>
<linearGradient id="id_cardbg" x1="0" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="#1b2032"/><stop offset=".55" stop-color="#131722"/><stop offset="1" stop-color="#1c1610"/></linearGradient>
<linearGradient id="id_metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3e7ef"/><stop offset=".45" stop-color="#9aa1b2"/><stop offset=".6" stop-color="#6e7589"/><stop offset="1" stop-color="#b9c0cf"/></linearGradient>
<linearGradient id="id_foilG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff7a1a" stop-opacity="0"/><stop offset=".35" stop-color="#ff7a1a" stop-opacity=".14"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset=".65" stop-color="#4aa8ff" stop-opacity=".14"/><stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/></linearGradient>
<linearGradient id="id_ringG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb52e"/><stop offset=".5" stop-color="#ff7a1a"/><stop offset="1" stop-color="#4aa8ff"/></linearGradient>
<linearGradient id="id_mbar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff7a1a"/><stop offset="1" stop-color="#ffb52e"/></linearGradient>
<linearGradient id="id_scanG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4aa8ff" stop-opacity="0"/><stop offset=".5" stop-color="#22d3ee" stop-opacity=".95"/><stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/></linearGradient>
<filter id="id_shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#000" flood-opacity=".62"/></filter>
<clipPath id="id_cardClip"><rect width="1280" height="620" rx="24"/></clipPath>
<clipPath id="id_badgeClip"><rect x="56" y="142" width="312" height="444" rx="20"/></clipPath>
<clipPath id="id_photoClip"><rect x="148" y="192" width="128" height="150" rx="14"/></clipPath>
</defs>

<g clip-path="url(#id_cardClip)">
  <rect width="1280" height="620" fill="url(#id_panel)"/>
  <rect width="1280" height="620" fill="url(#id_dots)"/>

  <!-- RIGHT: MISSION DASHBOARD -->
  <g class="fu" style="animation-delay:.15s">
    <text class="jbb" x="418" y="54" font-size="12" fill="#ff7a1a" letter-spacing="2.1">// MISSION DASHBOARD</text>
    <text class="sg" x="418" y="94" font-size="27" fill="#eef1f7" letter-spacing="-.4">Stats from the field.</text>
    <g transform="translate(1038,70)">
      <rect x="0" y="-19" width="202" height="28" rx="14" fill="#ffb52e" fill-opacity=".09" stroke="#ffb52e" stroke-opacity=".38"/>
      <circle cx="15" cy="-5" r="3.8" fill="#ffb52e"><animate attributeName="opacity" values="1;.25;1" dur="2.2s" repeatCount="indefinite"/></circle>
      <text class="jbb" x="27" y="-1" font-size="9.2" fill="#ffb52e" letter-spacing="1.0">SNAPSHOT &#183; {snapshot_label}</text>
    </g>
  </g>

  {kpis}

  <!-- Top Repositories Bar Chart -->
  <g class="id_tile" style="animation-delay:0.55s">
    <rect x="418" y="238" width="460" height="346" rx="15" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="jbb" x="438" y="268" font-size="10.5" fill="#8b93a7" letter-spacing="1.6">TOP REPOSITORIES &#183; STARS</text>
    {''.join(bar_rows)}
    <text class="jb" x="438" y="544" font-size="9.4" fill="#8b93a7" opacity=".82">GitHub REST API (type=owner, paginated) &#183; {repos_n} public repos</text>
    <text class="jb" x="438" y="562" font-size="9.4" fill="#8b93a7" opacity=".72">Snapshot: {snapshot_label} &#183; Verified static values</text>
  </g>

  <!-- Chakra Nature Panel -->
  <g class="id_tile" style="animation-delay:0.70s">
    <rect x="896" y="238" width="340" height="346" rx="15" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="jbb" x="918" y="268" font-size="10.5" fill="#8b93a7" letter-spacing="1.6">CHAKRA NATURE</text>
    {''.join(nature_svg)}
    <line x1="918" y1="530" x2="1214" y2="530" stroke="#272e42"/>
    <text class="jb" x="918" y="556" font-size="9.6" fill="#8b93a7">B.Tech CSE (AI) &#183; Graduated June 2026</text>
  </g>

  <!-- LEFT: SWINGING HOLOGRAPHIC SHINOBI ID BADGE -->
  <g class="id_swing">
    <path d="M191 -46 L233 -46 L230 96 L194 96 Z" fill="url(#id_strapG)"/>
    <text class="jbb" font-size="8.2" fill="#f0e3c4" fill-opacity=".92" letter-spacing="2.1" transform="translate(216,-36) rotate(90)">SIDDSYNTH &#183; AI SHINOBI</text>
    <rect x="185" y="92" width="54" height="24" rx="6" fill="url(#id_metal)"/>
    <rect x="199" y="98" width="26" height="7" rx="3.5" fill="#2b3042" fill-opacity=".55"/>
    <circle cx="212" cy="131" r="13" fill="none" stroke="url(#id_metal)" stroke-width="5"/>

    <g filter="url(#id_shadow)">
      <rect x="56" y="142" width="312" height="444" rx="20" fill="url(#id_cardbg)" stroke="url(#id_ringG)" stroke-opacity=".65" stroke-width="1.5"/>
    </g>

    <g clip-path="url(#id_badgeClip)">
      <rect x="56" y="142" width="312" height="444" fill="url(#id_dots)"/>
      <rect x="56" y="142" width="312" height="36" fill="#ff7a1a" fill-opacity=".1"/>
      <g transform="translate(78,160)">{leaf_emblem("#ff7a1a", 0.78, 1.0)}</g>
      <text class="jbb" x="94" y="164" font-size="9.6" fill="#ff7a1a" letter-spacing="1.7">SHINOBI REGISTRATION</text>
      <text class="jb" x="350" y="164" font-size="9.5" fill="#8b93a7" text-anchor="end">ID-2026</text>

      <!-- Portrait Frame with Scanner Line & Orbiting Spark -->
      <rect x="144" y="188" width="136" height="158" rx="16" fill="#0b0d13" stroke="url(#id_ringG)" stroke-opacity=".85" stroke-width="2"/>
      <path id="id_ppath" d="M144 204v126a16 16 0 0 0 16 16h104a16 16 0 0 0 16-16V204a16 16 0 0 0-16-16H160a16 16 0 0 0-16 16z" fill="none"/>
      <circle r="3" fill="#ffb52e"><animateMotion dur="6.5s" repeatCount="indefinite"><mpath href="#id_ppath"/></animateMotion></circle>

      <g clip-path="url(#id_photoClip)">
        <rect x="148" y="192" width="128" height="150" fill="#12151f"/>
        <image x="148" y="192" width="128" height="150" href="data:image/png;base64,{avatar_b64}" preserveAspectRatio="xMidYMin slice"/>
        <!-- Animated scanner beam -->
        <rect class="id_scan" x="148" y="194" width="128" height="3" fill="url(#id_scanG)"/>
      </g>

      <!-- Hidden Leaf Stamp & Shuriken -->
      <g transform="translate(320,232)" opacity=".92">
        <circle r="25" fill="none" stroke="#e2383f" stroke-width="1.8" stroke-opacity=".85"/>
        <circle r="20" fill="#e2383f" fill-opacity=".1"/>
        <text class="jbb" y="-2" text-anchor="middle" font-size="9.5" fill="#e2383f" letter-spacing="1">LEAF</text>
        <text class="sg" y="13" text-anchor="middle" font-size="13" fill="#e2383f">AI</text>
      </g>
      <g transform="translate(102,232)"><g class="id_spin" opacity=".75">{shuriken_glyph("#ffb52e", 0.95, 0.9)}</g></g>

      <!-- Identity Content -->
      <text class="sg" x="212" y="380" font-size="22" fill="#eef1f7" text-anchor="middle">Siddharth Sharma</text>
      <text class="jbb" x="212" y="401" font-size="11" fill="#ff7a1a" text-anchor="middle" letter-spacing="1.6">CODENAME: SIDDSYNTH</text>
      <line x1="78" y1="416" x2="346" y2="416" stroke="#272e42"/>

      <text class="jb" x="78" y="435" font-size="8.6" fill="#8b93a7" letter-spacing="1.4">CLASS</text>
      <text class="sgm" x="78" y="451" font-size="12.5" fill="#eef1f7">AI SHINOBI</text>

      <text class="jb" x="218" y="435" font-size="8.6" fill="#8b93a7" letter-spacing="1.4">BASE</text>
      <text class="sgm" x="218" y="451" font-size="12.5" fill="#eef1f7">Lucknow, India</text>

      <text class="jb" x="78" y="476" font-size="8.6" fill="#8b93a7" letter-spacing="1.4">SPECIALIZATION</text>
      <text class="sgm" x="78" y="492" font-size="12" fill="#eef1f7">Artificial Intelligence</text>

      <text class="jb" x="266" y="476" font-size="8.6" fill="#8b93a7" letter-spacing="1.4">STATUS</text>
      <circle cx="272" cy="488" r="3.8" fill="#2fd48a"><animate attributeName="opacity" values="1;.25;1" dur="1.7s" repeatCount="indefinite"/></circle>
      <text class="jbb" x="282" y="492" font-size="11" fill="#2fd48a" letter-spacing="1">ACTIVE</text>

      <line x1="78" y1="514" x2="346" y2="514" stroke="#272e42"/>
      {''.join(barcode)}
      <text class="jb" x="346" y="548" font-size="9.5" fill="#8b93a7" text-anchor="end">@SiddSynth</text>
      <text class="jb" x="78" y="570" font-size="8.6" fill="#8b93a7" opacity=".75">HOLOGRAPHIC CLEARANCE &#183; KONOHA.AI</text>

      <!-- Holographic foil sweep -->
      <g class="id_foil"><rect x="-64" y="142" width="120" height="444" fill="url(#id_foilG)" transform="skewX(-14)"/></g>
    </g>
  </g>
</g>
<rect x=".75" y=".75" width="1278.5" height="618.5" rx="23.25" fill="none" stroke="url(#id_edge)" stroke-width="1.5"/>
</svg>"""


# ---------------------------------------------------------------------------
# 5. ABOUT-LIFE.SVG (1280 x 480)
# ---------------------------------------------------------------------------
def build_about_life(fonts_css: str) -> str:
    css_extra = """
.al_slide{animation:al_sl 16s cubic-bezier(.2,.8,.2,1) infinite}
@keyframes al_sl{0%{opacity:0;transform:translateX(30px)}4%{opacity:1;transform:translateX(0)}22%{opacity:1;transform:translateX(0)}25%{opacity:0;transform:translateX(-30px)}100%{opacity:0;transform:translateX(-30px)}}
.al_spin{transform-box:fill-box;transform-origin:center;animation:spin 16s linear infinite}
.al_pulse{animation:al_p 3s ease-in-out infinite}
@keyframes al_p{0%,100%{opacity:.45}50%{opacity:.95}}
@media (prefers-reduced-motion:reduce){.al_slide{animation:none!important}.al_slide:first-of-type{opacity:1!important}}
"""

    # 4 Story progress bars across x=500..1224 (4 * 173 + 3 * 10 = 722px)
    bars_svg = []
    for i in range(4):
        bx = 500 + i * 183
        t0 = i * 0.25
        t1 = (i + 1) * 0.25
        if i == 0:
            vals = f"0;173;173"
            kts = f"0;{t1:.2f};1"
        else:
            vals = f"0;0;173;173"
            kts = f"0;{t0:.2f};{t1:.2f};1"
        bars_svg.append(
            f'<rect x="{bx}" y="114" width="173" height="4" rx="2" fill="#fff" fill-opacity=".14"/>'
            f'<rect x="{bx}" y="114" width="0" height="4" rx="2" fill="#ff7a1a">'
            f'<animate attributeName="width" values="{vals}" keyTimes="{kts}" dur="16s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    slides_data = [
        (
            "01 &#183; ANIME &amp; CINEMA",
            "#ff7a1a",
            "Anime &amp; Cinema Storytelling",
            "Frame-by-frame pacing, visual arcs, and unforgettable soundtracks.",
            # Custom vector illustration: Sharingan-inspired cinema reel + Konoha moon & torii
            """
            <rect x="500" y="136" width="724" height="220" rx="16" fill="#0b0d13" stroke="#ff7a1a" stroke-opacity=".28"/>
            <circle cx="862" cy="246" r="82" fill="#ff7a1a" fill-opacity=".08"/>
            <g transform="translate(690,246)">
              <circle r="66" fill="#171b28" stroke="#e2383f" stroke-width="2.5"/>
              <circle r="44" fill="none" stroke="#e2383f" stroke-opacity=".55" stroke-width="1.5"/>
              <circle r="16" fill="#e2383f"/>
              <g class="al_spin">
                <circle cx="0" cy="-44" r="6" fill="#e2383f"/><circle cx="38" cy="22" r="6" fill="#e2383f"/><circle cx="-38" cy="22" r="6" fill="#e2383f"/>
              </g>
            </g>
            <g transform="translate(960,246)" fill="none" stroke="#ffb52e" stroke-width="1.8" stroke-linecap="round">
              <rect x="-110" y="-58" width="220" height="116" rx="10" stroke-opacity=".6"/>
              <path d="M-110 -34h220M-110 34h220" stroke-opacity=".35"/>
              <path d="M-40 16 L0-24 L40 16" stroke="#ff7a1a" stroke-width="2.2"/>
              <circle cx="54" cy="-12" r="14" stroke="#ffb52e" fill="#ffb52e" fill-opacity=".15"/>
              <text class="jbb" x="0" y="50" font-size="9.5" fill="#ffb52e" stroke="none" text-anchor="middle" letter-spacing="2">FRAME BY FRAME</text>
            </g>
            """,
        ),
        (
            "02 &#183; GAMING",
            "#4aa8ff",
            "Gaming &amp; Interactive Worlds",
            "Boss fights, tactical systems, and worlds where curiosity is rewarded.",
            """
            <rect x="500" y="136" width="724" height="220" rx="16" fill="#0b0d13" stroke="#4aa8ff" stroke-opacity=".28"/>
            <g transform="translate(862,246)">
              <path d="M-110 36 Q-122 -28 -68 -42 L68 -42 Q122 -28 110 36 Q102 64 70 46 L42 22 L-42 22 L-70 46 Q-102 64 -110 36 Z" fill="#171b28" stroke="#4aa8ff" stroke-width="2.2"/>
              <path d="M-66 -10v24M-78 2h24" stroke="#eef1f7" stroke-width="4" stroke-linecap="round"/>
              <circle cx="58" cy="-10" r="6" fill="#ff7a1a"/><circle cx="76" cy="2" r="6" fill="#2fd48a"/>
              <circle cx="58" cy="14" r="6" fill="#4aa8ff"/><circle cx="40" cy="2" r="6" fill="#ffb52e"/>
              <rect x="-20" y="-12" width="40" height="14" rx="7" fill="#4aa8ff" fill-opacity=".25" stroke="#4aa8ff"/>
            </g>
            <g transform="translate(610,200)" class="al_pulse" stroke="#4aa8ff" stroke-width="1.5" fill="none">
              <circle r="22" stroke-dasharray="6 4"/><path d="M-28 0h10M18 0h10M0-28v10M0 18v10"/>
            </g>
            <g transform="translate(1110,200)" class="al_pulse" stroke="#ffb52e" stroke-width="1.5" fill="none">
              <polygon points="0,-18 16,12 -16,12"/>
            </g>
            """,
        ),
        (
            "03 &#183; THEATRE &amp; DRAMATICS",
            "#e2383f",
            "Theatre &amp; Udaan Dramatics",
            "Stage lights, character depth, and leading live performances.",
            """
            <rect x="500" y="136" width="724" height="220" rx="16" fill="#0b0d13" stroke="#e2383f" stroke-opacity=".28"/>
            <polygon points="730,136 620,356 840,356" fill="#ffb52e" fill-opacity=".07"/>
            <polygon points="994,136 884,356 1104,356" fill="#e2383f" fill-opacity=".08"/>
            <g transform="translate(765,248)">
              <path d="M-38-44 Q0-52 38-44 L32 20 Q0 52-32 20 Z" fill="#171b28" stroke="#ffb52e" stroke-width="2.2"/>
              <path d="M-16-12 Q-10-18 -4-12 M4-12 Q10-18 16-12" fill="none" stroke="#ffb52e" stroke-width="2.2" stroke-linecap="round"/>
              <path d="M-16 8 Q0 24 16 8" fill="none" stroke="#ffb52e" stroke-width="2.2" stroke-linecap="round"/>
            </g>
            <g transform="translate(958,248)">
              <path d="M-38-44 Q0-52 38-44 L32 20 Q0 52-32 20 Z" fill="#171b28" stroke="#e2383f" stroke-width="2.2"/>
              <circle cx="-12" cy="-12" r="3.5" fill="#e2383f"/><circle cx="12" cy="-12" r="3.5" fill="#e2383f"/>
              <path d="M-14 18 Q0 4 14 18" fill="none" stroke="#e2383f" stroke-width="2.2" stroke-linecap="round"/>
            </g>
            <text class="jbb" x="862" y="336" font-size="10" fill="#ffb52e" text-anchor="middle" letter-spacing="2">UDAAN DRAMATICS SOCIETY</text>
            """,
        ),
        (
            "04 &#183; AI &amp; CREATIVE CONTENT",
            "#2fd48a",
            "AI Tinkering &amp; Storytelling",
            "Turning emerging models and strange ideas into working experiences.",
            """
            <rect x="500" y="136" width="724" height="220" rx="16" fill="#0b0d13" stroke="#2fd48a" stroke-opacity=".28"/>
            <g transform="translate(862,246)" stroke="#2fd48a" stroke-width="1.6" fill="none">
              <line x1="-140" y1="0" x2="-40" y2="-44" stroke-opacity=".5"/>
              <line x1="-140" y1="0" x2="-40" y2="44" stroke-opacity=".5"/>
              <line x1="-40" y1="-44" x2="60" y2="0" stroke="#4aa8ff" stroke-opacity=".6"/>
              <line x1="-40" y1="44" x2="60" y2="0" stroke="#ff7a1a" stroke-opacity=".6"/>
              <line x1="60" y1="0" x2="150" y2="-28" stroke="#ffb52e" stroke-opacity=".7"/>
              <line x1="60" y1="0" x2="150" y2="28" stroke="#2fd48a" stroke-opacity=".7"/>
              <circle cx="-140" cy="0" r="14" fill="#171b28" stroke="#ff7a1a"/>
              <circle cx="-40" cy="-44" r="14" fill="#171b28" stroke="#4aa8ff"/>
              <circle cx="-40" cy="44" r="14" fill="#171b28" stroke="#a78bfa"/>
              <circle cx="60" cy="0" r="20" fill="#171b28" stroke="#2fd48a" stroke-width="2.2"/>
              <circle cx="150" cy="-28" r="12" fill="#171b28" stroke="#ffb52e"/>
              <circle cx="150" cy="28" r="12" fill="#171b28" stroke="#2fd48a"/>
            </g>
            <text class="jbb" x="862" y="336" font-size="10" fill="#2fd48a" text-anchor="middle" letter-spacing="2">CREATIVITY &#215; EMERGING TECH</text>
            """,
        ),
    ]

    slides_svg = []
    for idx, (tag, col, title, cap, art) in enumerate(slides_data):
        delay = idx * 4.0
        init_op = "1" if idx == 0 else "0"
        slides_svg.append(
            f'<g class="al_slide" opacity="{init_op}" style="animation-delay:{delay:.1f}s">'
            f'{art}'
            f'<rect x="500" y="376" width="196" height="24" rx="12" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".42"/>'
            f'<text class="jbb" x="598" y="392" font-size="10" fill="{col}" text-anchor="middle" letter-spacing="1.4">{tag}</text>'
            f'<text class="sg" x="712" y="395" font-size="19" fill="#eef1f7">{title}</text>'
            f'<text class="sgm" x="500" y="426" font-size="13.5" fill="#8b93a7">{cap}</text>'
            f"</g>"
        )

    # Chakra Rings on Left Panel
    rings = [
        ("CURIOSITY", "#ff7a1a", 66, 20.0),
        ("CREATIVITY", "#4aa8ff", 200, 14.0),
        ("STORYTELLING", "#ffb52e", 334, 16.0),
    ]
    rings_svg = []
    for label, col, rx_pos, offset in rings:
        rings_svg.append(
            f'<g transform="translate({rx_pos},404)">'
            f'<circle cx="0" cy="0" r="16" fill="none" stroke="{col}" stroke-opacity=".18" stroke-width="5"/>'
            f'<circle cx="0" cy="0" r="16" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-dasharray="100.5" stroke-dashoffset="{offset}" transform="rotate(-90)">'
            f'<animate attributeName="stroke-dashoffset" values="100.5;{offset};{offset};100.5" keyTimes="0;.2;.9;1" dur="16s" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text class="jb" x="26" y="4" font-size="10.5" fill="#eef1f7">{label}</text>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 480" width="1280" height="480" role="img" aria-label="Beyond the Code — Side Quests and Creative Life">
<!-- Fonts: Space Grotesk & JetBrains Mono (SIL OFL 1.1). Original vector illustrations. -->
<title>Beyond the Code — Side Quests</title>
<desc>Siddharth Sharma's life outside engineering: Anime &amp; Cinema, Gaming, Theatre &amp; Udaan Dramatics, and AI &amp; Creative Storytelling in a synchronized story carousel.</desc>
<defs>
<style>
{fonts_css}
{css_extra}
</style>
<linearGradient id="al_panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171b28"/><stop offset="1" stop-color="#12151f"/></linearGradient>
<linearGradient id="al_edgeL" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#4aa8ff" stop-opacity=".5"/></linearGradient>
<linearGradient id="al_edgeR" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb52e" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#2fd48a" stop-opacity=".5"/></linearGradient>
<pattern id="al_dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".9" fill="#fff" fill-opacity=".045"/></pattern>
<clipPath id="al_clipR"><rect x="470" y="16" width="786" height="448" rx="22"/></clipPath>
</defs>

<!-- LEFT CARD: Dossier -->
<g class="fu" style="animation-delay:.1s">
  <rect x="24" y="16" width="424" height="448" rx="22" fill="url(#al_panel)"/>
  <rect x="24" y="16" width="424" height="448" rx="22" fill="url(#al_dots)"/>
  <rect x="24.75" y="16.75" width="422.5" height="446.5" rx="21.25" fill="none" stroke="url(#al_edgeL)" stroke-width="1.5"/>

  <text class="jbb" x="52" y="58" font-size="12" fill="#ff7a1a" letter-spacing="2.1">// BEYOND THE CODE</text>
  <text class="sg" x="52" y="96" font-size="25" fill="#eef1f7" letter-spacing="-.4">Even shinobi have</text>
  <text class="sg" x="52" y="126" font-size="25" fill="#ffb52e" letter-spacing="-.4">side quests.</text>

  <!-- Background highlights -->
  <g transform="translate(52,158)">
    <rect width="368" height="58" rx="12" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="jbb" x="16" y="23" font-size="9.5" fill="#4aa8ff" letter-spacing="1.4">ACADEMIC TRAINING</text>
    <text class="sgm" x="16" y="43" font-size="13" fill="#eef1f7">B.Tech CSE (AI) &#183; Graduated June 2026</text>
  </g>
  <g transform="translate(52,226)">
    <rect width="368" height="58" rx="12" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="jbb" x="16" y="23" font-size="9.5" fill="#ff7a1a" letter-spacing="1.4">FIELD MISSIONS (INTERNSHIPS)</text>
    <text class="sgm" x="16" y="43" font-size="13" fill="#eef1f7">Excelerate &amp; EcoTech Services</text>
  </g>
  <g transform="translate(52,294)">
    <rect width="368" height="58" rx="12" fill="#fff" fill-opacity=".03" stroke="#272e42"/>
    <text class="jbb" x="16" y="23" font-size="9.5" fill="#e2383f" letter-spacing="1.4">STAGE LEADERSHIP</text>
    <text class="sgm" x="16" y="43" font-size="13" fill="#eef1f7">Udaan Dramatics Society</text>
  </g>

  <text class="jbb" x="52" y="376" font-size="9.5" fill="#8b93a7" letter-spacing="1.5">DAILY CHAKRA RINGS</text>
  {''.join(rings_svg)}
</g>

<!-- RIGHT CARD: Story Carousel -->
<g class="fu" style="animation-delay:.25s">
  <rect x="470" y="16" width="786" height="448" rx="22" fill="url(#al_panel)"/>
  <rect x="470" y="16" width="786" height="448" rx="22" fill="url(#al_dots)"/>
  <rect x="470.75" y="16.75" width="784.5" height="446.5" rx="21.25" fill="none" stroke="url(#al_edgeR)" stroke-width="1.5"/>

  <text class="jbb" x="500" y="58" font-size="12" fill="#ffb52e" letter-spacing="2.1">// SIDE QUEST LOG</text>
  <text class="sg" x="500" y="92" font-size="22" fill="#eef1f7">Stories, stages &amp; late-night experiments</text>
  <text class="jb" x="1224" y="58" font-size="10.5" fill="#8b93a7" text-anchor="end" letter-spacing="1.4">4 QUESTS &#183; AUTO LOOP</text>

  {''.join(bars_svg)}
  <g clip-path="url(#al_clipR)">
    {''.join(slides_svg)}
  </g>
</g>
</svg>"""


# ---------------------------------------------------------------------------
# 6. CONNECT.SVG (1280 x 440)
# ---------------------------------------------------------------------------
def build_connect(fonts_css: str) -> str:
    pointing_b64 = b64_file(PROC / "avatar-pointing-card.png")

    css_extra = """
.cn_card{animation:fadeUp .7s cubic-bezier(.2,.8,.2,1) both}
.cn_arrow{animation:cn_nudge 1.9s ease-in-out infinite}
@keyframes cn_nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(5px)}}
.cn_art{animation:fadeIn 1s ease .15s both}
.cn_flt{animation:cn_flt 7.2s ease-in-out infinite}
@keyframes cn_flt{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.cn_spark{animation:cn_sp 4.5s ease-in-out infinite}
@keyframes cn_sp{0%,100%{opacity:.25;transform:translateY(0)}50%{opacity:.85;transform:translateY(-14px)}}
"""

    cards = [
        (
            "GitHub",
            "SiddSynth",
            "#ff7a1a",
            '<path fill="#eef1f7" d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>',
        ),
        (
            "LinkedIn",
            "in/siddharth633",
            "#4aa8ff",
            '<path fill="#4aa8ff" d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>',
        ),
        (
            "Email",
            "siddharthsharma0633@gmail.com",
            "#e2383f",
            '<path fill="#EA4335" d="M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z"/>',
        ),
        (
            "Portfolio",
            "portfolio-app-normie1.vercel.app",
            "#2fd48a",
            '<g fill="none" stroke="#2fd48a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5a14 14 0 0 1 0 19M12 2.5a14 14 0 0 0 0 19"/></g>',
        ),
    ]

    cards_svg = []
    for i, (title, sub, col, ico) in enumerate(cards):
        col_i = i % 2
        row_i = i // 2
        cx = 540 + col_i * 354
        cy = 148 + row_i * 108
        delay = 0.25 + i * 0.10
        pulse_b = 1.2 + i * 1.4
        sub_fs = "10.2" if len(sub) > 22 else "11.5"
        cards_svg.append(
            f'<g class="cn_card" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{cx}" y="{cy}" width="338" height="92" rx="16" fill="#fff" fill-opacity=".03" stroke="#272e42"/>'
            f'<rect x="{cx}" y="{cy}" width="338" height="92" rx="16" fill="none" stroke="{col}" stroke-opacity="0">'
            f'<animate attributeName="stroke-opacity" values="0;.78;0;0" keyTimes="0;.07;.22;1" dur="7.2s" begin="{pulse_b:.1f}s" repeatCount="indefinite"/>'
            f"</rect>"
            f'<rect x="{cx+16}" y="{cy+23}" width="46" height="46" rx="13" fill="{col}" fill-opacity=".13"/>'
            f'<g transform="translate({cx+27},{cy+34})">{ico}</g>'
            f'<text class="sg" x="{cx+76}" y="{cy+41}" font-size="16" fill="#eef1f7">{esc(title)}</text>'
            f'<text class="jb" x="{cx+76}" y="{cy+62}" font-size="{sub_fs}" fill="#8b93a7">{esc(sub)}</text>'
            f'<g transform="translate({cx+310},{cy+46})"><g class="cn_arrow" style="animation-delay:{i*0.2:.1f}s">'
            f'<path d="M-6 0h12M2-5l5 5-5 5" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            f"</g></g></g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 440" width="1280" height="440" role="img" aria-label="Join the Squad — Connect with SiddSynth">
<!-- Fonts: Space Grotesk & JetBrains Mono (SIL OFL 1.1). -->
<title>Join the Squad — Connect with SiddSynth</title>
<desc>Siddharth Sharma's full-body cartoon avatar winking and pointing toward the @SiddSynth neon sign and connection cards for GitHub, LinkedIn, Email, and Portfolio.</desc>
<defs>
<style>
{fonts_css}
{css_extra}
</style>
<linearGradient id="cn_panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171b28"/><stop offset="1" stop-color="#12151f"/></linearGradient>
<linearGradient id="cn_edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".55"/><stop offset=".5" stop-color="#272e42"/><stop offset="1" stop-color="#a78bfa" stop-opacity=".55"/></linearGradient>
<pattern id="cn_dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r=".9" fill="#fff" fill-opacity=".045"/></pattern>
<radialGradient id="cn_glow"><stop offset="0" stop-color="#a78bfa" stop-opacity=".26"/><stop offset=".55" stop-color="#22d3ee" stop-opacity=".14"/><stop offset="1" stop-color="#0b0d13" stop-opacity="0"/></radialGradient>
<filter id="cn_b50" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
<clipPath id="cn_cardClip"><rect width="1280" height="440" rx="24"/></clipPath>
</defs>

<g clip-path="url(#cn_cardClip)">
  <rect width="1280" height="440" fill="url(#cn_panel)"/>
  <rect width="1280" height="440" fill="url(#cn_dots)"/>
  <circle cx="275" cy="225" r="220" fill="url(#cn_glow)" filter="url(#cn_b50)"/>

  <!-- Subtle leaf emblem -->
  <g transform="translate(1200,72)" opacity=".2">{leaf_emblem("#ff7a1a", 2.0, 1.0)}</g>

  <!-- Chakra particles around avatar -->
  <circle class="cn_spark" cx="90" cy="310" r="2.5" fill="#ff7a1a" style="animation-delay:0s"/>
  <circle class="cn_spark" cx="430" cy="120" r="2.2" fill="#22d3ee" style="animation-delay:1.1s"/>
  <circle class="cn_spark" cx="460" cy="330" r="2.0" fill="#ffb52e" style="animation-delay:2.2s"/>
  <circle class="cn_spark" cx="120" cy="95" r="1.8" fill="#a78bfa" style="animation-delay:3.0s"/>

  <!-- Processed Full-Body Sticker Avatar pointing toward cards -->
  <g class="cn_art"><g class="cn_flt">
    <image x="72" y="16" width="380" height="414" href="data:image/png;base64,{pointing_b64}" preserveAspectRatio="xMidYMid meet"/>
  </g></g>

  <!-- RIGHT COLUMN -->
  <g class="fu" style="animation-delay:.25s">
    <text class="jbb" x="540" y="72" font-size="12" fill="#ff7a1a" letter-spacing="2.1">// JOIN THE SQUAD</text>
    <text class="sg" x="540" y="114" font-size="28" fill="#eef1f7" letter-spacing="-.4">Let's build something legendary.</text>
  </g>

  {''.join(cards_svg)}

  <text class="jb fi" x="540" y="402" font-size="12.5" fill="#8b93a7" style="animation-delay:0.8s">
    <tspan fill="#ff7a1a">&#9670; </tspan><tspan fill="#eef1f7">Stay curious. Keep building. Believe it.</tspan>
  </text>
</g>
<rect x=".75" y=".75" width="1278.5" height="438.5" rx="23.25" fill="none" stroke="url(#cn_edge)" stroke-width="1.5"/>
</svg>"""


# ---------------------------------------------------------------------------
# 7. ANIMATED DIVIDERS
# ---------------------------------------------------------------------------
def build_dividers(fonts_css: str) -> tuple[str, str]:
    # Divider 1: Shinobi kunai + drifting Hidden Leaf symbols + pulsing chakra orb
    d1 = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 56" width="560" height="56" role="img" aria-label="Animated shinobi chakra divider">
<title>Shinobi Chakra Divider</title>
<defs>
<style>
{fonts_css}
.dv1_spin{{transform-box:fill-box;transform-origin:center;animation:spin 4.5s linear infinite}}
.dv1_bob{{animation:dv1_b 2.8s ease-in-out infinite}}
@keyframes dv1_b{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
.dv1_run{{animation:dv1_r 4.2s linear infinite}}
@keyframes dv1_r{{0%{{transform:translateX(-30px);opacity:0}}15%{{opacity:1}}85%{{opacity:1}}100%{{transform:translateX(230px);opacity:0}}}}
</style>
<linearGradient id="dv1_lineL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff7a1a" stop-opacity="0"/><stop offset="1" stop-color="#ff7a1a" stop-opacity=".75"/></linearGradient>
<linearGradient id="dv1_lineR" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4aa8ff" stop-opacity=".75"/><stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/></linearGradient>
<radialGradient id="dv1_orb"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#4aa8ff"/><stop offset="1" stop-color="#4aa8ff" stop-opacity="0"/></radialGradient>
</defs>
<rect x="24" y="27" width="190" height="2" rx="1" fill="url(#dv1_lineL)"/>
<rect x="346" y="27" width="190" height="2" rx="1" fill="url(#dv1_lineR)"/>
<g transform="translate(234,28)"><g class="dv1_spin">{shuriken_glyph("#ff7a1a", 0.85, 0.9)}</g></g>
<g transform="translate(280,28)"><g class="dv1_bob">
  <circle r="15" fill="url(#dv1_orb)" opacity=".55"/>
  <circle r="8" fill="none" stroke="#ffb52e" stroke-width="1.4" stroke-dasharray="4 3"/>
  {leaf_emblem("#ff7a1a", 0.72, 1.0)}
</g></g>
<g transform="translate(326,28)"><g class="dv1_spin">{shuriken_glyph("#4aa8ff", 0.85, 0.9)}</g></g>
<circle class="dv1_run" cx="160" cy="28" r="2.2" fill="#ffb52e" opacity="0"/>
<circle class="dv1_run" cx="180" cy="28" r="1.8" fill="#4aa8ff" opacity="0" style="animation-delay:1.8s"/>
</svg>"""

    # Divider 2: Animated mission scroll + Rasengan pulse
    d2 = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 56" width="560" height="56" role="img" aria-label="Animated chakra scroll divider">
<title>Chakra Scroll Divider</title>
<defs>
<style>
{fonts_css}
.dv2_spin{{transform-box:fill-box;transform-origin:center;animation:spin 6s linear infinite reverse}}
.dv2_pulse{{animation:dv2_p 2.4s ease-in-out infinite}}
@keyframes dv2_p{{0%,100%{{opacity:.45;transform:scale(.94)}}50%{{opacity:1;transform:scale(1.06)}}}}
</style>
<linearGradient id="dv2_lL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffb52e" stop-opacity="0"/><stop offset="1" stop-color="#ffb52e" stop-opacity=".7"/></linearGradient>
<linearGradient id="dv2_lR" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff7a1a" stop-opacity=".7"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></linearGradient>
</defs>
<rect x="24" y="27" width="180" height="2" rx="1" fill="url(#dv2_lL)"/>
<rect x="356" y="27" width="180" height="2" rx="1" fill="url(#dv2_lR)"/>
<g transform="translate(280,28)">
  <rect x="-46" y="-12" width="92" height="24" rx="4" fill="#171b28" stroke="#ffb52e" stroke-opacity=".65" stroke-width="1.4"/>
  <rect x="-52" y="-15" width="8" height="30" rx="3" fill="#ff7a1a"/>
  <rect x="44" y="-15" width="8" height="30" rx="3" fill="#ff7a1a"/>
  <text class="jbb" x="0" y="3.5" font-size="8.5" fill="#ffb52e" text-anchor="middle" letter-spacing="1.6">CHAKRA &#183; FLOW</text>
</g>
<g transform="translate(212,28)"><g class="dv2_spin">{shuriken_glyph("#ffb52e", 0.72, 0.85)}</g></g>
<g transform="translate(348,28)"><g class="dv2_spin">{shuriken_glyph("#ff7a1a", 0.72, 0.85)}</g></g>
</svg>"""
    return d1, d2


def main() -> None:
    fonts_css = load_fonts_css(include_sg=True)
    div_fonts_css = load_fonts_css(include_sg=False)
    stats = load_stats()
    icons = load_icons()

    outputs = {
        ROOT / "hero.svg": build_hero(fonts_css, stats),
        ROOT / "ninja-way.svg": build_ninja_way(fonts_css),
        ROOT / "jutsu-stack.svg": build_jutsu_stack(fonts_css, icons),
        ROOT / "ninja-id.svg": build_ninja_id(fonts_css, stats),
        ROOT / "about-life.svg": build_about_life(fonts_css),
        ROOT / "connect.svg": build_connect(fonts_css),
    }

    DIVIDERS_DIR.mkdir(parents=True, exist_ok=True)
    d1, d2 = build_dividers(div_fonts_css)
    outputs[DIVIDERS_DIR / "shinobi-divider.svg"] = d1
    outputs[DIVIDERS_DIR / "chakra-divider.svg"] = d2

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        kb = path.stat().st_size / 1024
        print(f"Wrote {path.relative_to(ROOT)} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
