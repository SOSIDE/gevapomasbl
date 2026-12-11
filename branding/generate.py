"""Generateur de l'identite GEVAPOM ASBL (embleme, logos, favicons, image de partage).

Reprend le symbole du cachet officiel de l'association (une mere portant son enfant au dos, les bras
tendus) et le redessine en embleme circulaire geometrique, a la maniere des grandes ONG : disque bleu
« lac Kivu » en degrade, silhouette blanche en relief avec ombre douce, et une seule touche de couleur,
le coeur ambre offert par la mere (les « valeurs positives » transmises aux menages).

Une seule geometrie (grille 1024) produit le SVG vectoriel et les PNG / ICO.

    python branding/generate.py

Necessite Pillow (pip install pillow). Ecrit :
  - branding/              embleme (SVG + PNG), logos horizontaux et verticaux clair / sombre,
                           version monochrome (tampons, documents en une couleur) ;
  - site/assets/brand/     logos, favicon et image de partage du site web, si ce dossier existe ;
  - projet/assets/         logos utilises par le document de projet, si ce dossier existe.
Relancer apres toute modification des constantes ci-dessous ; les fichiers generes sont versionnes.
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "branding"
SITE = ROOT / "site"
DOC = ROOT / "projet"

WORDMARK = "GEVAPOM"
TAGLINE_1 = "Groupe Engagé pour les Valeurs"
TAGLINE_2 = "Positives des Ménages · ASBL"
FILE_PREFIX = "gevapom"

# Charte : bleu « lac Kivu » (confiance, institutionnel) + ambre (chaleur, valeurs positives).
BLUE_TOP = (38, 152, 228)      # #2698E4
BLUE_BOTTOM = (8, 74, 150)     # #084A96
BLUE_BRAND = "#0B5FB0"
BLUE_BRAND_DARK = "#4FB0F2"
SHADOW = (0, 30, 80)           # ombre portee bleu nuit
AMBER = (255, 178, 36)         # #FFB224
WHITE = (255, 255, 255)
CHILD = (208, 231, 255)        # enfant et pagne, legerement teintes pour detacher de la mere
WAVE = (92, 176, 238)          # vagues du lac, ton sur ton
INK = "#0A2540"

SIZE = 1024
LOGO_W, LOGO_H = 1160, 320
STACK_W, STACK_H = 840, 640
# Composition legerement agrandie et recentree optiquement.
DX, DY = -24, 10
GLYPH_SCALE = 1.0

# Primitives (coordonnees sur la grille 1024) :
#   ("poly", [(x, y)...], rayon_des_coins, couleur)      polygone a coins arrondis
#   ("ellipse", (x1, y1, x2, y2), couleur)
#   ("line", [(x, y)...], epaisseur, couleur)             trait a extremites et jonctions rondes
#   ("circle", (cx, cy), rayon, couleur)
Shape = tuple


def waves() -> list[Shape]:
    """Deux ondulations douces du lac Kivu au pied de la silhouette (non ombrees)."""
    import math
    out = []
    for y, x0, x1, amp in ((838, 236, 788, 13), (896, 318, 706, 11)):
        steps = 48
        pts = [(x0 + (x1 - x0) * i / steps, y + amp * math.sin(i / steps * 4 * math.pi)) for i in range(steps + 1)]
        out.append(("line", pts, 20, WAVE))
    return out


def glyph() -> list[Shape]:
    """Mere (blanche) portant l'enfant au dos (bleu pale), bras tendus offrant un coeur ambre."""
    shapes: list[Shape] = [
        # Enfant au dos : corps enveloppe dans le pagne, tete qui depasse de l'epaule.
        ("ellipse", (374, 336, 512, 548), CHILD),
        ("circle", (432, 300), 46, CHILD),
        # Mere : robe longue evasee, taille marquee, tete.
        ("poly", [(500, 352), (604, 352), (626, 468), (614, 548), (694, 790), (408, 790),
                  (486, 548), (474, 468)], 30, WHITE),
        ("circle", (556, 246), 60, WHITE),
        # Bras tendus vers l'avant.
        ("line", [(600, 396), (650, 476), (734, 470)], 44, WHITE),
        # Coeur ambre offert, pose sur les mains.
        ("circle", (776, 404), 36, AMBER),
        ("circle", (834, 404), 36, AMBER),
        ("poly", [(744, 422), (866, 422), (805, 488)], 10, AMBER),
    ]
    return [_scale(_translate(s, DX, DY), GLYPH_SCALE) for s in shapes]


