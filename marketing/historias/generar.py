#!/usr/bin/env python3
"""
Generador 100% local de las 3 Historias Destacadas de Instagram (5 pantallas 1080x1920
+ 3 portadas circulares 1080x1080) para VIDA EN ORDEN.
Costo: $0 (Python + Playwright local, sin créditos).
"""

import base64
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

HIST_DIR = Path(__file__).resolve().parent
REPO_ROOT = HIST_DIR.parent.parent
DEMOS_DIR = REPO_ROOT / "marketing" / "reels" / "public" / "demos"
OUT_DIR = HIST_DIR / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

GOOGLE_FONTS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,600;0,700;1,400;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
"""


def b64_img(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def brand_badge_svg(size=46) -> str:
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none">
      <circle cx="60" cy="60" r="56" fill="#4A5D4E"/>
      <circle cx="60" cy="60" r="42" stroke="#FAF7F2" stroke-width="4"/>
      <line x1="60" y1="22" x2="60" y2="98" stroke="#FAF7F2" stroke-width="3.2" stroke-linecap="round"/>
      <line x1="22" y1="60" x2="98" y2="60" stroke="#FAF7F2" stroke-width="3.2" stroke-linecap="round"/>
      <circle cx="60" cy="60" r="7.5" fill="#C67D5B"/>
    </svg>
    """


