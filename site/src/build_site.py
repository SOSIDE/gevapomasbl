"""Construit le site statique de GEVAPOM ASBL.

    python site/src/build_site.py

Ecrit les pages HTML dans site/ et les illustrations dans site/assets/img/. En-tete et pied de page
sont communs a toutes les pages (LAYOUT). Les illustrations reprennent la silhouette de l'embleme
(branding/generate.py) ; elles peuvent etre remplacees par de vraies photos de terrain : il suffit de
changer le chemin de l'image dans la page concernee.
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
ROOT = SITE.parent
IMG = SITE / "assets" / "img"

_spec = importlib.util.spec_from_file_location("brand", ROOT / "branding" / "generate.py")
brand = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(brand)

ORG_MAIL = "gevapomeasbl@gmail.com"
TEL1, TEL1_LINK = "+243 997 758 001", "+243997758001"
TEL2, TEL2_LINK = "+243 813 512 900", "+243813512900"


# ============================================================================ Illustrations

def figure(x: float, y: float, h: float, color: str = "#FFFFFF", heart: bool = True) -> str:
    """Silhouette de l'embleme (mere et enfant). (x, y) = pied, h = hauteur."""
    s = h / 560
    shapes = [sh for sh in brand.glyph() if heart or brand._color(sh) != brand.AMBER]
    body = "".join(brand._svg_shape(sh, color if brand._color(sh) == brand.WHITE else None) for sh in shapes)
    return f'<g transform="translate({x - 560 * s:.1f} {y - 800 * s:.1f}) scale({s:.4f})">{body}</g>'


def kid(x: float, y: float, h: float, color: str, bag: str | None = None) -> str:
    s = h / 100
    parts = [f'<circle cx="0" cy="-86" r="13" fill="{color}"/>',
             f'<path d="M-14 -70 h28 l6 44 h-40 z" fill="{color}"/>',
             f'<rect x="-11" y="-28" width="8" height="28" rx="4" fill="{color}"/>',
             f'<rect x="3" y="-28" width="8" height="28" rx="4" fill="{color}"/>']
    if bag:
        parts.insert(0, f'<rect x="-24" y="-68" width="14" height="30" rx="5" fill="{bag}"/>')
    return f'<g transform="translate({x} {y}) scale({s:.3f})">{"".join(parts)}</g>'


def school(x: float, y: float, w: float, wall="#FFFFFF", roof="#D0E7FF", accent="#FFB224") -> str:
    h = w * 0.42
    win = "".join(f'<rect x="{x + w * (0.12 + i * 0.2):.0f}" y="{y - h * 0.62:.0f}" width="{w * 0.1:.0f}" height="{h * 0.28:.0f}" rx="3" fill="#7FB8EA"/>' for i in range(4) if i != 2)
    return (f'<polygon points="{x - 10},{y - h} {x + w / 2},{y - h - w * 0.2} {x + w + 10},{y - h}" fill="{roof}"/>'
            f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wall}"/>{win}'
            f'<rect x="{x + w * 0.48:.0f}" y="{y - h * 0.55:.0f}" width="{w * 0.14:.0f}" height="{h * 0.55:.0f}" rx="3" fill="#0B5FB0"/>'
            f'<line x1="{x + w + 30}" y1="{y}" x2="{x + w + 30}" y2="{y - h * 2}" stroke="{wall}" stroke-width="4"/>'
            f'<path d="M{x + w + 32} {y - h * 2} h{w * 0.22:.0f} l-10 {h * 0.18:.0f} l10 {h * 0.18:.0f} h-{w * 0.22:.0f} z" fill="{accent}"/>')


def house(x, y, w, wall="#E6F2FD", roof="#FFFFFF"):
    h = w * 0.6
    return (f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wall}"/>'
            f'<polygon points="{x - 4},{y - h} {x + w / 2},{y - h - w * 0.45} {x + w + 4},{y - h}" fill="{roof}"/>'
            f'<rect x="{x + w * 0.4:.0f}" y="{y - h * 0.55:.0f}" width="{w * 0.22:.0f}" height="{h * 0.55:.0f}" fill="#0B5FB0"/>')


def sky_defs(pid: str, dusk: bool = False) -> str:
    stops = (('0', '#062F61'), ('.55', '#0B4F9C'), ('.85', '#2E7DC9'), ('1', '#F7B850')) if dusk else \
            (('0', '#0A3F80'), ('.45', '#2A86D6'), ('.8', '#8CC8F0'), ('1', '#FFD58A'))
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return (f'<linearGradient id="{pid}-sky" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient>'
            f'<linearGradient id="{pid}-lake" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3E9BE0"/><stop offset="1" stop-color="#0B4F9C"/></linearGradient>'
            f'<radialGradient id="{pid}-glow"><stop offset="0" stop-color="#FFE2A3" stop-opacity=".95"/><stop offset="1" stop-color="#FFE2A3" stop-opacity="0"/></radialGradient>')