def _map_points(shape: Shape, f) -> Shape:
    kind = shape[0]
    if kind in ("poly", "line"):
        return (kind, [f(x, y) for x, y in shape[1]], shape[2], shape[3])
    if kind == "circle":
        return ("circle", f(*shape[1]), shape[2], shape[3])
    x1, y1 = f(shape[1][0], shape[1][1])
    x2, y2 = f(shape[1][2], shape[1][3])
    return ("ellipse", (x1, y1, x2, y2), shape[2])


def _translate(shape: Shape, dx: float, dy: float) -> Shape:
    return _map_points(shape, lambda x, y: (x + dx, y + dy))


def _scale(shape: Shape, factor: float, cx: float = SIZE / 2, cy: float = SIZE / 2) -> Shape:
    scaled = _map_points(shape, lambda x, y: (cx + (x - cx) * factor, cy + (y - cy) * factor))
    if scaled[0] in ("poly", "line", "circle"):
        return scaled[:2] + (scaled[2] * factor,) + scaled[3:]
    return scaled


# ----------------------------------------------------------------------------- SVG

def rgb(c: tuple[int, int, int]) -> str:
    return "#%02X%02X%02X" % c


def _svg_shape(shape: Shape, mono: str | None = None) -> str:
    kind = shape[0]
    col = mono or rgb(_color(shape))
    if kind == "poly":
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in shape[1])
        r = shape[2]
        stroke = f' stroke="{col}" stroke-width="{2 * r:.0f}" stroke-linejoin="round"' if r else ""
        return f'<polygon points="{pts}" fill="{col}"{stroke}/>'
    if kind == "ellipse":
        x1, y1, x2, y2 = shape[1]
        return (f'<ellipse cx="{(x1 + x2) / 2:.0f}" cy="{(y1 + y2) / 2:.0f}" rx="{(x2 - x1) / 2:.0f}" '
                f'ry="{(y2 - y1) / 2:.0f}" fill="{col}"/>')
    if kind == "line":
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in shape[1])
        return (f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{shape[2]:.0f}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')
    (cx, cy), r = shape[1], shape[2]
    return f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{col}"/>'


def mark_svg_body(prefix: str = "gv") -> str:
    c = SIZE / 2
    parts = [
        f'<defs>'
        f'<linearGradient id="{prefix}-bg" x1="0" y1="0" x2="0.3" y2="1">'
        f'<stop offset="0" stop-color="{rgb(BLUE_TOP)}"/><stop offset="1" stop-color="{rgb(BLUE_BOTTOM)}"/></linearGradient>'
        f'<linearGradient id="{prefix}-gloss" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#FFFFFF" stop-opacity="0.22"/><stop offset="0.55" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
        f'<filter id="{prefix}-shadow" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="{rgb(SHADOW)}" flood-opacity="0.35"/></filter>'
        f'<clipPath id="{prefix}-clip"><circle cx="{c:.0f}" cy="{c:.0f}" r="{c:.0f}"/></clipPath>'
        f'</defs>',
        f'<circle cx="{c:.0f}" cy="{c:.0f}" r="{c:.0f}" fill="url(#{prefix}-bg)"/>',
        f'<rect width="{SIZE}" height="{SIZE}" fill="url(#{prefix}-gloss)" clip-path="url(#{prefix}-clip)"/>',
        f'<circle cx="{c:.0f}" cy="{c:.0f}" r="{c - 34:.0f}" fill="none" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="10"/>',
        f'<g clip-path="url(#{prefix}-clip)">' + "".join(_svg_shape(s) for s in waves()) + '</g>',
        f'<g filter="url(#{prefix}-shadow)" clip-path="url(#{prefix}-clip)">',
    ]
    parts += [_svg_shape(s) for s in glyph()]
    parts.append('</g>')
    return "".join(parts)


def mark_svg() -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}" '
            f'role="img" aria-label="{WORDMARK} ASBL">{mark_svg_body()}</svg>\n')


def mono_svg(color: str = BLUE_BRAND) -> str:
    """Version une couleur (tampon, fax, broderie) : anneau + silhouette ajouree."""
    c = SIZE / 2
    body = (f'<circle cx="{c:.0f}" cy="{c:.0f}" r="{c - 20:.0f}" fill="none" stroke="{color}" stroke-width="40"/>'
            + "".join(_svg_shape(s, color) for s in glyph() if _color(s) != CHILD)
            + "".join(_svg_shape(s, color) for s in waves())
            + "".join(_svg_shape(s, color) for s in glyph() if _color(s) == CHILD))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}" '
            f'role="img" aria-label="{WORDMARK} ASBL">{body}</svg>\n')



FONT_STACK = "'Segoe UI Variable Display','Segoe UI','Helvetica Neue',Arial,sans-serif"


