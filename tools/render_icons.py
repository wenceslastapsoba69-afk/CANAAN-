#!/usr/bin/env python3
"""CANAAN Android : génère les icônes et l'image de démarrage à partir du logo du site.

Même rendu que scripts/brand/render_assets.py du site (carré au dégradé de la marque, « C » blanc
en Bricolage Grotesque gras), adapté aux formats Android :
- icône classique (Android 7 et avant) : carré arrondi ;
- icône adaptative (Android 8 et plus) : fond dégradé + « C » au premier plan, zone visible de 72 dp sur 108 dp ;
- icône monochrome (Android 13, icônes à thème) : « C » seul ;
- icône des alertes (barre d'état) : « C » seul, en blanc ;
- image de démarrage : carré arrondi.

Utilisation : python3 tools/render_icons.py [--font chemin/BricolageGrotesque.ttf]
Sans --font, la police est chargée depuis Google Fonts (accès Internet nécessaire).
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import io
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

RES = Path(__file__).resolve().parents[1] / "app" / "src" / "main" / "res"
FONTS_CSS = "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700&display=block"
# Mêmes couleurs que le site (src/styles.css, bg-brand-gradient).
C0, C1, C2 = "oklch(0.55 0.17 35)", "oklch(0.62 0.16 55)", "oklch(0.79 0.14 80)"
FOREGROUND = "oklch(0.985 0.01 85)"
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def font_css(font: Path | None) -> str:
    if font:
        # Police intégrée à la page : une page sans adresse ne peut pas lire un fichier local.
        data = base64.b64encode(font.read_bytes()).decode()
        return (f'<style>@font-face{{font-family:"Bricolage Grotesque";'
                f'src:url(data:font/ttf;base64,{data}) format("truetype");font-weight:200 800;}}</style>')
    return f'<link rel="stylesheet" href="{FONTS_CSS}">'


def page(font: Path | None, size: int, body: str) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">{font_css(font)}<style>
html,body{{margin:0;padding:0;background:transparent}}
#box{{position:relative;width:{size}px;height:{size}px;overflow:hidden}}
.c{{display:flex;align-items:center;justify-content:center;color:{FOREGROUND};
font-family:"Bricolage Grotesque",sans-serif;font-weight:700;letter-spacing:-0.015em;
font-variation-settings:"opsz" 18}}
</style></head><body><div id="box">{body}</div></body></html>"""


def mark(size: int, rounded: bool) -> str:
    """Logo de l'en-tête du site (36 px, rayon 10 px, texte 18 px, interligne 28 px) à l'échelle."""
    k = size / 36
    radius = 10 * k if rounded else 0
    return (f'<div class="c" style="width:{size}px;height:{size}px;border-radius:{radius}px;'
            f'background-image:linear-gradient(135deg,{C0} 0%,{C1} 55%,{C2} 100%);'
            f'font-size:{18 * k}px;line-height:{28 * k}px">C</div>')


def adaptive_background(size: int) -> str:
    """Calque de fond 108 dp : le dégradé complet du site occupe exactement la zone visible de 72 dp."""
    return (f'<div style="width:{size}px;height:{size}px;background-image:linear-gradient(135deg,'
            f'{C0} 16.667%,{C1} 53.333%,{C2} 83.333%)"></div>')


def adaptive_letter(size: int) -> str:
    """Calque « C » 108 dp, même taille relative que sur le logo dans la zone visible de 72 dp."""
    k = (size * 72 / 108) / 36
    return (f'<div class="c" style="width:{size}px;height:{size}px;font-size:{18 * k}px;'
            f'line-height:{28 * k}px">C</div>')


async def shot(browser, font: Path | None, size: int, body: str) -> Image.Image:
    p = await browser.new_page(viewport={"width": size, "height": size}, device_scale_factor=1)
    await p.set_content(page(font, size, body), wait_until="load", timeout=60000)
    ok = await p.evaluate("""async () => {
        try { await document.fonts.load('700 100px "Bricolage Grotesque"'); } catch (e) { return false; }
        await document.fonts.ready;
        return [...document.fonts].some((f) => f.family.replace(/["']/g, "") === "Bricolage Grotesque" && f.status === "loaded"); }""")
    if not ok:
        raise SystemExit("Police Bricolage Grotesque non chargée : rendu annulé.")
    png = await p.locator("#box").screenshot(type="png", omit_background=True)
    await p.close()
    return Image.open(io.BytesIO(png)).convert("RGBA")


def status_icon(letter: Image.Image, px: int) -> Image.Image:
    """Icône des alertes dans la barre d'état : Android n'en garde que la forme. Le « C » occupe 20 dp sur 24."""
    alpha = letter.getchannel("A")
    alpha = alpha.crop(alpha.getbbox())
    height = round(px * 20 / 24)
    width = round(alpha.width * height / alpha.height)
    mask = Image.new("L", (px, px), 0)
    mask.paste(alpha.resize((width, height), Image.LANCZOS), ((px - width) // 2, (px - height) // 2))
    icon = Image.new("RGBA", (px, px), (255, 255, 255, 0))
    icon.putalpha(mask)
    return icon


def save(img: Image.Image, folder: str, name: str, px: int) -> None:
    out = RES / folder / name
    out.parent.mkdir(parents=True, exist_ok=True)
    img.resize((px, px), Image.LANCZOS).save(out, format="PNG", optimize=True)


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--font", type=Path, default=None)
    args = parser.parse_args()
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        big = 1024
        legacy = await shot(browser, args.font, big, mark(big, True))
        background = await shot(browser, args.font, big, adaptive_background(big))
        letter = await shot(browser, args.font, big, adaptive_letter(big))
        await browser.close()
    for density, scale in DENSITIES.items():
        save(legacy, f"mipmap-{density}", "ic_launcher.png", round(48 * scale))
        save(legacy, f"mipmap-{density}", "ic_launcher_round.png", round(48 * scale))
        save(background, f"mipmap-{density}", "ic_launcher_background.png", round(108 * scale))
        save(letter, f"mipmap-{density}", "ic_launcher_foreground.png", round(108 * scale))
        save(status_icon(letter, round(24 * scale)), f"drawable-{density}", "ic_alerte.png", round(24 * scale))
    # Image de démarrage : 128 dp, fournie en très haute densité (Android réduit pour les autres écrans).
    save(legacy, "drawable-xxxhdpi", "splash.png", 512)
    # Aperçu pour la page de téléchargement.
    legacy.resize((512, 512), Image.LANCZOS).save(RES.parents[3] / "docs" / "icone-canaan.png", format="PNG", optimize=True)


if __name__ == "__main__":
    asyncio.run(main())
