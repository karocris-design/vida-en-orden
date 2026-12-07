#!/usr/bin/env python3
"""
Captura automática y 100% local de pantallas reales de la Webapp VIDA EN ORDEN
para alimentar los Reels faceless de Remotion (marketing/reels/public/demos/).
Costo: $0 (Playwright + Chromium local, sin créditos).
"""

import http.server
import shutil
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

REELS_DIR = Path(__file__).resolve().parent
REPO_ROOT = REELS_DIR.parent.parent
OUT_DIR = REELS_DIR / "public" / "demos"
OUT_DIR.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

    def log_message(self, format, *args):
        pass


def main() -> None:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    chrome_path = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    launch_kwargs = {"headless": True}
    if chrome_path:
        launch_kwargs["executable_path"] = chrome_path

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = ctx.new_page()

        # 1. Demo Test V.I.D.A. (Resultados con radar real poblado)
        page.goto(f"http://127.0.0.1:{port}/producto/webapp/index.html", wait_until="networkidle")
        page.evaluate("""() => {
          const fake = {
            answers: {
              m1:2, m2:2, m3:2, m4:2,
              t1:2, t2:3, t3:2, t4:2,
              e1:3, e2:3, e3:3, e4:3,
              d1:2, d2:2, d3:2, d4:2,
              h1:3, h2:3, h3:3, h4:3
            },
            arrivalPhrase: 'Con muchas cosas en la cabeza y poco tiempo.',
            completed: true
          };
          localStorage.setItem('vida_en_orden_test_v1', JSON.stringify(fake));
        }""")
        page.reload(wait_until="networkidle")
        page.click("#btn-view-saved-result")
        page.wait_for_timeout(450)
        page.evaluate("""() => {
          const svg = document.querySelector('#radar-svg, .radar-wrap, svg');
          if (svg) {
            const card = svg.closest('section, .card') || svg;
            card.scrollIntoView({ behavior: 'instant', block: 'start' });
            window.scrollBy(0, -14);
          } else {
            window.scrollTo(0, 480);
          }
        }""")
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT_DIR / "demo-test-radar.png"))
        print("✓ public/demos/demo-test-radar.png")

        # 2. Demo Dinero Regla 3-2-1 (con 1 gasto real de $58 registrado en Impulso, sin banner ni toast tapando)
        page.goto(f"http://127.0.0.1:{port}/producto/webapp/sistema/index.html", wait_until="networkidle")
        page.wait_for_timeout(350)
        page.click("#btn-welcome-start")
        page.wait_for_timeout(250)
        page.click("button.nav-btn[data-tab='dinero']")
        page.wait_for_timeout(250)
        page.fill("#exp-desc", "Café y envío rápido")
        page.fill("#exp-amount", "58")
        page.click("#exp-cat-row button[data-cat='I']")
        page.click("#btn-add-expense")
        page.wait_for_timeout(300)
        page.evaluate("""() => {
          const toast = document.getElementById('toast');
          if (toast) toast.style.display = 'none';
          const banner = document.getElementById('demo-banner');
          if (banner) banner.style.display = 'none';
          window.scrollTo(0, 290);
        }""")
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT_DIR / "demo-dinero-321.png"))
        print("✓ public/demos/demo-dinero-321.png")

        # 3. Demo Descarga Mental de 3 minutos (con texto real mexicano + prioridades visibles)
        page.click("button.nav-btn[data-tab='sos']")
        page.wait_for_timeout(250)
        page.fill("#dump-text", "Pagar recibo CFE viernes / llevar chamarra tintorería / contestar WhatsApp escuela / revisar cobro $149 tarjeta")
        page.fill("#dump-top1", "Pagar recibo CFE antes de las 5 pm")
        page.fill("#dump-top2", "Contestar WhatsApp de la escuela")
        page.evaluate("""() => {
          const toast = document.getElementById('toast');
          if (toast) toast.style.display = 'none';
          window.scrollTo(0, 95);
        }""")
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT_DIR / "demo-descarga-mental.png"))
        print("✓ public/demos/demo-descarga-mental.png")

        # 4. Demo Día 1 con microacción y frase editorial visible
        page.click("button.nav-btn[data-tab='dias']")
        page.wait_for_timeout(250)
        page.evaluate("""() => {
          const toast = document.getElementById('toast');
          if (toast) toast.style.display = 'none';
          const det = document.querySelector('#day-content-area details');
          if (det) det.open = true;
          const card = document.querySelector('#day-content-area');
          if (card) card.scrollIntoView({ behavior: 'instant', block: 'start' });
          window.scrollBy(0, -14);
        }""")
        page.wait_for_timeout(250)
        page.screenshot(path=str(OUT_DIR / "demo-dia1-planb.png"))
        print("✓ public/demos/demo-dia1-planb.png")

        browser.close()

    httpd.shutdown()
    print("\nListo: 4 capturas reales generadas localmente en marketing/reels/public/demos/")


if __name__ == "__main__":
    main()