def logo_svg(dark: bool = False) -> str:
    """Logo horizontal : embleme + nom (gras) + signature sur deux lignes."""
    word = "#FFFFFF" if dark else INK
    sub = "#B9D7F2" if dark else "#3D5A80"
    accent = BLUE_BRAND_DARK if dark else BLUE_BRAND
    k = 288 / SIZE
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LOGO_W} {LOGO_H}" width="{LOGO_W}" height="{LOGO_H}" '
            f'role="img" aria-label="{WORDMARK} — {TAGLINE_1} {TAGLINE_2}">'
            f'<g transform="translate(16 16) scale({k:.5f})">{mark_svg_body("lg" + ("d" if dark else "l"))}</g>'
            f'<text x="350" y="168" font-family="{FONT_STACK}" font-size="138" font-weight="800" letter-spacing="4" fill="{word}">{WORDMARK}</text>'
            f'<rect x="354" y="196" width="72" height="8" rx="4" fill="{rgb(AMBER)}"/>'
            f'<text x="354" y="248" font-family="{FONT_STACK}" font-size="40" font-weight="600" fill="{accent}">{TAGLINE_1}</text>'
            f'<text x="354" y="294" font-family="{FONT_STACK}" font-size="40" font-weight="400" fill="{sub}">{TAGLINE_2}</text>'
            f'</svg>\n')


def stacked_svg(dark: bool = False) -> str:
    word = "#FFFFFF" if dark else INK
    accent = BLUE_BRAND_DARK if dark else BLUE_BRAND
    k = 360 / SIZE
    cx = STACK_W / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {STACK_W} {STACK_H}" width="{STACK_W}" height="{STACK_H}" '
            f'role="img" aria-label="{WORDMARK} ASBL">'
            f'<g transform="translate({cx - 180:.0f} 24) scale({k:.5f})">{mark_svg_body("st" + ("d" if dark else "l"))}</g>'
            f'<text x="{cx:.0f}" y="520" text-anchor="middle" font-family="{FONT_STACK}" font-size="120" font-weight="800" letter-spacing="4" fill="{word}">{WORDMARK}</text>'
            f'<text x="{cx:.0f}" y="586" text-anchor="middle" font-family="{FONT_STACK}" font-size="26" font-weight="600" letter-spacing="0" fill="{accent}">{TAGLINE_1} {TAGLINE_2.split(" · ")[0]}</text>'
            f'<text x="{cx:.0f}" y="626" text-anchor="middle" font-family="{FONT_STACK}" font-size="26" font-weight="700" letter-spacing="10" fill="{rgb(AMBER)}">ASBL · RD CONGO</text>'
            f'</svg>\n')


# ----------------------------------------------------------------------------- Raster

def _gradient(big: int) -> Image.Image:
    grad = Image.new("RGBA", (big, big))
    gd = ImageDraw.Draw(grad)
    for y in range(big):
        t = y / (big - 1)
        c = tuple(round(BLUE_TOP[i] + (BLUE_BOTTOM[i] - BLUE_TOP[i]) * t) for i in range(3))
        gd.line([(0, y), (big, y)], fill=c + (255,))
    gloss = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    gl = ImageDraw.Draw(gloss)
    for y in range(int(big * 0.55)):
        a = round(255 * 0.22 * (1 - y / (big * 0.55)))
        gl.line([(0, y), (big, y)], fill=(255, 255, 255, a))
    return Image.alpha_composite(grad, gloss)


def _paint(d: ImageDraw.ImageDraw, shape: Shape, k: float, color: tuple[int, ...]) -> None:
    kind = shape[0]
    if kind == "poly":
        pts = [(x * k, y * k) for x, y in shape[1]]
        d.polygon(pts, fill=color)
        r = shape[2] * k
        if r:
            d.line(pts + [pts[0], pts[1]], fill=color, width=round(2 * r), joint="curve")
            for x, y in pts:
                d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    elif kind == "ellipse":
        x1, y1, x2, y2 = shape[1]
        d.ellipse([x1 * k, y1 * k, x2 * k, y2 * k], fill=color)
    elif kind == "line":
        pts = [(x * k, y * k) for x, y in shape[1]]
        w = shape[2] * k
        d.line(pts, fill=color, width=round(w), joint="curve")
        for x, y in pts:
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)
    else:
        (cx, cy), r = shape[1], shape[2]
        d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=color)


def _color(shape: Shape) -> tuple[int, int, int]:
    return shape[2] if shape[0] == "ellipse" else shape[3]


