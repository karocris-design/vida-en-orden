#!/usr/bin/env python3
"""
Generador local de logos en alta calidad (PNG 1080x1080 / 1600x500 + SVG)
para VIDA EN ORDEN (Instagram, TikTok, Pinterest, WhatsApp, Linktree).
Usa exactamente los tokens oficiales de marca/design-tokens.json.
"""

import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

MARCA_DIR = Path(__file__).resolve().parent
OUT_DIR = MARCA_DIR / "logos"
OUT_DIR.mkdir(parents=True, exist_ok=True)

GOOGLE_FONTS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,600;0,700;1,400;1,500&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
"""


def icon_svg(stroke="#FAF7F2", accent="#C67D5B", size=240) -> str:
    """Emblema editorial VIDA EN ORDEN: círculo de calma + cuadrícula de orden + punto central terracota."""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="60" cy="60" r="52" stroke="{stroke}" stroke-width="3.6"/>
      <circle cx="60" cy="60" r="38" stroke="{stroke}" stroke-width="1.6" stroke-opacity="0.38"/>
      <line x1="60" y1="14" x2="60" y2="106" stroke="{stroke}" stroke-width="2.6" stroke-linecap="round"/>
      <line x1="14" y1="60" x2="106" y2="60" stroke="{stroke}" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M40 24.5C34.5 34.8 31.5 47 31.5 60C31.5 73 34.5 85.2 40 95.5" stroke="{stroke}" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
      <path d="M80 24.5C85.5 34.8 88.5 47 88.5 60C88.5 73 85.5 85.2 80 95.5" stroke="{stroke}" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
      <path d="M24.5 40C34.8 34.5 47 31.5 60 31.5C73 31.5 85.2 34.5 95.5 40" stroke="{stroke}" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
      <path d="M24.5 80C34.8 85.5 47 88.5 60 88.5C73 88.5 85.2 85.5 95.5 80" stroke="{stroke}" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
      <circle cx="60" cy="60" r="7.5" fill="{accent}"/>
    </svg>
    """