def render(page, html: str, width: int, height: int, filename: str) -> None:
    page.set_viewport_size({"width": width, "height": height})
    page.set_content(html, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(180)
    out_path = OUT_DIR / filename
    page.screenshot(path=str(out_path))
    print(f"✓ marketing/historias/output/{filename}")


def cover_html(icon_markup: str, label: str) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        width: 1080px; height: 1080px;
        background: radial-gradient(circle at 50% 35%, #576D5C 0%, #4A5D4E 60%, #3B4B3E 100%);
        display: flex; align-items: center; justify-content: center;
        position: relative; font-family: 'Plus Jakarta Sans', sans-serif;
      }}
      .ring {{
        position: absolute; width: 880px; height: 880px; border-radius: 50%;
        border: 4px solid rgba(250, 247, 242, 0.22);
      }}
      .inner {{
        display: flex; flex-direction: column; align-items: center; gap: 36px; z-index: 2;
      }}
      .lbl {{
        font-size: 46px; font-weight: 700; letter-spacing: 0.14em;
        text-transform: uppercase; color: rgba(250, 247, 242, 0.92);
      }}
    </style></head><body>
      <div class="ring"></div>
      <div class="inner">
        {icon_markup}
        <div class="lbl">{label}</div>
      </div>
    </body></html>"""


def story_shell(top_tag: str, body_html: str, footer_hint: str = "") -> str:
    footer_block = ""
    if footer_hint:
        footer_block = f"""
        <div class="sticker-zone">
          <div class="sticker-hint">{footer_hint}</div>
        </div>
        """
    return f"""<!doctype html><html><head><meta charset="utf-8">{GOOGLE_FONTS}
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        width: 1080px; height: 1920px;
        background: #FAF7F2;
        color: #232320;
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        padding: 150px 76px 140px;
        display: flex; flex-direction: column; justify-content: space-between;
        position: relative; overflow: hidden;
      }}
      .top-bar {{
        position: absolute; top: 0; left: 0; right: 0; height: 14px;
        background: linear-gradient(90deg, #4A5D4E 0%, #C67D5B 100%);
      }}
      .header {{
        display: flex; align-items: center; justify-content: space-between;
      }}
      .brand {{
        display: flex; align-items: center; gap: 16px;
      }}
      .brand-name {{
        font-size: 26px; font-weight: 800; letter-spacing: 0.12em; color: #232320;
      }}
      .tag {{
        padding: 10px 24px; border-radius: 999px;
        background: #E7ECE8; color: #3B4B3E;
        font-size: 24px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
      }}
      .main {{
        flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 38px;
        margin: 28px 0;
      }}
      h1 {{
        font-family: 'Lora', Georgia, serif;
        font-size: 74px; font-weight: 700; line-height: 1.12; color: #232320;
      }}
      .accent {{ color: #C67D5B; }}
      .green {{ color: #4A5D4E; }}
      .lead {{
        font-size: 36px; line-height: 1.42; color: #5C5851;
      }}
      .card {{
        background: #FFFFFF; border: 2px solid #E4DDD0; border-radius: 32px;
        padding: 36px 40px; box-shadow: 0 14px 36px rgba(35, 35, 32, 0.05);
      }}
      .step-list {{ display: flex; flex-direction: column; gap: 24px; }}
      .step-item {{
        display: flex; align-items: flex-start; gap: 24px;
        background: #FFFFFF; border: 2px solid #E4DDD0; border-left: 10px solid #4A5D4E;
        border-radius: 26px; padding: 28px 32px;
      }}
      .step-num {{
        width: 60px; height: 60px; border-radius: 18px; background: #4A5D4E; color: #FAF7F2;
        font-family: 'Lora', serif; font-size: 30px; font-weight: 700;
        display: flex; align-items: center; justify-content: center; flex-shrink: 0;
      }}
      .step-title {{ font-size: 32px; font-weight: 700; color: #232320; margin-bottom: 6px; }}
      .step-desc {{ font-size: 27px; line-height: 1.38; color: #5C5851; }}
      .dims {{
        display: flex; flex-wrap: wrap; gap: 16px;
      }}
      .dim-pill {{
        padding: 16px 28px; border-radius: 999px; background: #FFFFFF;
        border: 2px solid #E4DDD0; font-size: 28px; font-weight: 700; color: #232320;
        display: flex; align-items: center; gap: 12px;
      }}
      .dot {{ width: 16px; height: 16px; border-radius: 50%; display: inline-block; }}
      .quote {{
        border-left: 8px solid #C67D5B; padding: 14px 28px;
        font-family: 'Lora', serif; font-style: italic; font-size: 38px;
        color: #4A5D4E; background: #F2ECE1; border-radius: 0 22px 22px 0;
      }}
      .phone-wrap {{
        display: flex; justify-content: center;
      }}
      .phone {{
        width: 530px; height: 920px; border-radius: 52px;
        background: #1F1F1C; padding: 14px;
        box-shadow: 0 26px 68px rgba(35, 35, 32, 0.20);
        position: relative;
      }}
      .notch {{
        position: absolute; top: 24px; left: 50%; transform: translateX(-50%);
        width: 132px; height: 26px; border-radius: 20px; background: #141412; z-index: 10;
      }}
      .screen {{
        width: 100%; height: 100%; border-radius: 40px; overflow: hidden;
        background: #FAF7F2; display: flex; flex-direction: column;
      }}
      .safe-top {{ height: 42px; flex-shrink: 0; background: #FAF7F2; }}
      .screen img {{ width: 100%; height: auto; display: block; }}
      .chips {{
        display: flex; justify-content: center; flex-wrap: wrap; gap: 14px;
      }}
      .chip {{
        padding: 12px 24px; border-radius: 999px; background: #FFFFFF;
        border: 2px solid #E4DDD0; font-size: 25px; font-weight: 700; color: #3B4B3E;
      }}
      .sticker-zone {{
        min-height: 190px;
        display: flex; flex-direction: column; align-items: center; justify-content: flex-start;
        padding-top: 8px;
      }}
      .sticker-hint {{
        padding: 14px 32px; border-radius: 999px;
        background: #F2ECE1; color: #4A5D4E;
        font-size: 28px; font-weight: 700; letter-spacing: 0.02em;
      }}
    </style></head><body>
      <div class="top-bar"></div>
      <div class="header">
        <div class="brand">
          {brand_badge_svg(48)}
          <span class="brand-name">VIDA EN ORDEN</span>
        </div>
        <span class="tag">{top_tag}</span>
      </div>
      <div class="main">
        {body_html}
      </div>
      {footer_block}
    </body></html>"""


def main() -> None:
    chrome_path = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    launch_kwargs = {"headless": True}
    if chrome_path:
        launch_kwargs["executable_path"] = chrome_path

    radar_b64 = b64_img(DEMOS_DIR / "demo-test-radar.png")
    descarga_b64 = b64_img(DEMOS_DIR / "demo-descarga-mental.png")
    dinero_b64 = b64_img(DEMOS_DIR / "demo-dinero-321.png")

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        ctx = browser.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page = ctx.new_page()

        # --- 3 PORTADAS CIRCULARES PARA HISTORIAS DESTACADAS (1080x1080) ---
        icon_empieza = """
        <svg width="340" height="340" viewBox="0 0 120 120" fill="none">
          <circle cx="60" cy="60" r="50" stroke="#FAF7F2" stroke-width="3.6"/>
          <polygon points="60,24 72,60 60,96 48,60" stroke="#FAF7F2" stroke-width="3.2" fill="rgba(250,247,242,0.10)"/>
          <circle cx="60" cy="60" r="8" fill="#C67D5B"/>
        </svg>"""
        render(page, cover_html(icon_empieza, "Empieza"), 1080, 1080, "portada-01-empieza-aqui.png")

        icon_test = """
        <svg width="340" height="340" viewBox="0 0 120 120" fill="none">
          <polygon points="60,14 104,46 87,98 33,98 16,46" stroke="#FAF7F2" stroke-width="3.4" stroke-opacity="0.45"/>
          <polygon points="60,28 91,50 79,86 41,86 29,50" stroke="#FAF7F2" stroke-width="3.2" fill="rgba(250,247,242,0.14)"/>
          <circle cx="60" cy="28" r="5.5" fill="#C67D5B"/>
          <circle cx="91" cy="50" r="5.5" fill="#FAF7F2"/>
          <circle cx="79" cy="86" r="5.5" fill="#FAF7F2"/>
          <circle cx="41" cy="86" r="5.5" fill="#C67D5B"/>
          <circle cx="29" cy="50" r="5.5" fill="#FAF7F2"/>
        </svg>"""
        render(page, cover_html(icon_test, "Test"), 1080, 1080, "portada-02-test-gratis.png")

        icon_app = """
        <svg width="340" height="340" viewBox="0 0 120 120" fill="none">
          <rect x="20" y="24" width="80" height="76" rx="16" stroke="#FAF7F2" stroke-width="3.6"/>
          <line x1="20" y1="46" x2="100" y2="46" stroke="#FAF7F2" stroke-width="3"/>
          <line x1="42" y1="14" x2="42" y2="32" stroke="#FAF7F2" stroke-width="4" stroke-linecap="round"/>
          <line x1="78" y1="14" x2="78" y2="32" stroke="#FAF7F2" stroke-width="4" stroke-linecap="round"/>
          <text x="60" y="83" text-anchor="middle" fill="#FAF7F2" font-family="Lora, Georgia, serif" font-size="34" font-weight="700">30</text>
          <circle cx="88" cy="86" r="6" fill="#C67D5B"/>
        </svg>"""
        render(page, cover_html(icon_app, "App 30D"), 1080, 1080, "portada-03-app-30-dias.png")

        # --- DESTACADA 1: EMPIEZA AQUÍ (2 PANTALLAS) ---
        body_e1 = """
        <h1>¿Qué es <span class="green">VIDA EN ORDEN</span>?</h1>
        <p class="lead">Un sistema práctico de <b>10 minutos al día</b> para bajar el ruido mental y recuperar el control de tu semana, sin rutinas imposibles ni perfección.</p>
        <div class="dims">
          <div class="dim-pill"><span class="dot" style="background:#4A5D4E"></span>Mente</div>
          <div class="dim-pill"><span class="dot" style="background:#C67D5B"></span>Tiempo</div>
          <div class="dim-pill"><span class="dot" style="background:#6E8572"></span>Energía</div>
          <div class="dim-pill"><span class="dot" style="background:#9B7B54"></span>Dinero</div>
          <div class="dim-pill"><span class="dot" style="background:#5F6F7E"></span>Hábitos</div>
        </div>
        <div class="quote">“Menos ruido. Más vida. Un paso corto que sí puedes sostener.”</div>
        """
        render(
            page,
            story_shell("Empieza aquí · 1/2", body_e1, "Desliza a la siguiente pantalla →"),
            1080,
            1920,
            "01-empieza-aqui-pantalla-1.png",
        )

        body_e2 = """
        <h1>Cómo empezar <span class="accent">gratis hoy</span></h1>
        <div class="step-list">
          <div class="step-item">
            <div class="step-num">1</div>
            <div>
              <div class="step-title">Haz el Test V.I.D.A. (3 min)</div>
              <div class="step-desc">Sin correo ni contraseña. Ves en una gráfica qué área te pesa más hoy.</div>
            </div>
          </div>
          <div class="step-item" style="border-left-color:#C67D5B">
            <div class="step-num" style="background:#C67D5B">2</div>
            <div>
              <div class="step-title">Prueba gratis el Día 1 de la App</div>
              <div class="step-desc">Incluye la Descarga Mental de 3 min y 1 gasto de ejemplo en Dinero 3–2–1.</div>
            </div>
          </div>
          <div class="step-item" style="border-left-color:#9B7B54">
            <div class="step-num" style="background:#9B7B54">3</div>
            <div>
              <div class="step-title">Si te sirve, activa 30 Días</div>
              <div class="step-desc">App interactiva + Cuaderno PDF con pago único (sin suscripciones).</div>
            </div>
          </div>
        </div>
        """
        render(
            page,
            story_shell("Empieza aquí · 2/2", body_e2, "👇 Toca el enlace aquí abajo"),
            1080,
            1920,
            "02-empieza-aqui-pantalla-2.png",
        )

        # --- DESTACADA 2: TEST GRATIS (1 PANTALLA CON RADAR REAL) ---
        body_test = f"""
        <h1 style="font-size:62px; text-align:center;">Descubre en 3 min qué área <span class="green">te roba calma</span></h1>
        <div class="phone-wrap">
          <div class="phone">
            <div class="notch"></div>
            <div class="screen">
              <div class="safe-top"></div>
              <img src="{radar_b64}" alt="Radar Test VIDA"/>
            </div>
          </div>
        </div>
        <div class="chips">
          <span class="chip">✓ 100% gratis</span>
          <span class="chip">✓ Sin crear cuenta</span>
          <span class="chip">✓ Tip práctico hoy</span>
        </div>
        """
        render(
            page,
            story_shell("Test V.I.D.A. Gratis", body_test, "👇 Haz tu Test gratis aquí abajo"),
            1080,
            1920,
            "03-test-gratis-radar.png",
        )

        # --- DESTACADA 3: APP 30 DÍAS (2 PANTALLAS CON DEMOS REALES) ---
        body_app1 = f"""
        <h1 style="font-size:60px; text-align:center;">Por dentro de la App:<br><span class="green">Descarga Mental (3 min)</span></h1>
        <div class="phone-wrap">
          <div class="phone">
            <div class="notch"></div>
            <div class="screen">
              <div class="safe-top"></div>
              <img src="{descarga_b64}" alt="Descarga Mental 3 min"/>
            </div>
          </div>
        </div>
        <div class="chips">
          <span class="chip">✓ Abierta gratis en el Día 1</span>
          <span class="chip">✓ Temporizador 03:00</span>
        </div>
        """
        render(
            page,
            story_shell("App 30 Días · 1/2", body_app1, "Siguiente: Regla 3–2–1 del dinero →"),
            1080,
            1920,
            "04-app-descarga-mental.png",
        )

        body_app2 = f"""
        <h1 style="font-size:58px; text-align:center;">Controla fugas en 10 seg:<br><span class="accent">Dinero Regla 3–2–1</span></h1>
        <div class="phone-wrap">
          <div class="phone">
            <div class="notch"></div>
            <div class="screen">
              <div class="safe-top"></div>
              <img src="{dinero_b64}" alt="Dinero Regla 3-2-1"/>
            </div>
          </div>
        </div>
        <div class="chips">
          <span class="chip">Necesario (3) · Útil (2) · Impulso (1)</span>
        </div>
        """
        render(
            page,
            story_shell("App 30 Días · 2/2", body_app2, "👇 Prueba el Día 1 gratis aquí abajo"),
            1080,
            1920,
            "05-app-dinero-321.png",
        )

        browser.close()

    print("\nListo: 3 portadas + 5 pantallas de Historias Destacadas generadas en marketing/historias/output/")


if __name__ == "__main__":
    main()