def _draw_glyph(img: Image.Image, k: float, items: list[Shape], clip: Image.Image | None,
                shadow: bool = True, mono: tuple[int, int, int] | None = None) -> Image.Image:
    big = img.size[0]
    if shadow:
        layer = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        sd = ImageDraw.Draw(layer)
        for s in items:
            _paint(sd, _translate(s, 0, 14), k, SHADOW + (95,))
        layer = layer.filter(ImageFilter.GaussianBlur(16 * k))
        if clip is not None:
            layer = Image.composite(layer, Image.new("RGBA", (big, big), (0, 0, 0, 0)), clip)
        img = Image.alpha_composite(img, layer)
    d = ImageDraw.Draw(img)
    for s in items:
        _paint(d, s, k, (mono or _color(s)) + (255,))
    return img


def render_mark(px: int, full_bleed: bool = False) -> Image.Image:
    """Embleme complet. full_bleed : carre plein (icones « maskable » / apple-touch)."""
    ss = 4 if px <= 256 else 2
    big = px * ss
    k = big / SIZE
    mask = Image.new("L", (big, big), 255 if full_bleed else 0)
    if not full_bleed:
        ImageDraw.Draw(mask).ellipse([0, 0, big - 1, big - 1], fill=255)
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    img.paste(_gradient(big), (0, 0), mask)
    d = ImageDraw.Draw(img)
    if px >= 64:
        ring = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        r = (SIZE / 2 - 34) * k
        c = big / 2
        ImageDraw.Draw(ring).ellipse([c - r, c - r, c + r, c + r], outline=(255, 255, 255, 72), width=round(10 * k))
        img = Image.alpha_composite(img, ring)
        d = ImageDraw.Draw(img)
    for s in waves():
        _paint(d, s, k, WAVE + (255,))
    if full_bleed:
        # Marge de securite : la silhouette est reduite pour survivre au masque circulaire.
        items = [_scale(s, 0.82) for s in glyph()]
    else:
        items = glyph()
    img = _draw_glyph(img, k, items, mask)
    out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((px, px), Image.LANCZOS)


def render_mono(px: int, color: tuple[int, int, int]) -> Image.Image:
    big = px * 2
    k = big / SIZE
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = round(40 * k)
    d.ellipse([w / 2, w / 2, big - w / 2, big - w / 2], outline=color + (255,), width=w)
    for s in waves() + glyph():
        _paint(d, s, k, color + (255,))
    return img.resize((px, px), Image.LANCZOS)


def font(names: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    candidates = [Path("C:/Windows/Fonts") / n for n in names] + [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size)


BOLD = ("seguibl.ttf", "segoeuib.ttf")
SEMI = ("seguisb.ttf", "segoeui.ttf")
REG = ("segoeui.ttf",)


def _hex(c: str) -> tuple[int, int, int, int]:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def _spaced(d: ImageDraw.ImageDraw, xy, text, f, fill, spacing, anchor="ls") -> None:
    x, y = xy
    if anchor == "ms":
        total = sum(d.textlength(ch, font=f) for ch in text) + spacing * (len(text) - 1)
        x -= total / 2
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill, anchor="ls")
        x += d.textlength(ch, font=f) + spacing


def render_logo(height: int = 320, dark: bool = False) -> Image.Image:
    s = height / LOGO_H
    img = Image.new("RGBA", (round(LOGO_W * s), height), (0, 0, 0, 0))
    img.alpha_composite(render_mark(round(288 * s)), (round(16 * s), round(16 * s)))
    d = ImageDraw.Draw(img)
    word = _hex("#FFFFFF" if dark else INK)
    sub = _hex("#B9D7F2" if dark else "#3D5A80")
    accent = _hex(BLUE_BRAND_DARK if dark else BLUE_BRAND)
    _spaced(d, (350 * s, 168 * s), WORDMARK, font(BOLD, round(138 * s)), word, 4 * s)
    d.rounded_rectangle([354 * s, 196 * s, 426 * s, 204 * s], radius=4 * s, fill=AMBER + (255,))
    d.text((354 * s, 248 * s), TAGLINE_1, font=font(SEMI, round(40 * s)), fill=accent, anchor="ls")
    d.text((354 * s, 294 * s), TAGLINE_2, font=font(REG, round(40 * s)), fill=sub, anchor="ls")
    return img