def hero_svg() -> str:
    W, H = 1600, 900
    sun_x, sun_y = 1060, 560
    refl = "".join(
        f'<rect x="{sun_x - (110 - i * 12)}" y="{648 + i * 18}" width="{(110 - i * 12) * 2}" height="6" rx="3" fill="#FFC44D" opacity="{0.8 - i * 0.09:.2f}"/>'
        for i in range(7))
    waves = "".join(
        f'<path d="M{x} {y} q 30 -10 60 0 t 60 0" fill="none" stroke="#FFFFFF" stroke-opacity=".22" stroke-width="3" stroke-linecap="round"/>'
        for x, y in ((120, 700), (320, 760), (560, 720), (200, 830), (700, 800), (460, 860), (860, 690)))
    houses = "".join(house(x, y, 44) for x, y in ((1420, 712), (1490, 706), (1545, 716)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Illustration : lever du soleil sur le lac Kivu, une mère portant son enfant devant une école">
<defs>{sky_defs("h")}</defs>
<rect width="{W}" height="{H}" fill="url(#h-sky)"/>
<circle cx="{sun_x}" cy="{sun_y}" r="430" fill="url(#h-glow)"/>
<circle cx="{sun_x}" cy="{sun_y}" r="92" fill="#FFC44D"/>
<path d="M0 560 C 200 470 380 500 560 545 S 900 470 1120 535 S 1450 470 1600 515 V 650 H 0 Z" fill="#5DA3DF" opacity=".75"/>
<path d="M0 610 C 160 560 300 575 470 612 S 760 590 900 628 V 650 H 0 Z" fill="#3F8BD0"/>
<rect y="630" width="{W}" height="{H - 630}" fill="url(#h-lake)"/>
{refl}{waves}
<path d="M820 900 C 960 760 1150 705 1600 690 V 900 Z" fill="#0E5BA8"/>
{school(1180, 715, 150)}
{houses}
<path d="M980 900 C 1140 820 1360 795 1600 795 V 900 Z" fill="#0A3F7E"/>
{figure(1120, 840, 170)}
{kid(1270, 838, 74, "#FFFFFF", "#FFB224")}
{kid(1320, 836, 64, "#D0E7FF", "#FFB224")}
</svg>
'''


def scene(kind: str) -> str:
    """Illustrations des cartes (800x500)."""
    W, H = 800, 500
    pid = kind[:3]
    dusk = kind == "energie"
    base = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{{label}}">'
            f'<defs>{sky_defs(pid, dusk)}</defs><rect width="{W}" height="{H}" fill="url(#{pid}-sky)"/>')
    hills = (f'<path d="M0 330 C 150 270 300 300 430 320 S 680 280 800 300 V 500 H 0 Z" fill="#5DA3DF" opacity=".8"/>'
             f'<path d="M0 400 C 180 340 420 350 800 390 V 500 H 0 Z" fill="#1F74C2"/>')
    ground = '<path d="M0 440 C 250 410 520 415 800 430 V 500 H 0 Z" fill="#0A3F7E"/>'
    label, body = "", ""
    if kind == "education":
        label = "Illustration : une école et des élèves"
        body = (f'<circle cx="640" cy="190" r="60" fill="#FFC44D"/>{hills}{school(250, 420, 260)}{ground}'
                f'{kid(170, 470, 80, "#FFFFFF", "#FFB224")}{kid(115, 468, 66, "#D0E7FF", "#FFB224")}{kid(600, 470, 76, "#FFFFFF", "#FFB224")}')
    elif kind == "paix":
        label = "Illustration : des membres de la communauté réunis"
        people = "".join(
            f'<g transform="translate({x} 450)"><circle cx="0" cy="-118" r="22" fill="{c}"/><path d="M-30 -92 h60 l14 92 h-88 z" fill="{c}"/></g>'
            for x, c in ((240, "#FFFFFF"), (330, "#D0E7FF"), (420, "#FFFFFF"), (510, "#D0E7FF"), (600, "#FFFFFF")))
        arms = '<path d="M260 380 Q 285 395 310 380 M350 380 Q 375 395 400 380 M440 380 Q 465 395 490 380 M530 380 Q 555 395 580 380" stroke="#FFFFFF" stroke-width="12" fill="none" stroke-linecap="round"/>'
        body = f'<circle cx="420" cy="230" r="70" fill="#FFC44D"/>{hills}{ground}{people}{arms}'
    elif kind == "agriculture":
        label = "Illustration : des champs cultivés et de jeunes plants"
        rows = "".join(f'<path d="M{x} 500 L {400 + (x - 400) * 0.25:.0f} 360" stroke="#2E8B57" stroke-width="10" stroke-linecap="round"/>' for x in range(-200, 1001, 100))
        plants = "".join(
            f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0 V -40" stroke="#6FD08C" stroke-width="6"/><path d="M0 -26 C -28 -44 -40 -24 -40 -18 C -24 -14 -8 -18 0 -26 Z M0 -34 C 26 -56 40 -36 40 -30 C 22 -24 8 -28 0 -34 Z" fill="#6FD08C"/></g>'
            for x, y, s in ((150, 480, 1.4), (300, 470, 1.1), (520, 478, 1.3), (660, 470, 1.0), (420, 455, .8)))
        body = (f'<circle cx="180" cy="170" r="64" fill="#FFC44D"/>{hills}<path d="M0 360 H 800 V 500 H 0 Z" fill="#3D7F3A"/>{rows}{plants}'
                f'{figure(700, 470, 150, heart=False)}')
    elif kind == "energie":
        label = "Illustration : un lampadaire solaire éclairant une rue de nuit"
        stars = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity=".8"/>' for x, y, r in ((80, 60, 2), (210, 110, 1.5), (330, 50, 2), (520, 90, 1.5), (700, 60, 2), (610, 150, 1.2), (150, 190, 1.2)))
        lamp = ('<radialGradient id="ene-light" cx="0.5" cy="0"><stop offset="0" stop-color="#FFE7A8" stop-opacity=".85"/><stop offset="1" stop-color="#FFE7A8" stop-opacity="0"/></radialGradient>'
                '<polygon points="470,200 330,470 610,470" fill="url(#ene-light)"/>'
                '<rect x="462" y="150" width="10" height="320" fill="#D0E7FF"/>'
                '<path d="M467 170 h-40" stroke="#D0E7FF" stroke-width="8" stroke-linecap="round"/>'
                '<rect x="400" y="118" width="120" height="30" rx="4" fill="#123E73" stroke="#9CC9F2" stroke-width="3" transform="rotate(-12 460 133)"/>'
                '<path d="M420 130 l100 -20 M430 142 l100 -20" stroke="#9CC9F2" stroke-width="1.5" transform="rotate(0)"/>'
                '<ellipse cx="427" cy="178" rx="18" ry="8" fill="#FFE7A8"/>')
        body = f'{stars}{hills}{ground}{lamp}{house(110, 440, 70)}{house(620, 440, 80)}{figure(300, 470, 130, heart=False)}'
    elif kind == "jeunesse":
        label = "Illustration : un ordinateur portable affichant du code"
        code = "".join(f'<rect x="{285 + dx}" y="{205 + i * 22}" width="{w}" height="9" rx="4" fill="{c}"/>' for i, (dx, w, c) in enumerate(((0, 120, "#FFB224"), (20, 160, "#9CC9F2"), (20, 110, "#FFFFFF"), (40, 140, "#9CC9F2"), (20, 90, "#6FD08C"), (0, 60, "#FFB224"))))
        body = (f'<circle cx="650" cy="150" r="56" fill="#FFC44D"/>{hills}{ground}'
                f'<rect x="255" y="175" width="290" height="185" rx="12" fill="#0A2540" stroke="#D0E7FF" stroke-width="8"/>{code}'
                f'<path d="M205 372 h390 l-30 28 h-330 z" fill="#D0E7FF"/>')
    elif kind == "menages":
        label = "Illustration : une famille devant sa maison"
        body = (f'<circle cx="610" cy="170" r="62" fill="#FFC44D"/>{hills}{ground}{house(470, 440, 150)}'
                f'{figure(300, 470, 210)}{kid(420, 470, 80, "#D0E7FF", None)}')
    elif kind == "numerique":
        label = "Illustration : une tablette affichant la carte des écoles"
        pins = "".join(f'<g transform="translate({x} {y})"><path d="M0 0 C -14 -16 -14 -30 0 -30 C 14 -30 14 -16 0 0 Z" fill="{c}"/><circle cx="0" cy="-20" r="5" fill="#FFFFFF"/></g>'
                       for x, y, c in ((330, 250, "#FFB224"), (400, 300, "#FFB224"), (470, 230, "#FFB224"), (520, 320, "#FFB224"), (370, 345, "#FFB224")))
        body = (f'<circle cx="660" cy="130" r="54" fill="#FFC44D"/>{hills}{ground}'
                f'<rect x="230" y="120" width="340" height="270" rx="22" fill="#0A2540"/>'
                f'<rect x="248" y="138" width="304" height="234" rx="10" fill="#DDEFFC"/>'
                f'<path d="M248 300 C 320 260 380 330 450 280 S 552 270 552 270 V 372 H 248 Z" fill="#9CC9F2"/>'
                f'<path d="M300 170 C 340 200 420 160 480 210 S 520 260 540 250" stroke="#7FB8EA" stroke-width="5" fill="none" stroke-dasharray="10 8"/>'
                f'{pins}<rect x="262" y="150" width="120" height="16" rx="8" fill="#FFFFFF"/>'
                f'{figure(660, 470, 170, heart=False)}')
    return base.replace("{label}", label) + body + "</svg>\n"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print("ecrit", path.relative_to(ROOT))


# ============================================================================ Gabarit

ICONS = {
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-7-6.1-7-11.5A7 7 0 0 1 19 9.5C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/></svg>',
    "tablet": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M11 18h2"/></svg>',
    "map": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/></svg>',
    "qr": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3M21 14v.01M17 21h4v-4M14 18v3"/></svg>',
    "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="7" r="4"/><path d="M2 21v-1a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v1"/><path d="M16 3.1a4 4 0 0 1 0 7.8M22 21v-1a6 6 0 0 0-4-5.7"/></svg>',
    "scale": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M5 21h14M6 7h12M6 7l-3 7a3 3 0 0 0 6 0zM18 7l-3 7a3 3 0 0 0 6 0z"/></svg>',
    "eye": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    "leaf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 4 13c0-6 7-10 16-10 0 9-4 16-9 17z"/><path d="M4 21c3-6 7-9 11-11"/></svg>',
    "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/></svg>',
}

NAV = [("index.html", "Accueil"), ("a-propos.html", "Qui sommes-nous"), ("nos-actions.html", "Nos actions"),
       ("edu-control.html", "EDU-CONTROL"), ("agir.html", "Agir avec nous")]

LAYOUT = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%%TITLE%%</title>
<meta name="description" content="%%DESC%%">
<meta name="theme-color" content="#0B5FB0">
<meta property="og:type" content="website">
<meta property="og:title" content="%%TITLE%%">
<meta property="og:description" content="%%DESC%%">
<meta property="og:image" content="assets/brand/partage.png">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" href="assets/brand/embleme.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/brand/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<div class="topbar">
  <div class="container">
    <span class="tagline">Bukavu · Sud-Kivu · République Démocratique du Congo</span>
    <div class="links">
      <a href="mailto:%%MAIL%%">%%MAIL%%</a>
      <a href="tel:%%TEL1L%%">%%TEL1%%</a>
    </div>
  </div>
</div>
<header class="site-header">
  <div class="container">
    <a class="brand" href="index.html" aria-label="GEVAPOM ASBL, retour à l'accueil"><img src="assets/brand/logo.svg" alt="GEVAPOM — Groupe Engagé pour les Valeurs Positives des Ménages" width="203" height="56"></a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="Ouvrir le menu">%%MENU%%</button>
    <nav id="nav" class="nav" aria-label="Navigation principale">
%%NAV%%
      <a class="btn btn-donate" href="agir.html#don">Faire un don</a>
    </nav>
  </div>
</header>
<main id="contenu">
%%BODY%%
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <div class="footer-logo"><img src="assets/brand/logo-sombre.svg" alt="GEVAPOM ASBL" width="232" height="64"></div>
        <p>Groupe Engagé pour les Valeurs Positives des Ménages. Association sans but lucratif au service des familles et des communautés du Sud-Kivu depuis 2003.</p>
      </div>
      <div>
        <h4>Découvrir</h4>
        <ul>
          <li><a href="a-propos.html">Qui sommes-nous</a></li>
          <li><a href="nos-actions.html">Nos actions</a></li>
          <li><a href="index.html#realisations">Nos réalisations</a></li>
          <li><a href="edu-control.html">Projet EDU-CONTROL</a></li>
        </ul>
      </div>
      <div>
        <h4>Agir</h4>
        <ul>
          <li><a href="agir.html#don">Faire un don</a></li>
          <li><a href="agir.html#partenariat">Devenir partenaire</a></li>
          <li><a href="agir.html#engager">S'engager</a></li>
          <li><a href="agir.html#contact">Nous écrire</a></li>
        </ul>
      </div>
      <div>
        <h4>Contact</h4>
        <ul>
          <li>Av. Kibombo n°031 (après CERUKI/ISP)<br>Bukavu, Sud-Kivu, RD Congo</li>
          <li><a href="tel:%%TEL1L%%">%%TEL1%%</a> · <a href="tel:%%TEL2L%%">%%TEL2%%</a></li>
          <li><a href="mailto:%%MAIL%%">%%MAIL%%</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© <span id="year">2026</span> GEVAPOM ASBL · Enregistrée F.92/14.769 · Autorisation de fonctionnement N°01/332/CAB/GOUPRO-SK/2009</span>
      <span><a href="a-propos.html#transparence">Transparence et politiques</a></span>
    </div>
  </div>
</footer>
<script src="assets/js/main.js" defer></script>
</body>
</html>
"""


def page(filename: str, title: str, desc: str, body: str) -> None:
    nav = "\n".join(
        f'      <a href="{href}"{" aria-current=\"page\"" if href == filename else ""}>{label}</a>' for href, label in NAV)
    html = (LAYOUT.replace("%%TITLE%%", title).replace("%%DESC%%", desc).replace("%%NAV%%", nav)
            .replace("%%MENU%%", ICONS["menu"]).replace("%%MAIL%%", ORG_MAIL)
            .replace("%%TEL1%%", TEL1).replace("%%TEL1L%%", TEL1_LINK).replace("%%TEL2%%", TEL2).replace("%%TEL2L%%", TEL2_LINK)
            .replace("%%BODY%%", body.strip()))
    write(SITE / filename, html)


def page_hero(crumb: str, kicker: str, title: str, lead: str) -> str:
    return f"""
<section class="page-hero">
  <img class="emblem-bg" src="assets/brand/embleme-blanc.svg" alt="">
  <div class="container">
    <div class="crumbs"><a href="index.html">Accueil</a> / {crumb}</div>
    <span class="eyebrow">{kicker}</span>
    <h1>{title}</h1>
    <p>{lead}</p>
  </div>
</section>"""


DOMAINS = [
    ("education", "education", "Éducation et numérique", "Moderniser la gestion des écoles et la gouvernance éducative pour un enseignement de qualité."),
    ("paix", "paix", "Cohésion sociale et paix", "Rapprocher les communautés, prévenir les conflits et promouvoir le dialogue."),
    ("agriculture", "agriculture", "Sécurité alimentaire et relèvement", "Appuyer les ménages vulnérables avec des semences, des outils et un accompagnement."),
    ("energie", "energie", "Énergie et infrastructures communautaires", "Éclairer et équiper les quartiers pour plus de sécurité et d’activité économique."),
    ("jeunesse", "jeunesse", "Jeunesse et entrepreneuriat", "Accompagner les jeunes diplômés vers l’emploi grâce aux métiers du numérique."),
    ("menages", "menages", "Familles et valeurs positives", "Renforcer les ménages, premier lieu de transmission des valeurs et de la protection de l’enfant."),
]

CTA_BAND = """
<section class="cta-band">
  <div class="container">
    <div>
      <h2>Ensemble, changeons le quotidien des familles du Sud-Kivu.</h2>
      <p>Chaque contribution, financière ou en compétences, compte.</p>
    </div>
    <a class="btn btn-primary" href="agir.html">Agir avec nous</a>
  </div>
</section>"""


# ============================================================================ Pages

def build_index() -> None:
    cards = "\n".join(f"""
      <article class="card reveal">
        <div class="card-media"><img src="assets/img/{img}.svg" alt="" loading="lazy"></div>
        <div class="card-body">
          <span class="card-tag">Domaine d’action</span>
          <h3>{title}</h3>
          <p>{text}</p>
          <a class="more" href="nos-actions.html#{anchor}">En savoir plus</a>
        </div>
      </article>""" for anchor, img, title, text in DOMAINS)
    timeline = "\n".join(f"""
      <div class="tl-item reveal{' now' if now else ''}">
        <div class="tl-year">{year}</div>
        <div class="tl-card"><span class="partner">{partner}</span><h3>{title}</h3><p>{text}</p></div>
      </div>""" for year, partner, title, text in [
        ("2008", "FAO", "Relance agricole à Walungu", "Distribution de semences (maïs, soja, haricot) et d’outils agricoles aux ménages vulnérables de Burhinyi."),
        ("2009", "PNUD", "Cohésion sociale à Lurhala", "Sensibilisation de 500 personnes à la cohésion sociale et à la pacification des communautés."),
        ("—", "IRC", "Éducation à la paix à Kaziba", "Éducation à la paix et renforcement de la cohésion sociale entre communautés."),
        ("2021", "MONUSCO", "Lumière pour Nyangezi", "Éclairage solaire public pour réduire l’insécurité nocturne : 85 020 bénéficiaires directs."),
        ("2024", "Union européenne · Louvain Coopération", "Le numérique au service des écoles de Bukavu", "Huit jeunes informaticiens accompagnés pour concevoir et déployer un logiciel de gestion dans 8 établissements scolaires."),
        ("Demain", "Recherche de partenaires", "GEVAPOM EDU-CONTROL", "Numériser l’inspection scolaire, la carte éducative et la gouvernance des zones éducationnelles du Sud-Kivu."),
    ] for now in [year == "Demain"])
    partners = "".join(f'<div class="partner-chip">{n}<small>{d}</small></div>' for n, d in [
        ("MONUSCO", "Nations Unies"), ("PNUD", "Nations Unies"), ("FAO", "Nations Unies"),
        ("IRC", "International Rescue Committee"), ("Union européenne", "via le programme FIL"), ("Louvain Coopération", "ONG belge")])
    body = f"""
<section class="hero">
  <img class="hero-art" src="assets/img/hero-kivu.svg" alt="">
  <div class="container">
    <div class="hero-card">
      <span class="eyebrow">GEVAPOM ASBL · Sud-Kivu</span>
      <h1>Des familles fortes, des communautés <em>qui avancent.</em></h1>
      <p class="lead">Depuis plus de vingt ans, nous accompagnons les ménages et les communautés du Sud-Kivu : éducation, paix, relèvement, énergie et numérique.</p>
      <div class="actions">
        <a class="btn btn-donate" href="agir.html#don">Soutenir nos actions</a>
        <a class="btn btn-ghost" href="nos-actions.html">Découvrir ce que nous faisons</a>
      </div>
    </div>
  </div>
</section>

<section class="stats" aria-label="Chiffres clés">
  <div class="container">
    <div class="stat"><strong><span data-count="20">20</span><small>+</small></strong><span>années d’engagement auprès des familles du Sud-Kivu</span></div>
    <div class="stat"><strong><span data-count="85020">85 020</span></strong><span>bénéficiaires de l’éclairage solaire public à Nyangezi</span></div>
    <div class="stat"><strong><span data-count="8">8</span></strong><span>écoles de Bukavu équipées d’un logiciel de gestion</span></div>
    <div class="stat"><strong><span data-count="6">6</span></strong><span>partenaires internationaux nous ont fait confiance</span></div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head">
      <div><span class="kicker">Ce que nous faisons</span><h2>Agir là où les familles en ont besoin</h2></div>
      <p>Nos programmes répondent aux besoins concrets des ménages et des communautés, en lien étroit avec les autorités locales et les partenaires.</p>
    </div>
    <div class="grid grid-3">{cards}
    </div>
  </div>
</section>

<section class="section alt">
  <div class="container feature">
    <div class="feature-media reveal"><img src="assets/img/numerique.svg" alt="Illustration : une tablette affichant la carte des écoles"></div>
    <div class="reveal">
      <span class="kicker">Projet phare</span>
      <h2>GEVAPOM EDU-CONTROL : l’école congolaise passe au numérique</h2>
      <p>Une plateforme unifiée pour moderniser l’inspection scolaire et la gouvernance des zones éducationnelles, pensée pour fonctionner même sans réseau.</p>
      <ul class="checks">
        <li>Inspections sur tablette, même hors-ligne, avec rapport instantané</li>
        <li>Carte scolaire géolocalisée de toutes les écoles</li>
        <li>Actes officiels sécurisés et vérifiables par QR Code</li>
        <li>Alerte rapide et tableau de bord pour les décideurs</li>
      </ul>
      <a class="btn btn-primary" href="edu-control.html">Découvrir le projet</a>
    </div>
  </div>
</section>

<section class="mission">
  <div class="container">
    <img src="assets/brand/embleme-blanc.svg" alt="" width="220" height="220">
    <blockquote>Une mère qui porte son enfant et tend la main : c’est notre emblème et notre promesse. <span>Des ménages forts font des communautés fortes.</span>
      <cite>La mission de GEVAPOM ASBL</cite>
    </blockquote>
  </div>
</section>

<section class="section" id="realisations">
  <div class="container">
    <div class="section-head">
      <div><span class="kicker">Nos réalisations</span><h2>Plus de vingt ans au service du Sud-Kivu</h2></div>
      <p>Des projets menés avec des partenaires exigeants, achevés et certifiés.</p>
    </div>
    <div class="timeline">{timeline}
    </div>
  </div>
</section>

<section class="section alt">
  <div class="container">
    <div class="section-head">
      <div><span class="kicker">Partenaires</span><h2>Ils nous ont fait confiance</h2></div>
      <p>Organisations avec lesquelles GEVAPOM a signé des accords de financement ou de mise en œuvre.</p>
    </div>
    <div class="partners reveal">{partners}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head">
      <div><span class="kicker">Agir avec nous</span><h2>Trois façons de nous rejoindre</h2></div>
    </div>
    <div class="ways">
      <div class="way reveal"><h3>Faire un don</h3><p>Votre don finance directement nos actions auprès des familles et des écoles du Sud-Kivu.</p><a class="btn btn-donate" href="agir.html#don">Je donne</a></div>
      <div class="way reveal"><h3>Devenir partenaire</h3><p>Bailleurs, ONG, institutions : construisons ensemble des projets à fort impact.</p><a class="btn btn-outline" href="agir.html#partenariat">Proposer un partenariat</a></div>
      <div class="way reveal"><h3>S’engager</h3><p>Partagez vos compétences : informatique, formation, communication, suivi-évaluation.</p><a class="btn btn-outline" href="agir.html#engager">Rejoindre l’équipe</a></div>
    </div>
  </div>
</section>
{CTA_BAND}"""
    page("index.html", "GEVAPOM ASBL — Groupe Engagé pour les Valeurs Positives des Ménages",
         "GEVAPOM ASBL accompagne depuis 2003 les familles et les communautés du Sud-Kivu (RD Congo) : éducation, numérique, paix, relèvement et énergie.", body)


def build_about() -> None:
    values = "".join(f'<div class="value reveal"><h3>{t}</h3><p>{d}</p></div>' for t, d in [
        ("Engagement", "Nous sommes présents dans la durée, aux côtés des familles et des communautés."),
        ("Intégrité", "Gestion rigoureuse, politique antifraude et redevabilité envers nos partenaires et bénéficiaires."),
        ("Respect et dignité", "Chaque personne est actrice de son développement ; nous protégeons les plus vulnérables."),
        ("Égalité femmes-hommes", "Nous intégrons le genre dans tous nos projets et luttons contre le harcèlement."),
        ("Innovation utile", "Le numérique et l’énergie solaire au service de solutions concrètes et durables."),
        ("Ancrage local", "Une équipe congolaise qui connaît le terrain, ses langues et ses réalités."),
    ])
    policies = "".join(f'<div class="icon-card reveal"><div class="ico">{ICONS[i]}</div><h3>{t}</h3><p>{d}</p></div>' for i, t, d in [
        ("shield", "Code de conduite", "Engagements éthiques signés par tout le personnel et les consultants."),
        ("scale", "Procédures administratives et financières", "Manuel de procédures, séparation des tâches, double signature."),
        ("eye", "Politique antifraude", "Prévention, détection et traitement des cas de fraude et de corruption."),
        ("users", "Genre et protection", "Intégration du genre, lutte contre le harcèlement, l’exploitation et les abus sexuels."),
    ])
    body = page_hero("Qui sommes-nous", "Qui sommes-nous",
                     "Le Groupe Engagé pour les Valeurs Positives des Ménages",
                     "Une association congolaise sans but lucratif, née à Bukavu, qui place la famille au cœur du développement communautaire.") + f"""
<section class="section">
  <div class="container two-col">
    <div class="reveal">
      <span class="kicker">Notre histoire</span>
      <h2>Partir du ménage pour transformer la communauté</h2>
      <p>GEVAPOM est née de la conviction que le ménage est le premier lieu où se transmettent les valeurs : le respect, la solidarité, la paix, le goût de l’effort et de l’école. Depuis 2003, l’association accompagne les familles du Sud-Kivu à travers des projets d’éducation, de cohésion sociale, de relèvement agricole, d’infrastructures communautaires et, plus récemment, de transformation numérique.</p>
      <p>Nos projets, menés avec la FAO, le PNUD, l’IRC, la MONUSCO et l’Union européenne, ont touché des dizaines de milliers de personnes, de Walungu à Bukavu.</p>
    </div>
    <ul class="facts reveal">
      <li><b>Statut</b><span>Association sans but lucratif (ASBL) de droit congolais</span></li>
      <li><b>Siège</b><span>Av. Kibombo n°031, après CERUKI/ISP, Bukavu, Sud-Kivu</span></li>
      <li><b>Création</b><span>Certificat de dépôt du 24 juin 2003</span></li>
      <li><b>Autorisation</b><span>Autorisation de fonctionnement du Gouverneur du Sud-Kivu, N°01/332/CAB/GOUPRO-SK/2009</span></li>
      <li><b>Enregistrement</b><span>F.92/14.769</span></li>
      <li><b>Zones d’action</b><span>Bukavu (Ibanda, Kadutu, Bagira), Walungu (Nyangezi, Burhinyi, Lurhala), Kaziba</span></li>
    </ul>
  </div>
</section>

<section class="section alt">
  <div class="container emblem-story">
    <img class="reveal" src="assets/brand/embleme.svg" alt="Emblème de GEVAPOM : une mère portant son enfant au dos et offrant un cœur" width="300" height="300">
    <div class="reveal">
      <span class="kicker">Notre emblème</span>
      <h2>Une mère, un enfant, une main tendue</h2>
      <p>Depuis nos débuts, le cachet de GEVAPOM représente une mère portant son enfant au dos, les bras tendus. Notre nouvelle identité visuelle reprend ce symbole fondateur sous une forme moderne : la silhouette se détache sur le bleu du lac Kivu, et la main tendue offre un cœur, image des valeurs positives que nous transmettons aux familles.</p>
      <p>Le bleu exprime la confiance et notre attachement à la région des Grands Lacs ; l’ambre, la chaleur humaine et l’espoir.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head"><div><span class="kicker">Nos valeurs</span><h2>Ce qui guide notre action</h2></div></div>
    <div class="values">{values}</div>
  </div>
</section>

<section class="section alt" id="gouvernance">
  <div class="container two-col">
    <div class="reveal">
      <span class="kicker">Gouvernance</span>
      <h2>Une organisation structurée</h2>
      <p>GEVAPOM est administrée par un <strong>conseil d’administration</strong>, présidé par Dr Neema Rukungu, qui définit les orientations et contrôle la gestion. La <strong>coordination</strong>, assurée par M. Olivier Missy Bivunga, met en œuvre les programmes avec une équipe de terrain et des experts mobilisés selon les projets.</p>
    </div>
    <div class="reveal">
      <h3>Une équipe pluridisciplinaire</h3>
      <ul class="checks">
        <li>Coordination de projets et relations institutionnelles</li>
        <li>Administration, finances et logistique</li>
        <li>Animation communautaire et formation</li>
        <li>Ingénierie informatique et systèmes d’information</li>
        <li>Suivi, évaluation, redevabilité et apprentissage (MEAL)</li>
      </ul>
    </div>
  </div>
</section>

<section class="section" id="transparence">
  <div class="container">
    <div class="section-head">
      <div><span class="kicker">Transparence</span><h2>Nos politiques institutionnelles</h2></div>
      <p>Statuts, règlement d’ordre intérieur et documents d’enregistrement sont disponibles sur demande pour nos partenaires.</p>
    </div>
    <div class="grid grid-4">{policies}</div>
  </div>
</section>
{CTA_BAND}"""
    page("a-propos.html", "Qui sommes-nous — GEVAPOM ASBL",
         "Histoire, emblème, valeurs, gouvernance et politiques de GEVAPOM ASBL, association congolaise basée à Bukavu.", body)


def build_actions() -> None:
    details = {
        "education": ("Nous aidons les écoles et l’administration éducative à mieux s’organiser grâce à des outils numériques adaptés : gestion des inscriptions, des cotes, des bulletins et des palmarès, puis inspection et pilotage à l’échelle des zones éducationnelles.",
                      ["Logiciel de gestion scolaire déployé dans 8 établissements de Bukavu", "Formation et accompagnement des équipes de direction", "Projet EDU-CONTROL en préparation pour les zones éducationnelles"]),
        "paix": ("Dans une région marquée par les conflits, nous créons des espaces de dialogue entre communautés et soutenons les initiatives locales de paix.",
                 ["Sensibilisation de 500 personnes à la cohésion sociale à Lurhala (PNUD)", "Éducation à la paix et cohésion sociale à Kaziba (IRC)", "Accompagnement de structures communautaires de paix"]),
        "agriculture": ("Nous appuyons le relèvement des ménages vulnérables par l’agriculture : intrants de qualité, outils, et accompagnement technique.",
                        ["Distribution de semences de maïs, soja et haricot à Walungu – Burhinyi (FAO)", "Distribution d’outils agricoles (houes, machettes)", "Appui aux ménages vulnérables et aux familles d’accueil"]),
        "energie": ("Nous installons des équipements communautaires durables, comme l’éclairage solaire public, qui améliorent la sécurité et prolongent l’activité économique après la tombée de la nuit.",
                    ["Éclairage solaire public de la cité de Nyangezi (MONUSCO)", "85 020 bénéficiaires directs", "Entretien confié aux comités locaux"]),
        "jeunesse": ("Les jeunes diplômés en informatique sont nombreux à Bukavu, mais l’emploi manque. Nous les aidons à transformer leurs compétences en entreprises utiles à la communauté.",
                     ["8 jeunes infopreneurs accompagnés, dont 3 jeunes femmes (Union européenne via Louvain Coopération)", "Conception d’un logiciel vendu aux écoles", "Formation à l’entrepreneuriat et au marketing"]),
        "menages": ("Notre raison d’être : renforcer les familles, premier lieu de la protection de l’enfant, de l’éducation et de la transmission des valeurs.",
                    ["Sensibilisation aux valeurs positives et à la non-violence", "Promotion de la scolarisation des enfants, en particulier des filles", "Approche sensible au genre dans tous nos projets"]),
    }
    blocks = []
    for i, (anchor, img, title, short) in enumerate(DOMAINS):
        text, items = details[anchor]
        li = "".join(f"<li>{x}</li>" for x in items)
        media = f'<div class="feature-media reveal"><img src="assets/img/{img}.svg" alt="" loading="lazy"></div>'
        copy = f"""<div class="reveal"><span class="kicker">Domaine {i + 1}</span><h2>{title}</h2><p><strong>{short}</strong></p><p>{text}</p><ul class="checks">{li}</ul></div>"""
        inner = media + copy if i % 2 == 0 else copy + media
        blocks.append(f'<section class="section{" alt" if i % 2 else ""}" id="{anchor}"><div class="container feature">{inner}</div></section>')
    body = page_hero("Nos actions", "Nos actions", "Six domaines, une même priorité : les familles",
                     "Nous intervenons là où les besoins sont les plus forts, avec les communautés, les autorités locales et nos partenaires.") + "\n".join(blocks) + CTA_BAND
    page("nos-actions.html", "Nos actions — GEVAPOM ASBL",
         "Éducation et numérique, paix, sécurité alimentaire, énergie, jeunesse et familles : les domaines d’action de GEVAPOM au Sud-Kivu.", body)


def build_edu() -> None:
    pillars = "".join(f"""<div class="pillar reveal"><div class="ico" style="color:var(--blue);width:44px;margin-bottom:.8rem">{ICONS[ic]}</div><h3>{t}</h3><div class="who">{who}</div><ul>{''.join(f'<li>{x}</li>' for x in items)}</ul></div>""" for ic, t, who, items in [
        ("tablet", "Terrain : inspection mobile et carte scolaire", "Inspecteurs itinérants, planificateurs", ["Grilles officielles numériques (C1, C2, contrôles administratif et financier, visite de classe) avec calcul automatique", "Fonctionnement 100 % hors-ligne, synchronisation au retour du réseau", "GPS, photos horodatées, signature du chef d’établissement", "Rapport PDF officiel produit sur place"]),
        ("qr", "Administratif : RH et actes sécurisés", "Sous-division, secrétariat, chefs d’établissement", ["Dossier numérique unique du personnel", "Circuits de validation dématérialisés (mutations, congés, ordres de mission)", "Attestations, ordres de mission et palmarès vérifiables par QR Code"]),
        ("chart", "Pédagogique : évaluations et remédiation", "Pools d’inspection primaire et secondaire", ["Banque d’items par niveau, filière et discipline", "Saisie et import Excel/CSV des résultats", "Diagnostic automatique et alertes pour cibler l’appui"]),
        ("bell", "Gouvernance : cockpit et alerte rapide", "IPP, chef de sous-division, partenaires", ["Tableau de bord des indicateurs clés", "Signalement des urgences par l’application, SMS ou WhatsApp", "Tickets de suivi jusqu’à la résolution"]),
    ])
    steps = "".join(f'<div class="step reveal"><b>{m}</b><h3>{t}</h3><p>{d}</p></div>' for m, t, d in [
        ("Mois 1", "Cadrage et conception", "Atelier avec les inspecteurs, numérisation des fiches, maquettes."),
        ("Mois 2–3", "Développement", "Application hors-ligne, backend sécurisé, SIG et QR Code."),
        ("Mois 4", "Enrôlement et formation", "Géolocalisation de 30 à 50 écoles, formation des utilisateurs."),
        ("Mois 5", "Déploiement pilote", "Inspections réelles et évaluations, support terrain."),
        ("Mois 6", "Évaluation et extension", "Audit, restitution et plan de passage à l’échelle."),
    ])
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in [
        ("Application mobile", "Flutter (Android / iOS) + SQLite (Drift)", "Performante sur tablettes d’entrée de gamme, stockage local robuste"),
        ("Portail web et tableau de bord", "Next.js + TypeScript + Tailwind CSS", "Rapide, utilisable en faible débit"),
        ("API et backend", "NestJS ou Django REST", "Modulaire, gestion fine des rôles"),
        ("Données et SIG", "PostgreSQL + PostGIS", "Fiabilité et requêtes géospatiales"),
        ("Sécurité", "HTTPS/TLS, AES-256, signatures numériques, sauvegardes quotidiennes", "Données protégées et documents infalsifiables"),
    ])
    body = page_hero("EDU-CONTROL", "Projet phare", "GEVAPOM EDU-CONTROL",
                     "Système intégré de numérisation de l’inspection scolaire, de la carte éducative et de la gouvernance décentralisée au Sud-Kivu.") + f"""
<section class="stats" aria-label="Objectifs du projet pilote">
  <div class="container">
    <div class="stat"><strong><span data-count="100">100</span><small> %</small></strong><span>des missions d’inspection de la zone pilote dématérialisées</span></div>
    <div class="stat"><strong>30–50</strong><span>écoles pilotes recensées et géolocalisées</span></div>
    <div class="stat"><strong>−<span data-count="70">70</span><small> %</small></strong><span>de temps de rédaction et de compilation des rapports</span></div>
    <div class="stat"><strong><span data-count="6">6</span><small> mois</small></strong><span>de phase pilote avant l’extension provinciale</span></div>
  </div>
</section>

<section class="section">
  <div class="container two-col">
    <div class="reveal">
      <span class="kicker">Le constat</span>
      <h2>Une administration éducative encore sur papier</h2>
      <p>Les bureaux des zones éducationnelles contrôlent la qualité pédagogique, gèrent le personnel enseignant et collectent les statistiques scolaires. Mais leurs rapports sont rédigés à la main et saisis des semaines plus tard, la carte scolaire n’existe pas en numérique, les documents officiels sont falsifiables et les urgences remontent lentement.</p>
    </div>
    <div class="reveal">
      <span class="kicker">Notre réponse</span>
      <h2>Une plateforme unique, pensée pour le terrain</h2>
      <p>Fort de son expérience dans la gestion scolaire numérique à Bukavu, GEVAPOM propose une solution qui fonctionne sans réseau, sur des tablettes robustes, et qui relie les inspecteurs, les écoles et les décideurs en temps réel dès que la connexion revient.</p>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="container">
    <div class="section-head"><div><span class="kicker">Architecture fonctionnelle</span><h2>Quatre piliers</h2></div></div>
    <div class="grid grid-2 pillars">{pillars}</div>
  </div>
</section>

<section class="section dark">
  <div class="container">
    <div class="section-head"><div><span class="kicker" style="color:var(--amber)">Mise en œuvre</span><h2>Six mois pour faire la preuve</h2></div><p style="color:#C3D6EA">Un pilote dans une sous-division éducationnelle, extensible à toute la province.</p></div>
    <div class="steps">{steps}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head"><div><span class="kicker">Technologie</span><h2>Des choix robustes et sécurisés</h2></div></div>
    <table class="tech reveal"><thead><tr><th>Composant</th><th>Technologie</th><th>Pourquoi</th></tr></thead><tbody>{rows}</tbody></table>
  </div>
</section>

<section class="section alt">
  <div class="container two-col">
    <div class="reveal">
      <span class="kicker">Impact attendu</span>
      <h2>Qui en bénéficie ?</h2>
      <ul class="checks">
        <li><strong>Inspecteurs et chefs de pool</strong> : beaucoup moins de temps passé à rédiger et compiler</li>
        <li><strong>Sous-divisions</strong> : statistiques fiables et dossiers traités plus vite</li>
        <li><strong>Chefs d’établissement</strong> : recommandations reçues immédiatement</li>
        <li><strong>Élèves et parents</strong> : un encadrement pédagogique plus régulier et des actes scolaires transparents</li>
        <li><strong>Partenaires</strong> : une cartographie vérifiable pour orienter les financements</li>
      </ul>
    </div>
    <div class="reveal notice">
      <h3>Nous recherchons des partenaires</h3>
      <p>Le projet pilote est prêt à démarrer. Nous recherchons des partenaires techniques et financiers pour équiper les inspecteurs, former les équipes et déployer la plateforme.</p>
      <p>Le document de projet complet, avec le cadre logique et le dispositif de suivi-évaluation, est disponible sur demande.</p>
      <a class="btn btn-primary" href="agir.html#partenariat">Devenir partenaire</a>
    </div>
  </div>
</section>
{CTA_BAND}"""
    page("edu-control.html", "GEVAPOM EDU-CONTROL — numériser l’inspection scolaire au Sud-Kivu",
         "Inspection mobile hors-ligne, carte scolaire SIG, actes sécurisés par QR Code et alerte rapide : le projet EDU-CONTROL de GEVAPOM ASBL.", body)


def build_agir() -> None:
    body = page_hero("Agir avec nous", "Agir avec nous", "Votre soutien change des vies",
                     "Donateurs, partenaires, volontaires : il y a une place pour chacun dans notre action.") + f"""
<section class="section" id="don">
  <div class="container two-col">
    <div class="reveal">
      <span class="kicker">Faire un don</span>
      <h2>Soutenez les familles du Sud-Kivu</h2>
      <p>Vos dons nous permettent de réagir vite, d’équiper les écoles, de former les jeunes et d’accompagner les ménages les plus vulnérables. Chaque don fait l’objet d’un reçu et d’un compte rendu d’utilisation.</p>
      <ul class="checks">
        <li>Équiper un inspecteur d’une tablette robuste</li>
        <li>Former une équipe de direction d’école au numérique</li>
        <li>Soutenir un ménage vulnérable</li>
      </ul>
    </div>
    <div class="reveal notice">
      <h3>Comment donner ?</h3>
      <p>Pour un don par virement bancaire ou par mobile money, écrivez-nous : nous vous transmettons nos coordonnées officielles et un reçu.</p>
      <p><a href="mailto:{ORG_MAIL}?subject=Je%20souhaite%20faire%20un%20don">{ORG_MAIL}</a><br><a href="tel:{TEL1_LINK}">{TEL1}</a></p>
      <a class="btn btn-donate" href="mailto:{ORG_MAIL}?subject=Je%20souhaite%20faire%20un%20don">Je souhaite donner</a>
    </div>
  </div>
</section>

<section class="section alt" id="partenariat">
  <div class="container">
    <div class="section-head">
      <div><span class="kicker">Devenir partenaire</span><h2>Construisons des projets ensemble</h2></div>
      <p>Bailleurs institutionnels, agences des Nations Unies, ONG internationales, entreprises et fondations : GEVAPOM est un partenaire de mise en œuvre fiable, ancré localement.</p>
    </div>
    <div class="grid grid-3">
      <div class="icon-card reveal"><div class="ico">{ICONS['shield']}</div><h3>Des projets achevés et certifiés</h3><p>Accords signés et projets achevés avec la FAO, le PNUD, l’IRC, la MONUSCO et l’Union européenne.</p></div>
      <div class="icon-card reveal"><div class="ico">{ICONS['scale']}</div><h3>Une gestion rigoureuse</h3><p>Manuel de procédures, politique antifraude, code de conduite et rapportage régulier.</p></div>
      <div class="icon-card reveal"><div class="ico">{ICONS['spark']}</div><h3>Une expertise numérique</h3><p>Des solutions logicielles conçues et déployées localement, adaptées au terrain.</p></div>
    </div>
  </div>
</section>

<section class="section" id="engager">
  <div class="container two-col">
    <div class="reveal">
      <span class="kicker">S’engager</span>
      <h2>Mettez vos compétences au service des familles</h2>
      <p>Nous accueillons des volontaires, stagiaires et experts bénévoles, au Sud-Kivu ou à distance.</p>
    </div>
    <ul class="checks reveal">
      <li>Développement logiciel et systèmes d’information géographique</li>
      <li>Formation, pédagogie et inspection scolaire</li>
      <li>Suivi-évaluation et analyse de données</li>
      <li>Communication, photo et vidéo</li>
    </ul>
  </div>
</section>

<section class="section alt" id="contact">
  <div class="container contact-grid">
    <div class="reveal">
      <span class="kicker">Contact</span>
      <h2>Écrivez-nous</h2>
      <ul class="contact-list">
        <li><span class="ico">{ICONS['pin']}</span><span><strong>Siège</strong><br>Av. Kibombo n°031, après CERUKI/ISP<br>Bukavu, Sud-Kivu, RD Congo</span></li>
        <li><span class="ico">{ICONS['phone']}</span><span><strong>Téléphone</strong><br><a href="tel:{TEL1_LINK}">{TEL1}</a><br><a href="tel:{TEL2_LINK}">{TEL2}</a></span></li>
        <li><span class="ico">{ICONS['mail']}</span><span><strong>E-mail</strong><br><a href="mailto:{ORG_MAIL}">{ORG_MAIL}</a></span></li>
      </ul>
    </div>
    <form class="contact reveal" novalidate>
      <label>Nom complet<input name="nom" required autocomplete="name"></label>
      <label>Adresse e-mail<input name="email" type="email" required autocomplete="email"></label>
      <label>Organisation (facultatif)<input name="organisation" autocomplete="organization"></label>
      <label>Objet
        <select name="objet" required>
          <option>Partenariat</option><option>Don</option><option>Engagement bénévole</option><option>Projet EDU-CONTROL</option><option>Autre demande</option>
        </select>
      </label>
      <label>Message<textarea name="message" rows="5" required></textarea></label>
      <button class="btn btn-primary" type="submit">Envoyer le message</button>
      <p class="form-note">Le bouton ouvre votre messagerie avec le message pré-rempli, adressé à {ORG_MAIL}.</p>
    </form>
  </div>
</section>"""
    page("agir.html", "Agir avec nous — GEVAPOM ASBL",
         "Faire un don, devenir partenaire ou s’engager aux côtés de GEVAPOM ASBL au Sud-Kivu. Contact et coordonnées.", body)


def main() -> None:
    write(IMG / "hero-kivu.svg", hero_svg())
    for kind in ("education", "paix", "agriculture", "energie", "jeunesse", "menages", "numerique"):
        write(IMG / f"{kind}.svg", scene(kind))
    build_index()
    build_about()
    build_actions()
    build_edu()
    build_agir()


if __name__ == "__main__":
    main()