def render_html(page, html: str, width: int, height: int, out_path: Path) -> None:
    page.set_viewport_size({"width": width, "height": height})
    page.set_content(html, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(200)
    page.screenshot(path=str(out_path))
    print(f"✓ {out_path.relative_to(MARCA_DIR.parent)}")


def main() -> None:
    # Guardar SVG vectorial puro del emblema (fondo verde salvia circular)
    svg_standalone = """<svg width="1080" height="1080" viewBox="0 0 1080 1080" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect width="1080" height="1080" fill="#4A5D4E"/>
  <circle cx="540" cy="540" r="468" stroke="#FAF7F2" stroke-opacity="0.16" stroke-width="6"/>
  <g transform="translate(210, 210) scale(5.5)">
    <circle cx="60" cy="60" r="52" stroke="#FAF7F2" stroke-width="3.6"/>
    <circle cx="60" cy="60" r="38" stroke="#FAF7F2" stroke-width="1.6" stroke-opacity="0.38"/>
    <line x1="60" y1="14" x2="60" y2="106" stroke="#FAF7F2" stroke-width="2.6" stroke-linecap="round"/>
    <line x1="14" y1="60" x2="106" y2="60" stroke="#FAF7F2" stroke-width="2.6" stroke-linecap="round"/>
    <path d="M40 24.5C34.5 34.8 31.5 47 31.5 60C31.5 73 34.5 85.2 40 95.5" stroke="#FAF7F2" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
    <path d="M80 24.5C85.5 34.8 88.5 47 88.5 60C88.5 73 85.5 85.2 80 95.5" stroke="#FAF7F2" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
    <path d="M24.5 40C34.8 34.5 47 31.5 60 31.5C73 31.5 85.2 34.5 95.5 40" stroke="#FAF7F2" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
    <path d="M24.5 80C34.8 85.5 47 88.5 60 88.5C73 88.5 85.2 85.5 95.5 80" stroke="#FAF7F2" stroke-width="2.2" stroke-linecap="round" stroke-opacity="0.82"/>
    <circle cx="60" cy="60" r="7.5" fill="#C67D5B"/>
  </g>
</svg>
"""
    (OUT_DIR / "logo-icono-verde.svg").write_text(svg_standalone, encoding="utf-8")
    print("✓ marca/logos/logo-icono-verde.svg")

    chrome_path = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    launch_kwargs = {"headless": True}
    if chrome_path:
        launch_kwargs["executable_path"] = chrome_path

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        ctx = browser.new_context(viewport={"width": 1080, "height": 1080}, device_scale_factor=2)
        page = ctx.new_page()

        # 1. Logo Perfil Verde Salvia (RECOMENDADO para Instagram, TikTok, WhatsApp, Linktree)
        # Diseñado con zona segura circular perfecta y texto grande muy legible en miniatura.
        html_verde = f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
        <style>
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{
            width: 1080px; height: 1080px;
            background: radial-gradient(circle at 50% 34%, #576D5C 0%, #4A5D4E 58%, #3B4B3E 100%);
            display: flex; align-items: center; justify-content: center;
            font-family: 'Plus Jakarta Sans', sans-serif;
            position: relative; overflow: hidden;
          }}
          .ring {{
            position: absolute;
            width: 920px; height: 920px;
            border-radius: 50%;
            border: 3px solid rgba(250, 247, 242, 0.20);
          }}
          .wrap {{
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            text-align: center; gap: 34px; z-index: 2; padding: 80px;
          }}
          .title {{
            font-family: 'Lora', Georgia, serif;
            font-size: 98px;
            font-weight: 700;
            letter-spacing: 0.06em;
            line-height: 1.04;
            color: #FAF7F2;
          }}
          .divider {{
            width: 112px; height: 5px; border-radius: 99px;
            background: #C67D5B;
          }}
          .slogan {{
            font-family: 'Lora', Georgia, serif;
            font-style: italic;
            font-size: 42px;
            font-weight: 400;
            letter-spacing: 0.02em;
            color: rgba(250, 247, 242, 0.88);
          }}
        </style></head><body>
          <div class="ring"></div>
          <div class="wrap">
            {icon_svg(stroke="#FAF7F2", accent="#C67D5B", size=285)}
            <div class="title">VIDA<br>EN ORDEN</div>
            <div class="divider"></div>
            <div class="slogan">Menos ruido. Más vida.</div>
          </div>
        </body></html>"""
        render_html(page, html_verde, 1080, 1080, OUT_DIR / "logo-perfil-verde.png")

        # 2. Logo Perfil Crema Editorial (alternativa luminosa para Pinterest / Linktree / Web)
        html_crema = f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
        <style>
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{
            width: 1080px; height: 1080px;
            background: radial-gradient(circle at 50% 35%, #FFFFFF 0%, #FAF7F2 65%, #F2ECE1 100%);
            display: flex; align-items: center; justify-content: center;
            font-family: 'Plus Jakarta Sans', sans-serif;
            position: relative; overflow: hidden;
          }}
          .ring {{
            position: absolute;
            width: 920px; height: 920px;
            border-radius: 50%;
            border: 4px solid rgba(74, 93, 78, 0.22);
          }}
          .wrap {{
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            text-align: center; gap: 34px; z-index: 2; padding: 80px;
          }}
          .title {{
            font-family: 'Lora', Georgia, serif;
            font-size: 98px;
            font-weight: 700;
            letter-spacing: 0.06em;
            line-height: 1.04;
            color: #232320;
          }}
          .divider {{
            width: 112px; height: 5px; border-radius: 99px;
            background: #C67D5B;
          }}
          .slogan {{
            font-family: 'Lora', Georgia, serif;
            font-style: italic;
            font-size: 42px;
            font-weight: 500;
            color: #4A5D4E;
          }}
        </style></head><body>
          <div class="ring"></div>
          <div class="wrap">
            {icon_svg(stroke="#4A5D4E", accent="#C67D5B", size=285)}
            <div class="title">VIDA<br>EN ORDEN</div>
            <div class="divider"></div>
            <div class="slogan">Menos ruido. Más vida.</div>
          </div>
        </body></html>"""
        render_html(page, html_crema, 1080, 1080, OUT_DIR / "logo-perfil-crema.png")

        # 3. Logo Solo Ícono (ultralimpio para tamaños muy chicos o marcas de agua)
        html_icono = f"""<!doctype html><html><head><meta charset="utf-8">
        <style>
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{
            width: 1080px; height: 1080px;
            background: radial-gradient(circle at 50% 34%, #576D5C 0%, #4A5D4E 58%, #3B4B3E 100%);
            display: flex; align-items: center; justify-content: center;
            position: relative;
          }}
          .ring {{
            position: absolute;
            width: 920px; height: 920px;
            border-radius: 50%;
            border: 3px solid rgba(250, 247, 242, 0.18);
          }}
        </style></head><body>
          <div class="ring"></div>
          {icon_svg(stroke="#FAF7F2", accent="#C67D5B", size=620)}
        </body></html>"""
        render_html(page, html_icono, 1080, 1080, OUT_DIR / "logo-icono-verde.png")

        # 4. Logo Horizontal HD (1600x500 — para encabezados, banners, PDFs o YouTube/Facebook)
        html_horiz = f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
        <style>
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{
            width: 1600px; height: 500px;
            background: #FAF7F2;
            display: flex; align-items: center; justify-content: center;
            font-family: 'Plus Jakarta Sans', sans-serif;
          }}
          .row {{
            display: flex; align-items: center; gap: 56px;
          }}
          .badge {{
            width: 250px; height: 250px; border-radius: 50%;
            background: radial-gradient(circle at 50% 34%, #576D5C 0%, #4A5D4E 65%, #3B4B3E 100%);
            display: flex; align-items: center; justify-content: center;
            box-shadow: 0 18px 40px rgba(35, 35, 32, 0.10);
          }}
          .text {{ display: flex; flex-direction: column; gap: 14px; }}
          .title {{
            font-family: 'Lora', Georgia, serif;
            font-size: 98px;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #232320;
            line-height: 1;
          }}
          .subrow {{ display: flex; align-items: center; gap: 22px; }}
          .bar {{ width: 64px; height: 4px; border-radius: 99px; background: #C67D5B; }}
          .slogan {{
            font-family: 'Lora', Georgia, serif;
            font-style: italic;
            font-size: 40px;
            color: #4A5D4E;
          }}
        </style></head><body>
          <div class="row">
            <div class="badge">
              {icon_svg(stroke="#FAF7F2", accent="#C67D5B", size=176)}
            </div>
            <div class="text">
              <div class="title">VIDA EN ORDEN</div>
              <div class="subrow">
                <div class="bar"></div>
                <div class="slogan">Menos ruido. Más vida.</div>
              </div>
            </div>
          </div>
        </body></html>"""
        render_html(page, html_horiz, 1600, 500, OUT_DIR / "logo-horizontal-hd.png")

        # 5. Portada horizontal para Página de Facebook (1640x624 exacto = 820x312 @ 2x)
        # Todo el contenido vive dentro de la zona segura central (600x260) para que NO se corte
        # en celular ni lo tape la foto de perfil circular en computadora.
        html_fb = f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
        <style>
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{
            width: 820px; height: 312px;
            background: radial-gradient(circle at 50% 30%, #576D5C 0%, #4A5D4E 58%, #364539 100%);
            display: flex; align-items: center; justify-content: center;
            font-family: 'Plus Jakarta Sans', sans-serif;
            position: relative; overflow: hidden;
          }}
          .top-accent {{
            position: absolute; top: 0; left: 0; right: 0; height: 6px;
            background: linear-gradient(90deg, #C67D5B 0%, #E5C1A8 50%, #C67D5B 100%);
          }}
          .halo-left {{
            position: absolute; left: -120px; top: -90px;
            width: 340px; height: 340px; border-radius: 50%;
            border: 1.5px solid rgba(250, 247, 242, 0.10);
          }}
          .halo-right {{
            position: absolute; right: -110px; bottom: -110px;
            width: 360px; height: 360px; border-radius: 50%;
            border: 1.5px solid rgba(250, 247, 242, 0.10);
          }}
          .safe {{
            width: 580px;
            display: flex; flex-direction: column; align-items: center; text-align: center;
            gap: 11px; z-index: 2;
            padding-bottom: 6px;
          }}
          .brand-row {{
            display: flex; align-items: center; gap: 16px;
          }}
          .title {{
            font-family: 'Lora', Georgia, serif;
            font-size: 46px;
            font-weight: 700;
            letter-spacing: 0.08em;
            color: #FAF7F2;
            line-height: 1;
          }}
          .divider {{
            width: 72px; height: 3px; border-radius: 99px; background: #C67D5B;
          }}
          .slogan {{
            font-family: 'Lora', Georgia, serif;
            font-style: italic;
            font-size: 22px;
            color: rgba(250, 247, 242, 0.92);
          }}
          .pill {{
            margin-top: 4px;
            padding: 7px 18px;
            border-radius: 999px;
            background: rgba(250, 247, 242, 0.13);
            border: 1px solid rgba(250, 247, 242, 0.28);
            color: #FAF7F2;
            font-size: 13.5px;
            font-weight: 600;
            letter-spacing: 0.04em;
          }}
        </style></head><body>
          <div class="top-accent"></div>
          <div class="halo-left"></div>
          <div class="halo-right"></div>
          <div class="safe">
            <div class="brand-row">
              {icon_svg(stroke="#FAF7F2", accent="#C67D5B", size=58)}
              <div class="title">VIDA EN ORDEN</div>
            </div>
            <div class="divider"></div>
            <div class="slogan">Menos ruido. Más vida.</div>
            <div class="pill">Sistema práctico de 10 min/día · Mente · Tiempo · Energía · Dinero</div>
          </div>
        </body></html>"""
        render_html(page, html_fb, 820, 312, OUT_DIR / "portada-facebook-hd.png")

        # 6. Banner horizontal para Canal de YouTube (2560x1440 exacto = 1280x720 @ 2x)
        # Zona segura oficial de YouTube visible en TODOS los dispositivos (celular/desktop/TV):
        # 1546x423 px centrada (= 773x211 px en escala 1x). Mantenemos todo el contenido dentro de 680x175 px.
        html_yt = f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
        <style>
          * {{ box-sizing: border-box; margin: 0; padding: 0; }}
          body {{
            width: 1280px; height: 720px;
            background: radial-gradient(circle at 50% 48%, #4F6454 0%, #37483B 54%, #212D24 100%);
            display: flex; align-items: center; justify-content: center;
            font-family: 'Plus Jakarta Sans', sans-serif;
            position: relative; overflow: hidden;
          }}
          .band-bg {{
            position: absolute; left: 0; right: 0; top: 254px; height: 212px;
            background: linear-gradient(90deg, rgba(20, 30, 23, 0.35) 0%, rgba(20, 30, 23, 0.08) 25%, rgba(20, 30, 23, 0.08) 75%, rgba(20, 30, 23, 0.35) 100%);
            border-top: 1px solid rgba(250, 247, 242, 0.12);
            border-bottom: 1px solid rgba(250, 247, 242, 0.12);
          }}
          .ring-a {{
            position: absolute; width: 620px; height: 620px; border-radius: 50%;
            left: -180px; top: 50px;
            border: 1.5px solid rgba(250, 247, 242, 0.09);
          }}
          .ring-b {{
            position: absolute; width: 680px; height: 680px; border-radius: 50%;
            right: -200px; top: 20px;
            border: 1.5px solid rgba(217, 107, 67, 0.16);
          }}
          .safe-yt {{
            width: 680px;
            height: 184px;
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            text-align: center; gap: 9px; z-index: 2;
          }}
          .brand-row {{
            display: flex; align-items: center; gap: 16px;
          }}
          .title {{
            font-family: 'Lora', Georgia, serif;
            font-size: 46px;
            font-weight: 700;
            letter-spacing: 0.09em;
            color: #FAF7F2;
            line-height: 1;
          }}
          .divider {{
            width: 78px; height: 3.5px; border-radius: 99px; background: #D96B43;
          }}
          .slogan {{
            font-family: 'Lora', Georgia, serif;
            font-style: italic;
            font-size: 21px;
            color: rgba(250, 247, 242, 0.92);
          }}
          .pill {{
            margin-top: 3px;
            padding: 6px 18px;
            border-radius: 999px;
            background: rgba(250, 247, 242, 0.14);
            border: 1px solid rgba(250, 247, 242, 0.30);
            color: #FAF7F2;
            font-size: 13px;
            font-weight: 700;
            letter-spacing: 0.05em;
          }}
        </style></head><body>
          <div class="band-bg"></div>
          <div class="ring-a"></div>
          <div class="ring-b"></div>
          <div class="safe-yt">
            <div class="brand-row">
              {icon_svg(stroke="#FAF7F2", accent="#D96B43", size=56)}
              <div class="title">VIDA EN ORDEN</div>
            </div>
            <div class="divider"></div>
            <div class="slogan">Menos ruido. Más vida.</div>
            <div class="pill">Orden práctico en 10 min/día · Mente · Tiempo · Energía · Dinero</div>
          </div>
        </body></html>"""
        render_html(page, html_yt, 1280, 720, OUT_DIR / "banner-youtube-2560x1440.png")

        browser.close()

    print("\nListo: 6 logos/portadas HD + 1 SVG generados en marca/logos/")


if __name__ == "__main__":
    main()