def render_stacked(height: int = 640, dark: bool = False) -> Image.Image:
    s = height / STACK_H
    w = round(STACK_W * s)
    img = Image.new("RGBA", (w, height), (0, 0, 0, 0))
    m = round(360 * s)
    img.alpha_composite(render_mark(m), (round((w - m) / 2), round(24 * s)))
    d = ImageDraw.Draw(img)
    word = _hex("#FFFFFF" if dark else INK)
    accent = _hex(BLUE_BRAND_DARK if dark else BLUE_BRAND)
    cx = w / 2
    _spaced(d, (cx, 520 * s), WORDMARK, font(BOLD, round(120 * s)), word, 4 * s, anchor="ms")
    d.text((cx, 586 * s), f"{TAGLINE_1} {TAGLINE_2.split(' · ')[0]}", font=font(SEMI, round(26 * s)),
           fill=accent, anchor="ms")
    _spaced(d, (cx, 626 * s), "ASBL · RD CONGO", font(BOLD, round(26 * s)), AMBER + (255,), 10 * s, anchor="ms")
    return img


def render_og(dark_bg: bool = True) -> Image.Image:
    """Image de partage (Open Graph 1200x630) : fond bleu, logo blanc."""
    w, h = 1200, 630
    bg = _gradient(1200).resize((w, h))
    img = bg.copy()
    logo = render_logo(250, dark=True)
    img.alpha_composite(logo, ((w - logo.width) // 2, 150))
    d = ImageDraw.Draw(img)
    d.text((w / 2, 520), "Bukavu · Sud-Kivu · République Démocratique du Congo", font=font(SEMI, 34),
           fill=(255, 255, 255, 230), anchor="ms")
    return img


# ----------------------------------------------------------------------------- Ecriture

def write(path: Path, data: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8", newline="\n")
    print("ecrit", path.relative_to(ROOT))


def save_png(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)
    print("ecrit", path.relative_to(ROOT))


def save_ico(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("ecrit", path.relative_to(ROOT))


def opaque(img: Image.Image) -> Image.Image:
    base = Image.new("RGBA", img.size, BLUE_BOTTOM + (255,))
    base.alpha_composite(img)
    return base.convert("RGB")


def brand_assets() -> None:
    write(OUT / f"{FILE_PREFIX}-embleme.svg", mark_svg())
    write(OUT / f"{FILE_PREFIX}-embleme-mono.svg", mono_svg())
    write(OUT / f"{FILE_PREFIX}-embleme-blanc.svg", mono_svg("#FFFFFF"))
    write(OUT / f"{FILE_PREFIX}-logo.svg", logo_svg())
    write(OUT / f"{FILE_PREFIX}-logo-sombre.svg", logo_svg(dark=True))
    write(OUT / f"{FILE_PREFIX}-logo-vertical.svg", stacked_svg())
    write(OUT / f"{FILE_PREFIX}-logo-vertical-sombre.svg", stacked_svg(dark=True))
    for px in (1024, 512, 256, 128):
        save_png(render_mark(px), OUT / "png" / f"{FILE_PREFIX}-embleme-{px}.png")
    save_png(render_mono(1024, (11, 95, 176)), OUT / "png" / f"{FILE_PREFIX}-embleme-mono.png")
    save_png(render_logo(320), OUT / "png" / f"{FILE_PREFIX}-logo.png")
    save_png(render_logo(320, dark=True), OUT / "png" / f"{FILE_PREFIX}-logo-sombre.png")
    save_png(render_stacked(640), OUT / "png" / f"{FILE_PREFIX}-logo-vertical.png")
    save_png(render_stacked(640, dark=True), OUT / "png" / f"{FILE_PREFIX}-logo-vertical-sombre.png")
    save_png(render_og().convert("RGB"), OUT / "png" / f"{FILE_PREFIX}-partage-1200x630.png")
    save_ico(render_mark(256), OUT / "favicon.ico")


def site_assets() -> None:
    if not SITE.exists():
        return
    brand = SITE / "assets" / "brand"
    write(brand / "logo.svg", logo_svg())
    write(brand / "logo-sombre.svg", logo_svg(dark=True))
    write(brand / "embleme.svg", mark_svg())
    write(brand / "embleme-blanc.svg", mono_svg("#FFFFFF"))
    save_ico(render_mark(256), SITE / "favicon.ico")
    save_png(opaque(render_mark(180, full_bleed=True)), brand / "apple-touch-icon.png")
    save_png(render_mark(192), brand / "icon-192.png")
    save_png(render_mark(512), brand / "icon-512.png")
    save_png(render_og().convert("RGB"), brand / "partage.png")


def doc_assets() -> None:
    if not DOC.exists():
        return
    save_png(render_logo(320), DOC / "assets" / "logo.png")
    save_png(render_stacked(640), DOC / "assets" / "logo-vertical.png")
    save_png(render_mark(512), DOC / "assets" / "embleme.png")


def main() -> None:
    brand_assets()
    site_assets()
    doc_assets()


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
