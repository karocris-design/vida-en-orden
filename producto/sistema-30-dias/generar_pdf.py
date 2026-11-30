#!/usr/bin/env python3
"""
Generador Editorial de PDF — VIDA EN ORDEN (Sistema de 30 Días)
Produce dos ediciones limpias desde marca/design-tokens.json + contenido.json:
  1. Edición Digital Editorial (paleta crema/salvia/terracota)
  2. Edición Imprimible (fondo blanco, ahorro de tinta)

Limpia metadatos automáticamente con PyMuPDF para proteger el anonimato de la marca.
Funciona igual en Linux (nube) y macOS.
"""

import html
import json
import shutil
from pathlib import Path
import pymupdf
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent.parent
TOKENS_PATH = REPO_ROOT / "marca" / "design-tokens.json"
CONTENT_PATH = BASE_DIR / "contenido.json"
OUT_DIR = BASE_DIR / "output"


def esc(text: str) -> str:
    return html.escape(str(text or ""))


def logo_svg(size: int = 56, color: str = "#232320") -> str:
    """Emblema geométrico circular oficial de VIDA EN ORDEN (SVG vectorial)."""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="{color}"/>
      <circle cx="32" cy="32" r="20.5" stroke="#FAF7F2" stroke-width="2.4"/>
      <line x1="25.5" y1="12.5" x2="25.5" y2="51.5" stroke="#FAF7F2" stroke-width="2.1"/>
      <line x1="38.5" y1="12.5" x2="38.5" y2="51.5" stroke="#FAF7F2" stroke-width="2.1"/>
      <line x1="12.5" y1="25.5" x2="51.5" y2="25.5" stroke="#FAF7F2" stroke-width="2.1"/>
      <line x1="12.5" y1="38.5" x2="51.5" y2="38.5" stroke="#FAF7F2" stroke-width="2.1"/>
    </svg>
    """


ICONS = {
    "check": '<path d="M5 12.5l4.2 4.2L19 7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "heart": '<path d="M12 20s-7-4.5-8.5-8.8C2.4 8 4.4 5 7.6 5c1.9 0 3.4 1 4.4 2.4C13 6 14.5 5 16.4 5 19.6 5 21.6 8 20.5 11.2 19 15.5 12 20 12 20z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "compass": '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8"/><polygon points="15.5,8.5 13.5,13.5 8.5,15.5 10.5,10.5" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" fill="none"/>',
    "wallet": '<rect x="3" y="6" width="18" height="13" rx="2.5" stroke="currentColor" stroke-width="1.8"/><path d="M16 12.5h5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="16.5" cy="12.5" r="1" fill="currentColor"/>',
    "play": '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8"/><polygon points="10,8.5 16,12 10,15.5" fill="currentColor"/>',
    "leaf": '<path d="M5 19C5 11 11 5 19 5c0 8-6 14-14 14z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M5 19l7-7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "clock": '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8"/><path d="M12 7v5l3.5 2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "anchor": '<circle cx="12" cy="6" r="2.2" stroke="currentColor" stroke-width="1.8"/><line x1="12" y1="8.2" x2="12" y2="19.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><line x1="8" y1="11" x2="16" y2="11" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M6 15.5a6 6 0 0 0 12 0" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "book": '<path d="M4 6.5A2.5 2.5 0 0 1 6.5 4H12v16H6.5A2.5 2.5 0 0 0 4 22V6.5zM20 6.5A2.5 2.5 0 0 0 17.5 4H12v16h5.5a2.5 2.5 0 0 1 2.5 2V6.5z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    "spark": '<path d="M12 3v18M3 12h18M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
}


def icon_svg(name: str, size: int = 20) -> str:
    body = ICONS.get(name, ICONS["check"])
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">{body}</svg>'


def diagram_vida_cycle_svg() -> str:
    """Diagrama editorial 1: Ciclo visual del Método V.I.D.A."""
    return """
    <svg viewBox="0 0 620 92" width="100%" height="92" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ciclo del Método V.I.D.A.">
      <rect x="4" y="10" width="132" height="72" rx="10" fill="#EEF3EE" stroke="#4A5D4E" stroke-width="1.5"/>
      <circle cx="28" cy="34" r="13" fill="#4A5D4E"/>
      <text x="28" y="39" text-anchor="middle" fill="#FAF7F2" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">V</text>
      <text x="48" y="33" fill="#232320" font-size="12" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">VIDA</text>
      <text x="48" y="48" fill="#5A5A54" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">Ves cómo llegas</text>
      <text x="16" y="69" fill="#4A5D4E" font-size="9" font-weight="600" font-family="Plus Jakarta Sans, sans-serif">Bajar ruido mental</text>

      <path d="M140 46 L156 46" stroke="#8A8A82" stroke-width="1.8" stroke-linecap="round"/>
      <polygon points="155,42 162,46 155,50" fill="#8A8A82"/>

      <rect x="165" y="10" width="132" height="72" rx="10" fill="#F1F4F0" stroke="#6E8572" stroke-width="1.5"/>
      <circle cx="189" cy="34" r="13" fill="#6E8572"/>
      <text x="189" y="39" text-anchor="middle" fill="#FAF7F2" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">I</text>
      <text x="209" y="33" fill="#232320" font-size="12" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">INTENCIÓN</text>
      <text x="209" y="48" fill="#5A5A54" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">Eliges 2-3 frentes</text>
      <text x="177" y="69" fill="#6E8572" font-size="9" font-weight="600" font-family="Plus Jakarta Sans, sans-serif">Cuidar tu energía</text>

      <path d="M301 46 L317 46" stroke="#8A8A82" stroke-width="1.8" stroke-linecap="round"/>
      <polygon points="316,42 323,46 316,50" fill="#8A8A82"/>

      <rect x="326" y="10" width="132" height="72" rx="10" fill="#FBF3EE" stroke="#C67D5B" stroke-width="1.5"/>
      <circle cx="350" cy="34" r="13" fill="#C67D5B"/>
      <text x="350" y="39" text-anchor="middle" fill="#FAF7F2" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">D</text>
      <text x="370" y="33" fill="#232320" font-size="12" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">DIRECCIÓN</text>
      <text x="370" y="48" fill="#5A5A54" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">TPU y Regla 3-2-1</text>
      <text x="338" y="69" fill="#C67D5B" font-size="9" font-weight="600" font-family="Plus Jakarta Sans, sans-serif">Tiempo y dinero</text>

      <path d="M462 46 L478 46" stroke="#8A8A82" stroke-width="1.8" stroke-linecap="round"/>
      <polygon points="477,42 484,46 477,50" fill="#8A8A82"/>

      <rect x="487" y="10" width="129" height="72" rx="10" fill="#EFF2F5" stroke="#5F6F7E" stroke-width="1.5"/>
      <circle cx="511" cy="34" r="13" fill="#5F6F7E"/>
      <text x="511" y="39" text-anchor="middle" fill="#FAF7F2" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">A</text>
      <text x="531" y="33" fill="#232320" font-size="12" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">ACCIÓN</text>
      <text x="531" y="48" fill="#5A5A54" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">10 min al día</text>
      <text x="499" y="69" fill="#5F6F7E" font-size="9" font-weight="600" font-family="Plus Jakarta Sans, sans-serif">Triple Ancla</text>
    </svg>
    """


def diagram_rule_321_svg() -> str:
    """Diagrama editorial 2: Barra visual de referencia Regla 3-2-1 con ejemplo en MXN."""
    return """
    <svg viewBox="0 0 600 94" width="100%" height="94" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Referencia visual Regla 3-2-1">
      <text x="0" y="14" fill="#5A5A54" font-size="10.5" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">REFERENCIA SEMANAL PRÁCTICA (EJEMPLO SOBRE $2,000 MXN DE GASTO SEMANAL)</text>
      <rect x="0" y="24" width="360" height="32" rx="6" fill="#4A5D4E"/>
      <text x="180" y="44" text-anchor="middle" fill="#FAF7F2" font-size="11.5" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">3 · Necesario (~60% · $1,200)</text>
      <rect x="364" y="24" width="146" height="32" rx="6" fill="#9B7B54"/>
      <text x="437" y="44" text-anchor="middle" fill="#FAF7F2" font-size="11" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">2 · Útil (~25% · $500)</text>
      <rect x="514" y="24" width="86" height="32" rx="6" fill="#C67D5B"/>
      <text x="557" y="44" text-anchor="middle" fill="#FAF7F2" font-size="10.5" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">1 · Imp. ≤15%</text>
      <text x="0" y="74" fill="#4A5D4E" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">Despensa, transporte, servicios, salud</text>
      <text x="364" y="74" fill="#7C5E3B" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">Trabajo, cuidado, ahorro</text>
      <text x="514" y="74" fill="#B06A49" font-size="9.5" font-family="Plus Jakarta Sans, sans-serif">Tope ~$300</text>
    </svg>
    """


def diagram_radar_pentagon_svg() -> str:
    """Diagrama editorial 3: Pentágono imprimible para trazar Día 1 vs Día 30."""
    return """
    <svg viewBox="0 0 280 230" width="240" height="198" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Mapa pentágono de 5 dimensiones">
      <g transform="translate(140,120)">
        <polygon points="0,-80 76,-25 47,65 -47,65 -76,-25" fill="none" stroke="#D8D2C7" stroke-width="1.2"/>
        <polygon points="0,-64 61,-20 38,52 -38,52 -61,-20" fill="none" stroke="#E4DFD6" stroke-width="1"/>
        <polygon points="0,-48 46,-15 28,39 -28,39 -46,-15" fill="none" stroke="#E4DFD6" stroke-width="1"/>
        <polygon points="0,-32 30,-10 19,26 -19,26 -30,-10" fill="none" stroke="#E4DFD6" stroke-width="1"/>
        <polygon points="0,-16 15,-5 9,13 -9,13 -15,-5" fill="none" stroke="#ECE8E1" stroke-width="1"/>
        <line x1="0" y1="0" x2="0" y2="-80" stroke="#D8D2C7" stroke-width="1"/>
        <line x1="0" y1="0" x2="76" y2="-25" stroke="#D8D2C7" stroke-width="1"/>
        <line x1="0" y1="0" x2="47" y2="65" stroke="#D8D2C7" stroke-width="1"/>
        <line x1="0" y1="0" x2="-47" y2="65" stroke="#D8D2C7" stroke-width="1"/>
        <line x1="0" y1="0" x2="-76" y2="-25" stroke="#D8D2C7" stroke-width="1"/>
        <text x="0" y="-89" text-anchor="middle" fill="#4A5D4E" font-size="11" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">Mente</text>
        <text x="86" y="-22" text-anchor="start" fill="#C67D5B" font-size="11" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">Tiempo</text>
        <text x="54" y="80" text-anchor="start" fill="#6E8572" font-size="11" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">Energía</text>
        <text x="-54" y="80" text-anchor="end" fill="#9B7B54" font-size="11" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">Dinero</text>
        <text x="-86" y="-22" text-anchor="end" fill="#5F6F7E" font-size="11" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">Hábitos</text>
      </g>
    </svg>
    """


def diagram_breath_426_svg() -> str:
    """Diagrama editorial 4: Guía visual de respiración 4-2-6 (60 segundos) para la Hoja SOS."""
    return """
    <svg viewBox="0 0 600 72" width="100%" height="72" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Respiración 4-2-6 en 60 segundos">
      <rect x="0" y="8" width="175" height="54" rx="10" fill="#EEF3EE" stroke="#4A5D4E" stroke-width="1.4"/>
      <text x="87" y="30" text-anchor="middle" fill="#4A5D4E" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">1. INHALA · 4 seg</text>
      <text x="87" y="48" text-anchor="middle" fill="#5A5A54" font-size="10" font-family="Plus Jakarta Sans, sans-serif">Por la nariz, suave</text>

      <path d="M181 35 L199 35" stroke="#8A8A82" stroke-width="1.8"/>
      <polygon points="198,31 205,35 198,39" fill="#8A8A82"/>

      <rect x="208" y="8" width="144" height="54" rx="10" fill="#FBF3EE" stroke="#C67D5B" stroke-width="1.4"/>
      <text x="280" y="30" text-anchor="middle" fill="#C67D5B" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">2. RETÉN · 2 seg</text>
      <text x="280" y="48" text-anchor="middle" fill="#5A5A54" font-size="10" font-family="Plus Jakarta Sans, sans-serif">Suelta los hombros</text>

      <path d="M358 35 L376 35" stroke="#8A8A82" stroke-width="1.8"/>
      <polygon points="375,31 382,35 375,39" fill="#8A8A82"/>

      <rect x="385" y="8" width="215" height="54" rx="10" fill="#EFF2F5" stroke="#5F6F7E" stroke-width="1.4"/>
      <text x="492" y="30" text-anchor="middle" fill="#5F6F7E" font-size="13" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">3. EXHALA · 6 seg (×5 ciclos)</text>
      <text x="492" y="48" text-anchor="middle" fill="#5A5A54" font-size="10" font-family="Plus Jakarta Sans, sans-serif">Lento por la boca · Total: 60 seg</text>
    </svg>
    """


def page_shell(
    page_num: int,
    running_section: str,
    body_html: str,
    extra_class: str = "",
    hide_chrome: bool = False,
    page_id: str = "",
) -> str:
    header = "" if hide_chrome else f"""
      <header class="p-header">
        <span class="p-brand">VIDA EN ORDEN</span>
        <span class="p-section">{esc(running_section)}</span>
      </header>
    """
    footer = "" if hide_chrome else f"""
      <footer class="p-footer">
        <span>App de 30 Días + Cuaderno de Trabajo · Menos ruido. Más vida.</span>
        <span class="p-num">{page_num:02d}</span>
      </footer>
    """
    id_attr = f' id="{esc(page_id)}"' if page_id else ""
    return f"""
    <section class="page {extra_class}"{id_attr} data-page="{page_num}">
      {header}
      <div class="p-body">{body_html}</div>
      {footer}
    </section>
    """


def build_pages(tokens: dict, content: dict) -> tuple[list[str], dict, list[tuple[int, str, int]]]:
    """Construye el Cuaderno de Trabajo principal (denso, sin hojas vacías repetidas) y devuelve (paginas, toc_map, outline)."""
    dim_colors = tokens["colors"]["dimensions"]
    meta = content["meta"]
    pages: list[str] = []
    toc_map: dict[str, int] = {}

    def add_page(running: str, body: str, extra_class: str = "", hide_chrome: bool = False, toc_key: str = "") -> int:
        pnum = len(pages) + 1
        page_id = f"sec-{toc_key}" if toc_key else ""
        if toc_key:
            toc_map[toc_key] = pnum
        pages.append(page_shell(pnum, running, body, extra_class=extra_class, hide_chrome=hide_chrome, page_id=page_id))
        return pnum

    # PÁG 1 — PORTADA (APP AL FRENTE + CUADERNO DE TRABAJO INCLUIDO)
    add_page("", f"""
      <div class="cover-page">
        <div class="cover-top">
          <div class="cover-emblem">
            {logo_svg(64, "#4A5D4E")}
            <div>
              <div class="cover-brand-name">VIDA EN ORDEN</div>
              <div class="cover-edition">{esc(meta['edition'])} · {esc(meta['instagram'])}</div>
            </div>
          </div>
          <div class="cover-pill">App de 30 Días + Cuaderno · 10 min/día</div>
        </div>

        <div class="cover-center">
          <div class="accent-rule"></div>
          <p class="eyebrow">CUADERNO DE TRABAJO · INCLUIDO CON TU APP INTERACTIVA</p>
          <h1 class="cover-h1">VIDA EN ORDEN</h1>
          <h2 class="cover-h2">Sistema Interactivo de 30 Días</h2>
          <p class="cover-slogan">{esc(meta['subtitle'])}</p>

          <div class="cover-card">
            <div class="cover-card-kicker">{esc(meta['methodFull'])}</div>
            <p class="cover-card-copy">{esc(meta['tagline'])}</p>
            <div class="cover-pillars">
              <span><strong>V</strong> Vida</span>
              <span><strong>I</strong> Intención</span>
              <span><strong>D</strong> Dirección</span>
              <span><strong>A</strong> Acción</span>
            </div>
          </div>
        </div>

        <div class="cover-bottom">
          <div class="cover-dims">
            <span>Mente</span><i>·</i><span>Tiempo</span><i>·</i><span>Energía</span><i>·</i><span>Dinero</span><i>·</i><span>Hábitos</span>
          </div>
          <div class="cover-handle">{esc(meta['instagram'])} &nbsp;|&nbsp; {esc(meta['linktree'])}</div>
        </div>
      </div>
    """, extra_class="page-cover", hide_chrome=True)

    # PÁG 2 — MANIFIESTO + TRANSPARENCIA EDITORIAL
    m = content["manifesto"]
    m_paras = "".join(f"<p class='manifesto-p'>{esc(p)}</p>" for p in m["paragraphs"])
    add_page("Bienvenida", f"""
      <div class="manifesto-wrap">
        <p class="eyebrow">{esc(m['eyebrow'])}</p>
        <div class="short-rule"></div>
        <h1 class="manifesto-title">{esc(m['title'])}</h1>
        <p class="manifesto-lead">{esc(m['lead'])}</p>
        <div class="manifesto-body">{m_paras}</div>
        <div class="manifesto-close">{esc(m['closing'])}</div>

        <div class="transparency-box mt-md">
          <strong>Nota editorial y pruebas reales:</strong> {esc(meta.get('transparencyNote', ''))} Antes de abrirlo al público lo probaron adultos reales (oficinistas y padres de familia en México) evaluando claridad y tiempos de 10 minutos; obtuvo <strong>5/5 en facilidad de uso</strong>.
          <br/><strong>Respaldo sin cuenta:</strong> tu avance y gastos viven en tu celular. En la pestaña <em>Avance</em> tienes dos botones en 1 toque (<em>Descargar respaldo .json</em> y <em>Copiar código</em>) para guardar o mover tus 30 días a otro equipo sin perder nada.
          <br/><strong>Soporte y garantía:</strong> garantía de 7 días y soporte directo en <strong>{esc(meta.get('supportEmail', 'contacto.vidaenorden@gmail.com'))}</strong> (respuesta en menos de 24 h).
        </div>
      </div>
    """)

    # PÁG 3 — POR QUÉ EXISTE ESTE SISTEMA (QUÉ PROBAMOS QUE NO FUNCIONÓ)
    orig = content["originStory"]
    disc_html = "".join(
        f"<div class='card card-compact card-terra-border'><h3 class='card-h3' style='color:#C67D5B;'>✕ {esc(d['title'])}</h3><p class='card-p'>{esc(d['body'])}</p></div>"
        for d in orig["discarded"]
    )
    kept_li = "".join(f"<li><span class='mk-good'>✓</span><span>{esc(k)}</span></li>" for k in orig["kept"])
    add_page("Bienvenida · Por qué existe", f"""
      <p class="eyebrow">{esc(orig['eyebrow'])}</p>
      <h1 class="h1">{esc(orig['title'])}</h1>
      <p class="lead-sm">{esc(orig['lead'])}</p>

      <div class="stack-sm">{disc_html}</div>

      <div class="card card-sage-border mt-md">
        <h3 class="card-h3" style="color:#4A5D4E;">Lo que sí dejamos en VIDA EN ORDEN</h3>
        <ul class="icon-list">{kept_li}</ul>
      </div>
    """, toc_key="origen")

    # PÁG 4 — ÍNDICE (placeholder que llenamos al final con números reales y enlaces clicables)
    toc_index = len(pages)
    add_page("Índice", "__TOC_PLACEHOLDER__")

    # PÁG 5 — CÓMO FUNCIONA (APP + CUADERNO + COMPARATIVA ESENCIAL VS COMPLETA)
    intro = content["intro"]
    intro_blocks = ""
    for blk in intro["blocks"][:3]:
        intro_blocks += f"""
          <div class="card card-compact">
            <h3 class="card-h3">{esc(blk['title'])}</h3>
            <p class="card-p">{esc(blk['body'])}</p>
          </div>
        """
    add_page("Parte I · Fundamento", f"""
      <p class="eyebrow">{esc(intro['eyebrow'])}</p>
      <h1 class="h1">{esc(intro['title'])}</h1>
      <p class="lead-sm">{esc(intro['lead'])}</p>
      <div class="stack-sm">{intro_blocks}</div>
      <div class="two-col-even mt-sm">
        <div class="card card-compact">
          <h3 class="card-h3" style="color:#4A5D4E;">Edición Esencial ($99 MXN · pago único)</h3>
          <p class="card-p">App de Arranque (Semana 1: Días 1-7 + Botón SOS 4-2-6 + Descarga Mental) + este Cuaderno de Trabajo PDF (Digital e Impresión).</p>
        </div>
        <div class="card card-compact card-terra-border">
          <h3 class="card-h3" style="color:#C67D5B;">Edición Completa ($199 MXN · pago único)</h3>
          <p class="card-p">Las 4 Semanas completas en la App (30 días) + Día Base + Triple Ancla + Registro de Gastos 3-2-1 + Gráfica Día 1 vs. Día 30 + Respaldo .json + Cuaderno PDF + Bono 30 hojas imprimibles.</p>
        </div>
      </div>
      <div class="callout-bar mt-sm">{esc(intro['closing'])}</div>
    """, toc_key="parte1")

    # PÁG 6 — MÉTODO V.I.D.A. + DIAGRAMA DE CICLO
    pillars_html = ""
    for p in content["vidaPillars"]:
        col = dim_colors[p["accent"]]
        qs = "".join(f"<li>{esc(q)}</li>" for q in p["questions"])
        pillars_html += f"""
          <div class="pillar-card" style="border-left: 4px solid {col};">
            <div class="pillar-head">
              <span class="pillar-letter" style="background:{col};">{esc(p['letter'])}</span>
              <div>
                <h3 class="pillar-name">{esc(p['name'])}</h3>
                <p class="pillar-tag">{esc(p['tagline'])}</p>
              </div>
            </div>
            <p class="pillar-body">{esc(p['body'])}</p>
            <ul class="pillar-qs">{qs}</ul>
          </div>
        """
    add_page("Parte I · Método V.I.D.A.", f"""
      <p class="eyebrow">Arquitectura del sistema</p>
      <h1 class="h1">El Método V.I.D.A.</h1>
      <p class="lead-sm">Cuatro pasos concretos que se repiten cada semana para pasar del ruido a la acción.</p>
      <div class="diagram-box">{diagram_vida_cycle_svg()}</div>
      <div class="pillar-grid mt-sm">{pillars_html}</div>
    """, toc_key="metodo_vida")

    # PÁG 7 — TEST INICIAL (5 DIMENSIONES 1-5)
    dim_rows = ""
    for d in content["dimensions"]:
        col = dim_colors[d["id"]]
        opts = "".join(f"<span class='scale-chip'>{esc(s)}</span>" for s in d["scale"])
        dim_rows += f"""
          <div class="test-row">
            <div class="test-row-top">
              <div class="test-dim-label"><span class="dim-dot" style="background:{col};"></span><strong>{esc(d['name'])}</strong> — {esc(d['question'])}</div>
              <div class="score-box">Puntaje (1-5): ______</div>
            </div>
            <div class="scale-chips">{opts}</div>
          </div>
        """
    add_page("Parte I · Diagnóstico", f"""
      <p class="eyebrow">Punto de partida · 5 Dimensiones</p>
      <h1 class="h1">Test Inicial — ¿Dónde estás hoy?</h1>
      <p class="lead-sm">Responde tal como estuvo tu última semana para comparar tu avance real al llegar al Día 30.</p>
      <div class="test-list">{dim_rows}</div>
      <div class="card card-compact mt-sm">
        <div class="two-col-tight">
          <div>
            <div class="field-label">Estado interior (describe en una frase cómo llegas hoy):</div>
            <div class="write-line"></div>
            <div class="write-line"></div>
          </div>
          <div class="total-score-box">
            <div class="total-label">PUNTAJE INICIAL</div>
            <div class="total-val">____ / 25</div>
            <div class="total-hint">Guarda este dato para tu Evaluación Final del Día 30.</div>
          </div>
        </div>
      </div>
      <div class="bridge-note">
        <strong>Versión interactiva con gráfica:</strong> también puedes hacer este test gratis en tu celular (sin crear cuenta) en <strong>{esc(meta['linktree'])}</strong> y tu puntaje Día 1 se importa automático a la App de 30 Días.
      </div>
    """, toc_key="test_inicial")

    # PÁG 8 — MINI-MANUAL (3 PASOS SIMPLES)
    add_page("Parte I · Guía rápida", f"""
      <p class="eyebrow">Cómo usar la App y este cuaderno</p>
      <h1 class="h1">Mini-Manual en 3 pasos diarios</h1>
      <p class="lead-sm">Sigue este ciclo corto de 10 minutos cada día (en tu celular o en papel):</p>

      <div class="step-flow">
        <div class="flow-card">
          <div class="flow-num">01</div>
          <div class="flow-content">
            <div class="flow-tag">30 segundos</div>
            <h3>Lee la Idea Clave del día</h3>
            <p>Una idea aterrizada que le da contexto a tu jornada antes de empezar a apagar incendios.</p>
          </div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-card">
          <div class="flow-num" style="background:#C67D5B;">02</div>
          <div class="flow-content">
            <div class="flow-tag" style="color:#C67D5B;">3 a 10 minutos</div>
            <h3>Haz tu Microacción (o tu Plan B de 2 min)</h3>
            <p>Un paso concreto que cabe en una semana ocupada. Si hoy llegaste fundido, aplica el Plan B sin soltar el ritmo.</p>
          </div>
        </div>
        <div class="flow-arrow">↓</div>
        <div class="flow-card">
          <div class="flow-num" style="background:#5F6F7E;">03</div>
          <div class="flow-content">
            <div class="flow-tag" style="color:#5F6F7E;">1 minuto</div>
            <h3>Marca tu avance y anota 1 gasto</h3>
            <p>Registra en tu App Interactiva (o en el bono imprimible Cuaderno Diario) tu gasto del día y una nota breve.</p>
          </div>
        </div>
      </div>

      <div class="golden-rule">
        <div class="golden-kicker">REGLA DE ORO</div>
        <p class="golden-text"><strong>Un día ordenado con 10 minutos reales vale más que un plan perfecto que abandonas el miércoles.</strong></p>
      </div>
    """, toc_key="mini_manual")

    # PÁG 9 — HOJA MAESTRA (10 REGLAS)
    rule_icons = ["leaf", "play", "spark", "clock", "check", "anchor", "wallet", "heart", "book", "compass"]
    rules_html = ""
    for idx, rule in enumerate(content["tenRules"], 1):
        rules_html += f"""
          <div class="rule-item">
            <div class="rule-badge">{icon_svg(rule_icons[idx - 1], 18)}</div>
            <div>
              <div class="rule-num">REGLA {idx:02d}</div>
              <div class="rule-txt">{esc(rule)}</div>
            </div>
          </div>
        """
    add_page("Parte I · Hoja Maestra", f"""
      <p class="eyebrow">Principios prácticos del sistema</p>
      <h1 class="h1">Hoja Maestra — Las 10 Reglas</h1>
      <p class="lead-sm">Vuelve a esta página cada vez que sientas prisa, saturación o ganas de complicar tu rutina.</p>
      <div class="rules-grid">{rules_html}</div>
      <div class="callout-bar mt-md">Lo sencillo se repite. Lo que se repite te da calma.</div>
    """, toc_key="hoja_maestra")

    # PÁGS 10-12 — LAS 3 BASES DEL MÉTODO (+ DIAGRAMA REGLA 3-2-1 EN BASE 3)
    for idx, base in enumerate(content["threeBases"]):
        col = dim_colors[base["accent"]]
        tools_li = "".join(f"<li>{esc(t)}</li>" for t in base["tools"])
        extra_note = ""
        if idx == 2:
            extra_note = f"""
              <div class="diagram-box mt-sm">{diagram_rule_321_svg()}</div>
              <div class="card card-tinted card-compact mt-sm">
                <h3 class="card-h3">¿Y la cuarta semana? — Integración y Hábitos (Días 22 al 30)</h3>
                <p class="card-p">En la Semana 4 unes las 3 bases dentro de tu <strong>Triple Ancla</strong> y tu <strong>Día Base</strong>, para sostener el ritmo en semanas pesadas sin depender de fuerza de voluntad.</p>
              </div>
            """
        add_page(f"Parte I · Las 3 Bases ({idx + 1}/3)", f"""
          <div class="base-page">
            <p class="eyebrow" style="color:{col};">LAS 3 BASES DEL MÉTODO V.I.D.A. · BASE {esc(base['num'])}</p>
            <h1 class="h1">{esc(base['title'])}</h1>
            <div class="dim-pill" style="border-color:{col}; color:{col};">{esc(base['dimensionsLink'])}</div>

            <div class="statement-card" style="border-left: 5px solid {col};">
              <p class="statement-big">{esc(base['statement'])}</p>
              <p class="statement-sub">{esc(base['body'])}</p>
            </div>

            <div class="card mt-sm">
              <h3 class="card-h3">Herramientas que vas a practicar:</h3>
              <ul class="clean-list clean-list-lg">{tools_li}</ul>
            </div>

            {extra_note}

            <blockquote class="editorial-quote" style="border-top-color:{col};">
              "{esc(base['quote'])}"
            </blockquote>
          </div>
        """, toc_key="tres_bases" if idx == 0 else "")

    # PÁG 13 — MAPA DEL MÉTODO (5 PASOS DIARIOS)
    steps_html = ""
    for st in content["methodSteps"]:
        steps_html += f"""
          <div class="map-row">
            <div class="map-num">{esc(st['num'])}</div>
            <div class="map-card">
              <h3>{esc(st['title'])}</h3>
              <p>{esc(st['desc'])}</p>
            </div>
          </div>
        """
    add_page("Parte I · Mapa del Método", f"""
      <p class="eyebrow">Vista general diaria</p>
      <h1 class="h1">Mapa del Método — Tu ciclo diario</h1>
      <p class="lead-sm">Cinco pasos breves diseñados para caber en 10 minutos entre semana.</p>
      <div class="map-timeline">{steps_html}</div>
      <div class="golden-rule mt-md">
        <div class="golden-kicker">EL MÉTODO EN UNA FRASE</div>
        <p class="golden-text"><strong>Haz menos cosas, pero repítelas cada semana.</strong></p>
      </div>
    """, toc_key="mapa_metodo")

    # PÁG 14 — PREPARACIÓN ANTES DE EMPEZAR
    need_li = "".join(f"<li><span class='mk-good'>✓</span><span>{esc(x)}</span></li>" for x in content["preparation"]["need"])
    avoid_li = "".join(f"<li><span class='mk-bad'>✕</span><span>{esc(x)}</span></li>" for x in content["preparation"]["avoid"])
    add_page("Parte I · Preparación", f"""
      <p class="eyebrow">Antes del Día 1</p>
      <h1 class="h1">Preparación antes de empezar</h1>
      <p class="lead-sm">Cinco cosas prácticas que conviene tener listas (y cinco trampas comunes que vale la pena evitar).</p>
      <div class="stack-md">
        <div class="card card-sage-border">
          <h3 class="card-h3" style="color:#4A5D4E;">Qué te ayuda a arrancar</h3>
          <ul class="icon-list">{need_li}</ul>
        </div>
        <div class="card card-terra-border">
          <h3 class="card-h3" style="color:#C67D5B;">Qué conviene evitar</h3>
          <ul class="icon-list">{avoid_li}</ul>
        </div>
      </div>
    """)

    # PÁG 15 — CÓMO SE VE UN DÍA ORDENADO
    ord_li = "".join(f"<li><span class='ord-dot'></span><span>{esc(x)}</span></li>" for x in content["orderedDay"])
    add_page("Parte I · Referencia diaria", f"""
      <p class="eyebrow">Tu referencia cotidiana</p>
      <h1 class="h1">Cómo se ve un día ordenado</h1>
      <p class="lead-sm">Así luce un martes o jueves normal cuando ya tienes tu estructura mínima en marcha:</p>
      <div class="card mt-md">
        <ul class="ordered-list">{ord_li}</ul>
      </div>
      <div class="hero-quote-box mt-lg">
        <p class="hero-quote">"Un día ordenado se nota al llegar a la noche sabiendo qué avanzaste y en qué se fue tu dinero."</p>
      </div>
    """)

    # PARTE II — SEMANAS 1 A 4 (DÍAS CLAVE EN PÁGINA COMPLETA CON EJEMPLO + PLAN B; DÍAS LIGEROS EN PARES)
    def render_day_card(d: dict, wcol: str, expanded: bool = False) -> str:
        ex_html = ""
        if d.get("example"):
            ex_html = f"""
              <div class="day-example-box">
                <div class="day-sub-label" style="color:#4A5D4E;">EJEMPLO REAL EN LA VIDA COTIDIANA</div>
                <p>{esc(d['example'])}</p>
              </div>
            """
        planb_html = ""
        if d.get("planB"):
            planb_html = f"""
              <div class="day-planb-box">
                <div class="day-sub-label" style="color:#C67D5B;">PLAN B (SI HOY LLEGASTE FUNDIDO O SIN TIEMPO)</div>
                <p>{esc(d['planB'])}</p>
              </div>
            """
        cls = "day-card day-card-full" if expanded else "day-card"
        note_lines = '<div class="write-line"></div><div class="write-line"></div>' if expanded else '<div class="write-line-inline"></div>'
        note_wrap = (
            f'<div class="mt-sm"><div class="field-label">Notas rápidas del Día {d["day"]:02d}:</div>{note_lines}</div>'
            if expanded
            else f'<div class="day-note-wrap"><span class="day-note-label">Nota rápida:</span>{note_lines}</div>'
        )
        return f"""
          <article class="{cls}" style="border-top: 3px solid {wcol};">
            <div class="day-head">
              <span class="day-check">☐</span>
              <span class="day-num" style="color:{wcol};">DÍA {d['day']:02d}</span>
              <h2 class="day-title">{esc(d['title'])}</h2>
            </div>
            <p class="day-idea"><strong>Idea clave:</strong> {esc(d['idea'])}</p>
            <div class="day-box">
              <div class="day-box-label" style="color:{wcol};">MICROACCIÓN (3-10 MIN)</div>
              <p>{esc(d['microaction'])}</p>
            </div>
            {ex_html}
            {planb_html}
            <p class="day-expense"><strong>Orden del dinero hoy:</strong> {esc(d['expense'])}</p>
            {note_wrap}
          </article>
        """

    weekly_checklists = content.get("weeklyChecklists", {})
    rendered_day_numbers: list[int] = []

    for w in content["weeks"]:
        wcol = dim_colors[w["accent"]]
        running = f"Semana {w['number']} · {w['title']} ({w['daysRange']})"

        # Portada de semana
        add_page(f"Parte II · Semana {w['number']}", f"""
          <div class="week-cover">
            <div class="week-badge" style="background:{wcol};">SEMANA {w['number']} · {esc(w['daysRange'].upper())}</div>
            <h1 class="week-cover-title">{esc(w['title'])}</h1>
            <div class="week-rule" style="background:{wcol};"></div>
            <p class="week-motto">"{esc(w['motto'])}"</p>
            <p class="week-focus">{esc(w['focus'])}</p>
            <div class="week-days-preview">
              {"".join(f"<div class='wdp-row'><span>Día {d['day']:02d}</span><strong>{esc(d['title'])}</strong></div>" for d in w['days'])}
            </div>
          </div>
        """, extra_class="page-week-cover", toc_key=f"semana_{w['number']}")

        # Renderizado estrictamente cronológico (1..30): jamás reordena días
        days = w["days"]
        outcomes_li = "".join(f"<li>{esc(o)}</li>" for o in w["expectedOutcome"])
        outcome_block = f"""
          <div class="outcome-card" style="border-left: 5px solid {wcol};">
            <div class="outcome-kicker" style="color:{wcol};">CIERRE DE SEMANA {w['number']} · {esc(w['title'].upper())}</div>
            <h3 class="outcome-title">Lo que logras al cerrar la Semana {w['number']}</h3>
            <ul class="clean-list">{outcomes_li}</ul>
          </div>
        """

        buffer_short: list[dict] = []
        outcome_placed = False

        def flush_short(force_single: bool = False, use_outcome: bool = False) -> None:
            nonlocal buffer_short, outcome_placed
            while len(buffer_short) >= 2:
                d1, d2 = buffer_short.pop(0), buffer_short.pop(0)
                rendered_day_numbers.extend([d1["day"], d2["day"]])
                add_page(running, f'<div class="day-pair">{render_day_card(d1, wcol)}{render_day_card(d2, wcol)}</div>')
            if len(buffer_short) == 1 and (force_single or use_outcome):
                d1 = buffer_short.pop(0)
                rendered_day_numbers.append(d1["day"])
                if use_outcome:
                    add_page(running, f'<div class="day-pair">{render_day_card(d1, wcol)}{outcome_block}</div>')
                    outcome_placed = True
                else:
                    reflection_box = f"""
                      <div class="card card-tinted">
                        <div class="day-box-label" style="color:{wcol};">SEGUIMIENTO DEL DÍA {d1['day']:02d} (OPCIONAL)</div>
                        <div class="field-label mt-xs">¿Qué funcionó hoy y qué vas a ajustar mañana?</div>
                        <div class="write-line"></div>
                        <div class="write-line"></div>
                        <div class="field-label mt-sm">Gasto registrado hoy (concepto, monto MXN y 3-2-1):</div>
                        <div class="write-line"></div>
                        <div class="write-line"></div>
                      </div>
                    """
                    add_page(running, f'<div class="day-pair">{render_day_card(d1, wcol)}{reflection_box}</div>')

        for d in days:
            is_rich = bool(d.get("example") or d.get("planB"))
            if is_rich:
                # Siempre vaciar cualquier día corto anterior ANTES del día largo para mantener orden exacto
                flush_short(force_single=True)
                rendered_day_numbers.append(d["day"])
                add_page(running, render_day_card(d, wcol, expanded=True))
            else:
                buffer_short.append(d)
                if len(buffer_short) == 2:
                    flush_short()

        flush_short(use_outcome=True)

        # Checklist semanal DIFERENCIADO por semana (+ resultado esperado si aún no se colocó)
        chk_items = weekly_checklists.get(str(w["number"]), content["weeklyChecklist"])
        chk_li = "".join(f"<li><span class='chk-box'>☐</span><span>{esc(item)}</span></li>" for item in chk_items)
        extra_outcome = f'<div class="mt-sm">{outcome_block}</div>' if not outcome_placed else ""
        add_page(f"Checklist · Semana {w['number']}", f"""
          <p class="eyebrow" style="color:{wcol};">Revisión semanal · Semana {w['number']} ({esc(w['daysRange'])})</p>
          <h1 class="h1">Checklist Semana {w['number']} — {esc(w['title'])}</h1>
          <p class="lead-sm">Marca lo que sí cumpliste esta semana. Avanzar 5 de 8 ya construye un hábito real.</p>
          <div class="card card-compact">
            <ul class="checklist checklist-tight">{chk_li}</ul>
          </div>
          {extra_outcome}
          <div class="card card-compact mt-sm">
            <div class="field-label">Qué me funcionó mejor esta semana y qué ajustaré la siguiente:</div>
            <div class="write-line"></div>
            <div class="write-line"></div>
          </div>
        """)

    # MANTENIMIENTO MENSUAL
    add_page("Cierre del Ciclo · Mantenimiento", f"""
      <p class="eyebrow">Reseteo mensual · 10 minutos</p>
      <h1 class="h1">Mantenimiento Mensual</h1>
      <p class="lead-sm">Repite esta hoja el último domingo de cada mes para mantener tu sistema ligero y útil.</p>

      <div class="stack-sm">
        <div class="card card-compact">
          <h3 class="card-h3">1. Día Base</h3>
          <p class="inline-q">¿Sigue encajando con mis horarios actuales? &nbsp;&nbsp; ☐ Sí &nbsp;&nbsp;&nbsp; ☐ Necesita ajuste</p>
          <div class="field-label mt-xs">Ajustes para el próximo mes:</div>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">2. Triple Ancla (tus 3 hábitos cortos)</h3>
          <div class="num-line"><span>1.</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>2.</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>3.</span><div class="write-line-inline"></div></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">3. Dinero — Tope Semanal</h3>
          <div class="two-col-even">
            <div><div class="field-label">Límite semanal variable ($ MXN):</div><div class="write-line"></div></div>
            <div><div class="field-label">Mini-colchón semanal ($ MXN):</div><div class="write-line"></div></div>
          </div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">4. Microorden del Hogar</h3>
          <div class="field-label">Espacio clave a mantener despejado este mes:</div>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">5. Estado interior al cerrar el mes</h3>
          <div class="write-line"></div>
        </div>
      </div>
    """, toc_key="mantenimiento")

    # EVALUACIÓN FINAL: COMPARATIVA DÍA 1 VS. DÍA 30 + PENTÁGONO IMPRIMIBLE + 10 LOGROS
    comp_rows = ""
    for d in content["dimensions"]:
        col = dim_colors[d["id"]]
        comp_rows += f"""
          <tr>
            <td><span class="dim-dot" style="background:{col};"></span><strong>{esc(d['name'])}</strong></td>
            <td class="td-center">____ / 5</td>
            <td class="td-center">____ / 5</td>
            <td class="td-center">______</td>
          </tr>
        """
    ach_li = "".join(f"<li><span class='chk-box'>☐</span><span>{esc(a)}</span></li>" for a in content["finalAchievements"][:8])
    add_page("Cierre del Ciclo · Evaluación Final", f"""
      <p class="eyebrow">Día 1 vs. Día 30</p>
      <h1 class="h1">Evaluación Final — Tu avance real</h1>
      <p class="lead-sm">Traslada tus puntajes del Test Inicial y traza tu evolución en el mapa de 5 dimensiones (también disponible con gráfica automática en tu App).</p>

      <div class="eval-split">
        <div>
          <table class="compare-table">
            <thead>
              <tr>
                <th>Dimensión</th>
                <th class="td-center">Día 1</th>
                <th class="td-center">Día 30</th>
                <th class="td-center">Cambio</th>
              </tr>
            </thead>
            <tbody>
              {comp_rows}
              <tr class="tr-total">
                <td><strong>Total</strong></td>
                <td class="td-center"><strong>___/25</strong></td>
                <td class="td-center"><strong>___/25</strong></td>
                <td class="td-center"><strong>_____</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="pentagon-wrap">
          {diagram_radar_pentagon_svg()}
          <div class="pentagon-legend">Traza Día 1 (lápiz) y Día 30 (pluma)</div>
        </div>
      </div>

      <div class="card card-compact mt-sm">
        <h3 class="card-h3">Marca los cambios que ya ves en tu semana:</h3>
        <ul class="checklist checklist-tight">{ach_li}</ul>
      </div>
    """, toc_key="evaluacion_final")

    # CARTA DE CIERRE
    cl = content["closingLetter"]
    cl_paras = "".join(f"<p class='letter-p'>{esc(p)}</p>" for p in cl["paragraphs"])
    cl_close = "".join(f"<p class='letter-close-line'>{esc(c)}</p>" for c in cl["closingLines"])
    add_page("Cierre del Ciclo", f"""
      <div class="letter-wrap">
        <p class="eyebrow">{esc(cl['eyebrow'])}</p>
        <h1 class="h1">{esc(cl['title'])}</h1>
        <div class="short-rule"></div>
        <div class="letter-body">{cl_paras}</div>
        <div class="letter-footer-box">{cl_close}</div>
      </div>
    """)

    # PARTE III — 3 EJEMPLOS REALES RESUELTOS (CUADERNO DIARIO, FINANZAS 3-2-1, DÍA BASE)
    assert rendered_day_numbers == list(range(1, 31)), f"Orden de días roto: {rendered_day_numbers}"
    se = content["solvedExamples"]

    def cat_pill(code: str) -> str:
        mapping = {
            "N": ("cat-3", "3 · Necesario"),
            "U": ("cat-2", "2 · Útil"),
            "I": ("cat-1", "1 · Impulso"),
        }
        cls, lbl = mapping.get(code, ("cat-3", code))
        return f"<span class='cat-badge {cls}' style='padding:2px 7px; font-size:9.8px;'>{lbl}</span>"

    # EJEMPLO RESUELTO 1: CUADERNO DIARIO LLENO
    sd = se["diario"]
    sd_exp_rows = "".join(
        f"<tr><td>{esc(e['concept'])}</td><td>{esc(e['amount'])}</td><td class='td-center'>{cat_pill(e['cat'])}</td></tr>"
        for e in sd["expenses"]
    )
    add_page("Ejemplos Resueltos · 1 de 3", f"""
      <p class="eyebrow" style="color:#4A5D4E;">Ejemplo real resuelto 1 de 3 · Así se llena en 2 minutos</p>
      <h1 class="h1">Ejemplo de Hoja Diaria Resuelta</h1>
      <p class="lead-sm"><strong>Contexto:</strong> {esc(sd['persona'])} ({esc(sd['date'])}).</p>

      <div class="card card-compact card-sage-border">
        <div class="diario-top-row">
          <span class="diario-day-tag" style="background:#4A5D4E;">{esc(sd['dayLabel'])}</span>
          <span class="diario-date">{esc(sd['date'])}</span>
        </div>
        <p class="card-p mt-xs"><strong>1. Estado mental:</strong> {esc(sd['moodLabel'])}</p>
        <p class="card-p mt-xs"><strong>2. Intención / TPU:</strong> {esc(sd['intention'])}</p>
        <p class="card-p mt-xs"><strong>3. Microacción ({'✓ Cumplida' if sd['microactionDone'] else 'Pendiente'}):</strong> {esc(sd['microactionNote'])}</p>
      </div>

      <div class="card card-compact mt-sm">
        <h3 class="card-h3">4. Gastos registrados ese día (Regla 3-2-1)</h3>
        <table class="expense-mini-table solved-table">
          <thead>
            <tr>
              <th style="width:52%;">Concepto</th>
              <th style="width:22%;">Monto</th>
              <th style="width:26%; text-align:center;">Regla 3-2-1</th>
            </tr>
          </thead>
          <tbody>{sd_exp_rows}</tbody>
        </table>
      </div>

      <div class="card card-tinted card-compact mt-sm">
        <h3 class="card-h3">5. Cierre breve del día</h3>
        <p class="card-p">{esc(sd['reflection'])}</p>
      </div>
    """, toc_key="ejemplos_resueltos")

    # EJEMPLO RESUELTO 2: FINANZAS SEMANALES 3-2-1 EN PESOS MXN
    sf = se["finanzas"]
    sf_rows = "".join(
        f"<tr><td><strong>{esc(r['day'])}</strong></td><td>{esc(r['concept'])}</td><td class='td-center'>${r['amount']:,}</td><td class='td-center'>{cat_pill(r['cat'])}</td></tr>"
        for r in sf["rows"]
    )
    add_page("Ejemplos Resueltos · 2 de 3", f"""
      <p class="eyebrow" style="color:#9B7B54;">Ejemplo real resuelto 2 de 3 · Semana completa en pesos</p>
      <h1 class="h1">Ejemplo de Finanzas Semanales 3-2-1</h1>
      <p class="lead-sm">{esc(sf['persona'])}.</p>

      <table class="compare-table solved-table">
        <thead>
          <tr>
            <th style="width:16%;">Día</th>
            <th style="width:44%;">Concepto</th>
            <th class="td-center" style="width:16%;">Monto MXN</th>
            <th class="td-center" style="width:24%;">Regla 3-2-1</th>
          </tr>
        </thead>
        <tbody>{sf_rows}</tbody>
      </table>

      <div class="three-col-box mt-sm">
        <div class="card card-compact"><div class="cat-badge cat-3">3 · Necesario</div><p class="card-p mt-xs"><strong>{esc(sf['totals']['N'])}</strong></p></div>
        <div class="card card-compact"><div class="cat-badge cat-2">2 · Útil</div><p class="card-p mt-xs"><strong>{esc(sf['totals']['U'])}</strong></p></div>
        <div class="card card-compact"><div class="cat-badge cat-1">1 · Impulso</div><p class="card-p mt-xs"><strong>{esc(sf['totals']['I'])}</strong></p></div>
      </div>

      <div class="card card-terra-border card-compact mt-sm">
        <h3 class="card-h3" style="color:#C67D5B;">Total semanal: {esc(sf['totals']['total'])} — Lectura práctica</h3>
        <p class="card-p">{esc(sf['insight'])}</p>
      </div>
    """)

    # EJEMPLO RESUELTO 3: DÍA BASE LLENO DE UN ADULTO OCUPADO
    sb = se["diaBase"]
    sb_tasks = "".join(f"<li>{esc(t)}</li>" for t in sb["tasks"])
    add_page("Ejemplos Resueltos · 3 de 3", f"""
      <p class="eyebrow" style="color:#4A5D4E;">Ejemplo real resuelto 3 de 3 · Cómo se arma tu salvavidas</p>
      <h1 class="h1">Ejemplo de Día Base Resuelto</h1>
      <p class="lead-sm"><strong>Perfil:</strong> {esc(sb['persona'])}.</p>

      <div class="stack-sm">
        <div class="card card-compact card-terra-border">
          <h3 class="card-h3" style="color:#C67D5B;">1. Tres tareas indispensables (la #1 es la TPU)</h3>
          <ul class="clean-list">{sb_tasks}</ul>
        </div>
        <div class="card card-compact">
          <h3 class="card-h3">2. Cuidado físico mínimo</h3>
          <p class="card-p">{esc(sb['care'])}</p>
        </div>
        <div class="card card-compact">
          <h3 class="card-h3">3. Pausa de centro</h3>
          <p class="card-p">{esc(sb['center'])}</p>
        </div>
        <div class="card card-compact">
          <h3 class="card-h3">4. Límite diario de gasto variable</h3>
          <p class="card-p">{esc(sb['budget'])}</p>
        </div>
        <div class="card card-compact card-sage-border">
          <h3 class="card-h3" style="color:#4A5D4E;">5. Microacción V.I.D.A. de respaldo</h3>
          <p class="card-p">{esc(sb['vida'])}</p>
        </div>
      </div>
    """)

    # PARTE III — KIT DE HERRAMIENTAS, TABLAS Y PLANTILLAS
    add_page("Parte III · Kit de Herramientas", f"""
      <div class="section-cover">
        <div class="week-badge" style="background:#C67D5B;">PARTE III · HERRAMIENTAS Y PLANTILLAS</div>
        <h1 class="week-cover-title">Kit de Herramientas</h1>
        <h2 class="section-cover-sub">2 Tablas Semanales + 6 Plantillas Imprimibles</h2>
        <div class="week-rule" style="background:#C67D5B;"></div>
        <p class="section-cover-copy">
          Todas estas herramientas funcionan en vivo dentro de tu App Interactiva de 30 Días, y aquí las tienes en formato limpio para imprimir las veces que necesites.
        </p>
        <p class="section-cover-copy">
          Si prefieres llevar un registro escrito a mano cada día, recuerda que incluimos aparte el archivo <strong>Cuaderno Diario Imprimible (30 hojas)</strong>.
        </p>
        <div class="section-cover-quote">"Menos ruido. Más vida."</div>
      </div>
    """, extra_class="page-week-cover", toc_key="kit_herramientas")

    # INTRODUCCIÓN AL KIT + TPU
    ki = content["kitIntro"]
    ki_items = "".join(f"<li><strong>{esc(it['label'])}:</strong> {esc(it['desc'])}</li>" for it in ki["items"])
    add_page("Parte III · Introducción al Kit", f"""
      <p class="eyebrow">{esc(ki['eyebrow'])}</p>
      <h1 class="h1">{esc(ki['title'])}</h1>
      <p class="lead-sm">{esc(ki['lead'])}</p>

      <div class="card card-terra-border mt-sm">
        <h3 class="card-h3" style="color:#C67D5B;">{esc(ki['tpuBox']['title'])}</h3>
        <p class="card-p">{esc(ki['tpuBox']['body'])}</p>
      </div>

      <div class="card mt-md">
        <h3 class="card-h3">Recursos incluidos en tu sistema</h3>
        <ul class="clean-list">{ki_items}</ul>
      </div>

      <div class="callout-bar mt-md">Imprime solo las hojas que uses cada semana y deja el resto en tu App.</div>
    """)

    # TABLA 1: REGISTRO SIMPLE DE LA SEMANA
    add_page("Parte III · Finanzas Semanales", f"""
      <p class="eyebrow" style="color:#9B7B54;">Anexo financiero · Semana 3 (Días 15 al 21) o cualquier semana</p>
      <h1 class="h1">Tabla 1 — Registro Simple de la Semana</h1>
      <p class="lead-sm">Anota tus totales reales en pesos sin juzgarte: ver tus números con calma baja el estrés.</p>

      <div class="stack-sm">
        <div class="card card-compact">
          <div class="two-col-even">
            <div><div class="field-label">Semana del:</div><div class="write-line"></div></div>
            <div><div class="field-label">1. Gasto total de la semana ($ MXN):</div><div class="write-line"></div></div>
          </div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">2. Fugas pequeñas detectadas (máx. 3)</h3>
          <div class="num-line"><span>•</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>•</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>•</span><div class="write-line-inline"></div></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">3. Clasificación según Regla 3-2-1</h3>
          <div class="three-col-box">
            <div>
              <div class="cat-badge cat-3">3 · Necesarios</div>
              <div class="write-line"></div>
              <div class="write-line"></div>
              <div class="write-line"></div>
            </div>
            <div>
              <div class="cat-badge cat-2">2 · Útiles</div>
              <div class="write-line"></div>
              <div class="write-line"></div>
              <div class="write-line"></div>
            </div>
            <div>
              <div class="cat-badge cat-1">1 · Impulsos</div>
              <div class="write-line"></div>
              <div class="write-line"></div>
              <div class="write-line"></div>
            </div>
          </div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">4. Ajuste concreto elegido para la próxima semana</h3>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">5. Nota personal (cómo me sentí con mis decisiones)</h3>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>
      </div>
    """, toc_key="tablas_finanzas")

    # TABLA 2: SEGUIMIENTO DE MINI-METAS
    add_page("Parte III · Finanzas Semanales", f"""
      <p class="eyebrow" style="color:#9B7B54;">Anexo financiero · Constancia semanal</p>
      <h1 class="h1">Tabla 2 — Seguimiento de Mini-Metas</h1>
      <p class="lead-sm">Pequeños acuerdos semanales que protegen tu quincena sin sacrificios imposibles.</p>

      <div class="stack-sm">
        <div class="card card-compact">
          <h3 class="card-h3">1. Mini-colchón semanal definido</h3>
          <div class="two-col-even mt-xs">
            <div><div class="field-label">Monto apartado ($ MXN):</div><div class="write-line"></div></div>
            <div><div class="field-label">¿Lo respeté hasta el domingo?</div><p class="inline-q">☐ Sí &nbsp;&nbsp;&nbsp;&nbsp; ☐ No (¿por qué?)</p></div>
          </div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">2. Reducción de impulsos (Nivel 1 de la Regla 3-2-1)</h3>
          <div class="field-label">Impulso o fuga que reduje esta semana:</div>
          <div class="write-line"></div>
          <p class="inline-q mt-xs">¿Lo cumplí? &nbsp;&nbsp; ☐ Sí &nbsp;&nbsp;&nbsp;&nbsp; ☐ Parcialmente &nbsp;&nbsp;&nbsp;&nbsp; ☐ No</p>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">3. Día Cero (día sin gastos no esenciales)</h3>
          <div class="two-col-even mt-xs">
            <div><div class="field-label">Día seleccionado:</div><div class="write-line"></div></div>
            <div><div class="field-label">¿Se cumplió?</div><p class="inline-q">☐ Sí &nbsp;&nbsp;&nbsp;&nbsp; ☐ No</p></div>
          </div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">4. Meta personal de dinero para la siguiente semana</h3>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">5. Reflexión breve (¿qué hice bien? ¿qué puedo mejorar?)</h3>
          <div class="write-line"></div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>
      </div>
    """)

    # PLANTILLA 1: MI RUTINA BASE
    add_page("Parte III · Plantilla 1", f"""
      <p class="eyebrow">Plantilla 1 · Días normales</p>
      <h1 class="h1">Mi Rutina Base</h1>
      <p class="lead-sm">Tu esqueleto diario de una hoja para días regulares. Imprímela y pégala donde la veas cada mañana.</p>

      <div class="stack-sm">
        <div class="card">
          <div class="field-label-lg">1. Despertar con intención (primeros 10 minutos sin redes)</div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>
        <div class="card">
          <div class="field-label-lg">2. Primer cuidado del día (agua / descanso / cuerpo)</div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>
        <div class="card card-terra-border">
          <div class="field-label-lg" style="color:#C67D5B;">3. Tarea Prioritaria Única (TPU)</div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>
        <div class="card">
          <div class="field-label-lg">4. Movimiento breve / Orden mínimo</div>
          <div class="write-line"></div>
        </div>
        <div class="card">
          <div class="field-label-lg">5. Cierre del día (anotar pendiente de mañana + 1 gasto)</div>
          <div class="write-line"></div>
          <div class="write-line"></div>
        </div>
      </div>

      <div class="callout-bar mt-md">Menos ruido. Más vida.</div>
    """, toc_key="plantilla_rutina")

    # PLANTILLA 2: MI SEMANA ESTABLE
    weekdays = ["LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES"]
    wk_cards = ""
    for wd in weekdays:
        wk_cards += f"""
          <div class="day-plan-card">
            <div class="dp-title">{wd}</div>
            <div class="dp-line"><span>TPU:</span><i></i></div>
            <div class="dp-line"><span>Cuidado:</span><i></i></div>
            <div class="dp-line"><span>Fijos:</span><i></i></div>
            <div class="dp-line"><span>Gasto:</span><i></i></div>
          </div>
        """
    add_page("Parte III · Plantilla 2", f"""
      <p class="eyebrow">Plantilla 2 · Mapa semanal ligero</p>
      <h1 class="h1">Mi Semana Estable</h1>
      <p class="lead-sm">Una vista semanal sin saturación para organizar tus prioridades el domingo en 5 minutos.</p>

      <div class="week-plan-grid">
        <div class="week-plan-col">{wk_cards}</div>
        <div class="week-plan-col">
          <div class="day-plan-card">
            <div class="dp-title">SÁBADO</div>
            <div class="dp-line"><span>Enfoque:</span><i></i></div>
            <div class="dp-line"><span>Descanso / ocio:</span><i></i></div>
            <div class="dp-line"><span>Casa / orden:</span><i></i></div>
          </div>
          <div class="day-plan-card">
            <div class="dp-title">DOMINGO</div>
            <div class="field-label mt-xs">Pausa personal (silencio, familia u oración opcional):</div>
            <div class="write-line"></div>
            <div class="write-line"></div>
            <div class="write-line"></div>
            <div class="field-label mt-sm">Plan semanal rápido (5 minutos):</div>
            <div class="write-line"></div>
            <div class="write-line"></div>
            <div class="write-line"></div>
          </div>
          <div class="quote-mini-card">
            <div class="golden-kicker">RECORDATORIO</div>
            <p>"Lo que repites te sostiene."</p>
          </div>
        </div>
      </div>
    """, toc_key="plantilla_semana")

    # PLANTILLA 3: MI DINERO EN ORDEN
    def numbered_two_col(count: int) -> str:
        half = count // 2
        left = "".join(f"<div class='num-line'><span>{n}.</span><div class='write-line-inline'></div></div>" for n in range(1, half + 1))
        right = "".join(f"<div class='num-line'><span>{n}.</span><div class='write-line-inline'></div></div>" for n in range(half + 1, count + 1))
        return f"<div class='two-col-even'><div>{left}</div><div>{right}</div></div>"

    add_page("Parte III · Plantilla 3", f"""
      <p class="eyebrow" style="color:#9B7B54;">Plantilla 3 · Regla 3-2-1</p>
      <h1 class="h1">Mi Dinero en Orden</h1>
      <p class="lead-sm">Controla tus gastos semanales en menos de 2 minutos (o llévalo en vivo en la pestaña Dinero de tu App).</p>

      <div class="card card-compact">
        <div class="two-col-even">
          <div><div class="field-label">Semana del:</div><div class="write-line"></div></div>
          <div><div class="field-label">Dinero disponible esta semana ($ MXN):</div><div class="write-line"></div></div>
        </div>
      </div>

      <div class="card card-compact mt-sm">
        <div class="cat-row"><span class="cat-badge cat-3">3 · Necesarios</span><span class="diario-hint">Indispensables de tu semana (hasta 6)</span></div>
        {numbered_two_col(6)}
      </div>

      <div class="card card-compact mt-sm">
        <div class="cat-row"><span class="cat-badge cat-2">2 · Útiles</span><span class="diario-hint">Aportan valor real o ahorran desgaste (hasta 6)</span></div>
        {numbered_two_col(6)}
      </div>

      <div class="card card-compact mt-sm">
        <div class="cat-row"><span class="cat-badge cat-1">1 · Impulsos permitidos</span><span class="diario-hint">Máximo 1 a 2 planeados y sin culpa</span></div>
        <div class="two-col-even">
          <div class="num-line"><span>1.</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>2.</span><div class="write-line-inline"></div></div>
        </div>
      </div>

      <div class="card card-tinted card-compact mt-sm">
        <div class="two-col-even">
          <div><div class="field-label">Límite semanal ($ MXN):</div><div class="write-line"></div></div>
          <div><div class="field-label">Total gastado ($ MXN):</div><div class="write-line"></div></div>
        </div>
      </div>

      <div class="callout-bar mt-sm">Decidir antes de gastar te quita el estrés de fin de quincena.</div>
    """, toc_key="plantilla_dinero")

    # HERRAMIENTA 4: HOJA SOS (+ DIAGRAMA DE RESPIRACIÓN 4-2-6)
    add_page("Parte III · Herramienta 4", f"""
      <div class="sos-header">
        <div>
          <p class="eyebrow" style="color:#C67D5B;">Herramienta 4 · Días difíciles</p>
          <h1 class="h1">Hoja SOS — Botón de Rescate</h1>
        </div>
        <div class="sos-badge">SOS</div>
      </div>
      <p class="lead-sm"><strong>Para cuando el día se desarma por trabajo, cansancio o imprevistos.</strong> Sigue estos 6 pasos (en tu App incluye temporizador interactivo):</p>

      <div class="diagram-box mb-xs">{diagram_breath_426_svg()}</div>

      <div class="sos-steps">
        <div class="sos-step">
          <div class="sos-num">1</div>
          <div>
            <h3>Respira 60 segundos (ritmo 4-2-6)</h3>
            <p>Inhala 4 segundos · retén 2 segundos · exhala lento en 6 segundos (repite 5 ciclos completos).</p>
          </div>
        </div>
        <div class="sos-step">
          <div class="sos-num">2</div>
          <div>
            <h3>Reseteo físico de 5 minutos</h3>
            <p>Lava tu cara con agua fresca · bebe un vaso grande de agua · despeja una superficie · camina 3 minutos sin pantalla.</p>
          </div>
        </div>
        <div class="sos-step">
          <div class="sos-num">3</div>
          <div>
            <h3>Regresa a tu base (solo tu TPU)</h3>
            <p>Suelta lo secundario por hoy. Haz únicamente tu <strong>TPU (Tarea Prioritaria Única)</strong>.</p>
          </div>
        </div>
        <div class="sos-step">
          <div class="sos-num">4</div>
          <div>
            <h3>Reduce el ruido digital</h3>
            <p>Silencia notificaciones y redes sociales durante 1 hora completa.</p>
          </div>
        </div>
        <div class="sos-step">
          <div class="sos-num">5</div>
          <div>
            <h3>Frase de anclaje o práctica personal (opcional)</h3>
            <p>Repite con calma (o haz una breve oración si forma parte de tu vida): <em>"Respiro, suelto lo secundario y resuelvo una sola cosa a la vez."</em></p>
          </div>
        </div>
        <div class="sos-step">
          <div class="sos-num">6</div>
          <div>
            <h3>Escribe una sola cosa que sí salió bien hoy</h3>
            <div class="write-line mt-xs"></div>
          </div>
        </div>
      </div>
    """, toc_key="hoja_sos")

    # HERRAMIENTA 5: MI TRIPLE ANCLA (GUÍA)
    add_page("Parte III · Herramienta 5", f"""
      <p class="eyebrow" style="color:#5F6F7E;">Herramienta 5 · Constancia real</p>
      <h1 class="h1">Mi Triple Ancla</h1>
      <p class="lead-sm">Tres hábitos cortos de menos de 5 minutos cada uno que sostienen tu semana incluso cuando llegas agotado.</p>

      <div class="card">
        <p class="card-p">Cuando intentas cambiar diez cosas a la vez, al primer día pesado abandonas todo. La <strong>Triple Ancla</strong> recorta tu compromiso diario a tres acciones tan chicas que caben en cualquier jornada.</p>
        <div class="triple-mantra">
          <span>1 paso para tu mente · 1 paso para tu día · 1 paso para tu dinero u orden.</span>
        </div>
      </div>

      <div class="card card-tinted mt-md">
        <h3 class="card-h3">3 reglas para elegir tu Triple Ancla</h3>
        <div class="three-rules">
          <div class="tr-item">
            <div class="tr-num">1</div>
            <div>
              <strong>Que funcionen incluso con poca energía.</strong>
              <p>Si necesitas "amanecer inspirado" para hacerlos, recórtalos a la mitad.</p>
            </div>
          </div>
          <div class="tr-item">
            <div class="tr-num">2</div>
            <div>
              <strong>Que tarden menos de 5 minutos cada uno.</strong>
              <p>Las tres juntas toman menos de 10 minutos al día.</p>
            </div>
          </div>
          <div class="tr-item">
            <div class="tr-num">3</div>
            <div>
              <strong>Que resuelvan un dolor real de tu semana.</strong>
              <p>Escoge acciones que bajen ruido, ordenen tu prioridad o cuiden tu quincena.</p>
            </div>
          </div>
        </div>
      </div>

      <div class="callout-bar mt-md">Si cumples tus tres anclas, tu semana se mantiene en pie.</div>
    """, toc_key="triple_ancla")

    # HERRAMIENTA 5: EJEMPLOS Y PLANTILLA TRIPLE ANCLA
    ex_html = ""
    for ex in content["tripleAnclaExamples"]:
        ex_html += f"""
          <div class="ex-item">
            <strong>{esc(ex['title'])}</strong>
            <p>{esc(ex['desc'])}</p>
          </div>
        """
    add_page("Parte III · Herramienta 5", f"""
      <p class="eyebrow" style="color:#5F6F7E;">Herramienta 5 · Ejemplos y plantilla</p>
      <h1 class="h1">Ejemplos y Tu Triple Ancla</h1>
      <p class="lead-sm">Toma estas ideas como referencia y elige solo tres que encajen con tus horarios reales.</p>

      <div class="ex-list">{ex_html}</div>

      <div class="card card-sage-border mt-md">
        <h3 class="card-h3" style="color:#4A5D4E;">Define aquí tu Triple Ancla (y guárdala en tu App)</h3>
        <p class="diario-hint">Conserva las mismas tres durante 30 días antes de cambiarlas.</p>
        <div class="num-line mt-sm"><span>1.</span><div class="write-line-inline"></div></div>
        <div class="num-line mt-xs"><span>2.</span><div class="write-line-inline"></div></div>
        <div class="num-line mt-xs"><span>3.</span><div class="write-line-inline"></div></div>
      </div>
    """)

    # HERRAMIENTA 6: MI DÍA BASE (GUÍA)
    db_html = ""
    for el in content["diaBaseElements"]:
        db_html += f"""
          <div class="db-row">
            <div class="db-icon">{icon_svg(el['icon'], 20)}</div>
            <div>
              <h3>{esc(el['title'])}</h3>
              <p>{esc(el['desc'])}</p>
            </div>
          </div>
        """
    add_page("Parte III · Herramienta 6", f"""
      <p class="eyebrow" style="color:#4A5D4E;">Herramienta 6 · Modo estabilidad</p>
      <h1 class="h1">Mi Día Base — Qué es y qué incluye</h1>
      <p class="lead-sm">Cuando la semana se complica por trabajo, familia o cansancio, tu Día Base es la estructura mínima que activas para sostener lo importante sin agotarte.</p>

      <div class="db-list">{db_html}</div>

      <div class="golden-rule mt-md">
        <div class="golden-kicker">TU SUELO FIRME</div>
        <p class="golden-text">Tener un Día Base escrito de antemano evita que decidas por impulso cuando ya estás cansado.</p>
      </div>
    """, toc_key="dia_base")

    # HERRAMIENTA 6: PLANTILLA RELLENABLE DE MI DÍA BASE
    add_page("Parte III · Herramienta 6", f"""
      <p class="eyebrow" style="color:#4A5D4E;">Herramienta 6 · Hoja rellenable</p>
      <h1 class="h1">Plantilla — Mi Día Base</h1>
      <p class="lead-sm">Tu plan mínimo para días pesados o con imprevistos. Guárdalo visible junto a tu Hoja SOS y en la pestaña Base de tu App.</p>

      <div class="stack-sm">
        <div class="card card-compact card-terra-border">
          <h3 class="card-h3" style="color:#C67D5B;">1. Mis 3 tareas indispensables (la #1 es mi TPU)</h3>
          <div class="num-line"><span>1.</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>2.</span><div class="write-line-inline"></div></div>
          <div class="num-line"><span>3.</span><div class="write-line-inline"></div></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">2. Mi cuidado físico mínimo</h3>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">3. Mi pausa de centro (silencio, respiración, lectura u oración opcional)</h3>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">4. Mi límite diario de gastos variables en días difíciles ($ MXN)</h3>
          <div class="write-line"></div>
        </div>

        <div class="card card-compact">
          <h3 class="card-h3">5. Mi microacción V.I.D.A. de respaldo</h3>
          <div class="write-line"></div>
        </div>
      </div>

      <div class="callout-bar mt-sm">Cuando la semana se complica, regreso a mi base.</div>
    """)

    # CIERRE INSTITUCIONAL
    add_page("Cierre", f"""
      <div class="goodbye-wrap">
        {logo_svg(68, "#4A5D4E")}
        <div class="goodbye-brand">VIDA EN ORDEN</div>
        <div class="short-rule" style="margin: 18px auto;"></div>
        <h1 class="goodbye-title">Gracias por darte estos 30 días.</h1>
        <p class="goodbye-p">Conserva tu App Interactiva en la pantalla de inicio de tu celular y vuelve a tu Día Base o a tu Hoja SOS cada vez que una semana se ponga pesada.</p>
        <p class="goodbye-p">Si necesitas ayuda con tu acceso o respaldo, escríbenos a <strong>{esc(meta.get('supportEmail', 'contacto.vidaenorden@gmail.com'))}</strong>.</p>
        <div class="goodbye-sign">VIDA EN ORDEN · Menos ruido. Más vida.</div>
      </div>
    """, hide_chrome=True)

    # CONTRAPORTADA INSTITUCIONAL
    add_page("", f"""
      <div class="back-cover">
        {logo_svg(84, "#232320")}
        <div class="back-brand">VIDA EN ORDEN</div>
        <div class="back-sub">App Interactiva de 30 Días + Cuaderno de Trabajo</div>
        <div class="back-slogan">{esc(meta['subtitle'])}</div>
        <div class="back-meta">
          <span>{esc(meta['edition'])}</span>
          <span>·</span>
          <span>{esc(meta['instagram'])}</span>
          <span>·</span>
          <span>{esc(meta['linktree'])}</span>
        </div>
      </div>
    """, extra_class="page-cover", hide_chrome=True)

    # RELLENAR ÍNDICE CLICABLE + CONSTRUIR MARCADORES PDF (OUTLINE)
    toc_entries = [
        ("Parte I · Fundamento y Punto de Partida", [
            ("Por qué existe este sistema (qué descartamos)", "origen"),
            ("Tu App Interactiva + este Cuaderno (10 min/día)", "parte1"),
            ("El Método V.I.D.A. y Diagrama de Ciclo", "metodo_vida"),
            ("Test Inicial — ¿Dónde estás hoy? (5 Dimensiones)", "test_inicial"),
            ("Mini-Manual en 3 pasos + Hoja Maestra (10 Reglas)", "mini_manual"),
            ("Las 3 Bases del Método + Regla 3-2-1 visual", "tres_bases"),
            ("Mapa del Método, Preparación y Día Ordenado", "mapa_metodo"),
        ]),
        ("Parte II · Los 30 Días del Sistema (con Ejemplos y Plan B)", [
            ("Semana 1 · Orden Mental y Calma (Días 1-7)", "semana_1"),
            ("Semana 2 · Claridad y Estructura Diaria (Días 8-14)", "semana_2"),
            ("Semana 3 · Orden del Dinero en Pesos (Días 15-21)", "semana_3"),
            ("Semana 4 · Integración y Hábitos (Días 22-30)", "semana_4"),
            ("Mantenimiento Mensual y Evaluación Día 1 vs. Día 30", "mantenimiento"),
        ]),
        ("Parte III · Ejemplos Resueltos y Kit de Herramientas", [
            ("3 Ejemplos Reales Resueltos (Diario, Finanzas 3-2-1 y Día Base)", "ejemplos_resueltos"),
            ("Kit de Herramientas y qué es la TPU", "kit_herramientas"),
            ("Tablas 1 y 2 — Registro Semanal y Mini-Metas de Dinero", "tablas_finanzas"),
            ("Plantilla 1 — Mi Rutina Base", "plantilla_rutina"),
            ("Plantilla 2 — Mi Semana Estable", "plantilla_semana"),
            ("Plantilla 3 — Mi Dinero en Orden (Regla 3-2-1)", "plantilla_dinero"),
            ("Herramienta 4 — Hoja SOS + Respiración 4-2-6", "hoja_sos"),
            ("Herramienta 5 — Mi Triple Ancla (Guía + Plantilla)", "triple_ancla"),
            ("Herramienta 6 — Mi Día Base (Guía + Plantilla)", "dia_base"),
        ]),
    ]

    toc_html_groups = ""
    outline: list[tuple[int, str, int]] = []
    for group_title, rows in toc_entries:
        first_pg = toc_map[rows[0][1]]
        outline.append((1, group_title, first_pg))
        rows_html = ""
        for lbl, key in rows:
            pg = toc_map[key]
            outline.append((2, lbl, pg))
            rows_html += (
                f"<a class='toc-row' href='#sec-{esc(key)}'>"
                f"<span class='toc-label'>{esc(lbl)}</span>"
                f"<span class='toc-dots'></span>"
                f"<span class='toc-pg'>{pg:02d}</span></a>"
            )
        toc_html_groups += f"<div class='toc-group'><div class='toc-group-title'>{esc(group_title)}</div>{rows_html}</div>"

    toc_body = f"""
      <p class="eyebrow">Mapa interactivo del cuaderno (toca cualquier tema para saltar)</p>
      <h1 class="h1">Índice General</h1>
      <p class="lead-sm">Encuentra cualquier semana, ejemplo resuelto o plantilla con un solo toque.</p>
      <div class="toc-wrap">{toc_html_groups}</div>
    """
    pages[toc_index] = pages[toc_index].replace("__TOC_PLACEHOLDER__", toc_body)

    return pages, toc_map, outline


def build_diario_bonus_pages(tokens: dict, content: dict) -> tuple[list[str], list[tuple[int, str, int]]]:
    """Construye el bono imprimible separado: Cuaderno Diario de 30 Días (32 páginas)."""
    dim_colors = tokens["colors"]["dimensions"]
    meta = content["meta"]
    pages: list[str] = []
    outline: list[tuple[int, str, int]] = []

    def add_page(running: str, body: str, extra_class: str = "", hide_chrome: bool = False) -> int:
        pnum = len(pages) + 1
        pages.append(page_shell(pnum, running, body, extra_class=extra_class, hide_chrome=hide_chrome))
        return pnum

    # Portada del Bono Imprimible
    add_page("", f"""
      <div class="section-cover">
        <div class="week-badge" style="background:#4A5D4E;">BONO IMPRIMIBLE INCLUIDO · 30 HOJAS</div>
        <h1 class="week-cover-title">Cuaderno Diario</h1>
        <h2 class="section-cover-sub">Registro en papel · Día 01 al Día 30</h2>
        <div class="week-rule" style="background:#4A5D4E;"></div>
        <p class="section-cover-copy">
          Este archivo viene separado de tu guía principal para que puedas imprimir solo las hojas que necesites (o usarlo en tableta con lápiz digital) mientras llevas tu avance en la App Interactiva VIDA EN ORDEN.
        </p>
        <p class="section-cover-copy">
          Cada hoja incluye la microacción exacta del día, escala de estado mental, espacio para tu TPU, registro rápido Regla 3-2-1 y cierre breve.
        </p>
        <div class="section-cover-quote">"Lo que anotas en 2 minutos te quita horas de ruido mental."</div>
      </div>
    """, extra_class="page-week-cover", hide_chrome=True)
    outline.append((1, "Portada — Cuaderno Diario (30 Días)", 1))

    seen_weeks: set[int] = set()
    for w in content["weeks"]:
        wcol = dim_colors[w["accent"]]
        for d in w["days"]:
            pnum = add_page(f"Cuaderno Diario · Semana {w['number']}", f"""
              <div class="diario-head" style="border-left: 4px solid {wcol};">
                <div class="diario-top-row">
                  <span class="diario-day-tag" style="background:{wcol};">DÍA {d['day']:02d} / 30</span>
                  <span class="diario-date">Fecha: _____ / _____ / _______</span>
                </div>
                <h2 class="diario-title">{esc(d['title'])}</h2>
                <p class="diario-quote">"{esc(d['quote'])}"</p>
              </div>

              <div class="diario-section">
                <div class="diario-label">1. Estado mental hoy <span class="diario-hint">(encierra cómo llegas)</span></div>
                <div class="mood-scale">
                  <span><strong>1</strong> Saturada</span>
                  <span><strong>2</strong> Inquieta</span>
                  <span><strong>3</strong> Neutra</span>
                  <span><strong>4</strong> Enfocada</span>
                  <span><strong>5</strong> Clara</span>
                </div>
              </div>

              <div class="diario-section">
                <div class="diario-label">2. Intención y TPU del día <span class="diario-hint">(tu prioridad principal hoy)</span></div>
                <div class="write-line"></div>
                <div class="write-line"></div>
              </div>

              <div class="diario-section">
                <div class="diario-label-row">
                  <span class="diario-label">3. Microacción del día</span>
                  <span class="diario-done">☐ Cumplida</span>
                </div>
                <div class="diario-micro-reminder">{esc(d['microaction'])}</div>
                <div class="write-line"></div>
                <div class="write-line"></div>
              </div>

              <div class="diario-section">
                <div class="diario-label">4. Gasto consciente <span class="diario-hint">(N = Necesario · U = Útil · I = Impulso)</span></div>
                <table class="expense-mini-table">
                  <thead>
                    <tr>
                      <th style="width:52%;">Concepto</th>
                      <th style="width:24%;">Monto ($ MXN)</th>
                      <th style="width:24%; text-align:center;">Regla 3-2-1</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr><td></td><td></td><td class="td-center">N &nbsp;·&nbsp; U &nbsp;·&nbsp; I</td></tr>
                    <tr><td></td><td></td><td class="td-center">N &nbsp;·&nbsp; U &nbsp;·&nbsp; I</td></tr>
                    <tr><td></td><td></td><td class="td-center">N &nbsp;·&nbsp; U &nbsp;·&nbsp; I</td></tr>
                  </tbody>
                </table>
              </div>

              <div class="diario-section">
                <div class="diario-label">5. Cierre breve del día <span class="diario-hint">(¿qué funcionó hoy? ¿qué suelto?)</span></div>
                <div class="write-line"></div>
                <div class="write-line"></div>
                <div class="write-line"></div>
              </div>
            """)
            if w["number"] not in seen_weeks:
                seen_weeks.add(w["number"])
                outline.append((1, f"Semana {w['number']} · {w['title']} ({w['daysRange']})", pnum))

    # Contraportada del bono
    add_page("", f"""
      <div class="back-cover">
        {logo_svg(72, "#4A5D4E")}
        <div class="back-brand">VIDA EN ORDEN</div>
        <div class="back-sub">Bono Imprimible · Cuaderno Diario 30 Días</div>
        <div class="back-slogan">{esc(meta['subtitle'])}</div>
        <div class="back-meta">
          <span>{esc(meta['edition'])}</span>
          <span>·</span>
          <span>{esc(meta['instagram'])}</span>
          <span>·</span>
          <span>{esc(meta['linktree'])}</span>
        </div>
      </div>
    """, extra_class="page-cover", hide_chrome=True)

    return pages, outline


def build_html_document(tokens: dict, pages: list[str], print_mode: bool = False) -> str:
    c = tokens["colors"]
    bg_page = "#FFFFFF" if print_mode else c["bgPrimary"]
    bg_card = "#FFFFFF"
    bg_tinted = "#F7F6F3" if print_mode else c["bgMuted"]
    bg_cover = "#FFFFFF" if print_mode else c["bgPrimary"]

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<title>VIDA EN ORDEN — Sistema de 30 Días</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,500;0,600;0,700;1,400;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  @page {{
    size: letter;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    background: {bg_page};
    color: {c['textPrimary']};
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    font-size: 13px;
    line-height: 1.5;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page {{
    width: 8.5in;
    height: 11in;
    padding: 0.58in 0.68in 0.56in 0.68in;
    background: {bg_page};
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    break-after: page;
    page-break-after: always;
  }}
  .page:last-child {{
    break-after: auto;
    page-break-after: auto;
  }}
  .page-cover {{
    background: {bg_cover};
    padding: 0.72in 0.78in;
  }}
  .p-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 9px;
    margin-bottom: 18px;
    border-bottom: 1px solid {c['border']};
    font-size: 9.5px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: {c['textMuted']};
    flex-shrink: 0;
  }}
  .p-brand {{
    font-weight: 700;
    color: {c['primary']};
    letter-spacing: 0.14em;
  }}
  .p-body {{
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;
  }}
  .p-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 9px;
    margin-top: 14px;
    border-top: 1px solid {c['border']};
    font-size: 9.5px;
    color: {c['textMuted']};
    flex-shrink: 0;
  }}
  .p-num {{
    font-weight: 700;
    color: {c['textPrimary']};
    font-variant-numeric: tabular-nums;
  }}

  /* Tipografía editorial */
  .eyebrow {{
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: {c['primary']};
    margin-bottom: 6px;
  }}
  .h1 {{
    font-family: 'Lora', Georgia, serif;
    font-size: 24px;
    font-weight: 600;
    line-height: 1.2;
    color: {c['textPrimary']};
    margin-bottom: 8px;
  }}
  .lead {{
    font-size: 13.5px;
    color: {c['textSecondary']};
    margin-bottom: 16px;
    line-height: 1.55;
  }}
  .lead-sm {{
    font-size: 12.2px;
    color: {c['textSecondary']};
    margin-bottom: 12px;
    line-height: 1.48;
  }}
  .short-rule {{
    width: 48px;
    height: 3px;
    background: {c['accent']};
    border-radius: 3px;
    margin: 12px 0 18px;
  }}
  .mt-xs {{ margin-top: 6px; }}
  .mt-sm {{ margin-top: 11px; }}
  .mt-md {{ margin-top: 16px; }}
  .mt-lg {{ margin-top: 24px; }}

  /* Tarjetas y contenedores */
  .stack-sm {{ display: flex; flex-direction: column; gap: 10px; }}
  .stack-md {{ display: flex; flex-direction: column; gap: 14px; }}
  .card {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 15px 18px;
  }}
  .card-compact {{
    padding: 11px 15px;
  }}
  .card-tinted {{
    background: {bg_tinted};
    border-color: {c['border']};
  }}
  .card-sage-border {{
    border-left: 4px solid {c['primary']};
  }}
  .card-terra-border {{
    border-left: 4px solid {c['accent']};
  }}
  .card-h3 {{
    font-family: 'Lora', Georgia, serif;
    font-size: 14.5px;
    font-weight: 600;
    color: {c['textPrimary']};
    margin-bottom: 5px;
  }}
  .card-p {{
    font-size: 12.3px;
    color: {c['textSecondary']};
    line-height: 1.52;
  }}
  .callout-bar {{
    margin-top: auto;
    padding: 12px 16px;
    background: {c['primarySoft']};
    border-left: 4px solid {c['primary']};
    border-radius: 8px;
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 13.5px;
    color: {c['textPrimary']};
    text-align: center;
  }}

  /* Portada */
  .cover-page {{
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .cover-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 18px;
    border-bottom: 1px solid {c['border']};
  }}
  .cover-emblem {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .cover-brand-name {{
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: {c['textPrimary']};
  }}
  .cover-edition {{
    font-size: 11px;
    color: {c['textMuted']};
    margin-top: 2px;
  }}
  .cover-pill {{
    padding: 7px 14px;
    border-radius: 999px;
    background: {c['primarySoft']};
    color: {c['primary']};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
  }}
  .cover-center {{
    margin: auto 0;
  }}
  .accent-rule {{
    width: 64px;
    height: 4px;
    background: {c['accent']};
    border-radius: 4px;
    margin-bottom: 18px;
  }}
  .cover-h1 {{
    font-family: 'Lora', Georgia, serif;
    font-size: 46px;
    font-weight: 700;
    letter-spacing: 0.03em;
    line-height: 1.08;
    color: {c['textPrimary']};
  }}
  .cover-h2 {{
    font-family: 'Lora', Georgia, serif;
    font-size: 27px;
    font-weight: 500;
    color: {c['primary']};
    margin-top: 6px;
  }}
  .cover-slogan {{
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 20px;
    color: {c['accent']};
    margin-top: 14px;
    margin-bottom: 34px;
  }}
  .cover-card {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-left: 5px solid {c['primary']};
    border-radius: 16px;
    padding: 24px 26px;
  }}
  .cover-card-kicker {{
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: {c['primary']};
    margin-bottom: 8px;
  }}
  .cover-card-copy {{
    font-size: 15px;
    color: {c['textPrimary']};
    line-height: 1.55;
    margin-bottom: 18px;
  }}
  .cover-pillars {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    padding-top: 14px;
    border-top: 1px solid {c['border']};
    font-size: 12px;
    color: {c['textSecondary']};
  }}
  .cover-pillars strong {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    border-radius: 6px;
    background: {c['primarySoft']};
    color: {c['primary']};
    margin-right: 6px;
    font-size: 11px;
  }}
  .cover-bottom {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 16px;
    border-top: 1px solid {c['border']};
    font-size: 11px;
    color: {c['textMuted']};
  }}
  .cover-dims {{
    display: flex;
    gap: 8px;
    font-weight: 600;
    color: {c['textSecondary']};
  }}
  .cover-dims i {{ font-style: normal; color: {c['accent']}; }}

  /* Manifiesto */
  .manifesto-wrap {{
    margin: auto 0;
    padding: 0 18px;
  }}
  .manifesto-title {{
    font-family: 'Lora', Georgia, serif;
    font-size: 31px;
    line-height: 1.25;
    font-weight: 600;
    margin-bottom: 12px;
  }}
  .manifesto-lead {{
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 22px;
    color: {c['accent']};
    margin-bottom: 24px;
  }}
  .manifesto-p {{
    font-size: 15.5px;
    line-height: 1.75;
    color: {c['textSecondary']};
    margin-bottom: 16px;
  }}
  .manifesto-close {{
    margin-top: 28px;
    padding-top: 18px;
    border-top: 1px solid {c['border']};
    font-family: 'Lora', Georgia, serif;
    font-size: 20px;
    font-weight: 600;
    color: {c['primary']};
  }}

  /* Índice */
  .toc-wrap {{ display: flex; flex-direction: column; gap: 15px; margin-top: 6px; }}
  .toc-group-title {{
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: {c['primary']};
    margin-bottom: 6px;
    padding-bottom: 4px;
    border-bottom: 1px solid {c['border']};
  }}
  .toc-row {{
    display: flex;
    align-items: baseline;
    gap: 8px;
    font-size: 12px;
    padding: 3px 0;
  }}
  .toc-label {{ color: {c['textPrimary']}; }}
  .toc-dots {{ flex: 1; border-bottom: 1px dotted {c['borderStrong']}; transform: translateY(-3px); }}
  .toc-pg {{ font-weight: 700; color: {c['primary']}; font-variant-numeric: tabular-nums; }}

  /* Listas */
  .clean-list {{ list-style: none; display: flex; flex-direction: column; gap: 6px; }}
  .clean-list li {{
    position: relative;
    padding-left: 16px;
    font-size: 12.2px;
    color: {c['textSecondary']};
  }}
  .clean-list li::before {{
    content: "•";
    position: absolute;
    left: 2px;
    color: {c['accent']};
    font-weight: 700;
  }}
  .clean-list-lg li {{ font-size: 13.5px; padding-left: 18px; line-height: 1.55; }}

  /* Método VIDA */
  .pillar-grid {{ display: flex; flex-direction: column; gap: 11px; }}
  .pillar-card {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 12px 16px;
  }}
  .pillar-head {{ display: flex; align-items: center; gap: 12px; margin-bottom: 6px; }}
  .pillar-letter {{
    width: 30px;
    height: 30px;
    border-radius: 8px;
    color: #FFFFFF;
    font-family: 'Lora', Georgia, serif;
    font-size: 16px;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .pillar-name {{ font-family: 'Lora', Georgia, serif; font-size: 15px; font-weight: 600; }}
  .pillar-tag {{ font-size: 11.5px; color: {c['textMuted']}; font-style: italic; }}
  .pillar-body {{ font-size: 12px; color: {c['textSecondary']}; margin-bottom: 6px; }}
  .pillar-qs {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px 14px;
    list-style: none;
    font-size: 11px;
    color: {c['textPrimary']};
    padding-top: 6px;
    border-top: 1px dashed {c['border']};
  }}
  .pillar-qs li::before {{ content: "→ "; color: {c['accent']}; font-weight: 700; }}

  /* Test Inicial */
  .test-list {{ display: flex; flex-direction: column; gap: 9px; }}
  .test-row {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 10px;
    padding: 9px 13px;
  }}
  .test-row-top {{ display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 6px; }}
  .test-dim-label {{ font-size: 12px; color: {c['textPrimary']}; display: flex; align-items: center; gap: 6px; }}
  .dim-dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; flex-shrink: 0; }}
  .score-box {{ font-size: 11px; font-weight: 600; color: {c['textSecondary']}; white-space: nowrap; }}
  .scale-chips {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }}
  .scale-chip {{
    font-size: 9.8px;
    text-align: center;
    padding: 4px 4px;
    border-radius: 6px;
    background: {bg_tinted};
    color: {c['textSecondary']};
    border: 1px solid {c['border']};
  }}
  .two-col-tight {{ display: grid; grid-template-columns: 1.55fr 1fr; gap: 16px; align-items: center; }}
  .two-col-even {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .total-score-box {{
    background: {c['primarySoft']};
    border-radius: 10px;
    padding: 10px 12px;
    text-align: center;
  }}
  .total-label {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.1em; color: {c['primary']}; }}
  .total-val {{ font-family: 'Lora', Georgia, serif; font-size: 20px; font-weight: 700; margin: 4px 0; }}
  .total-hint {{ font-size: 9.5px; color: {c['textSecondary']}; }}
  .bridge-note {{
    margin-top: 10px;
    padding: 10px 13px;
    border-radius: 10px;
    background: {bg_tinted};
    border: 1px solid {c['border']};
    font-size: 11px;
    color: {c['textSecondary']};
    line-height: 1.48;
  }}

  /* Líneas para escribir */
  .field-label {{ font-size: 11px; font-weight: 600; color: {c['textSecondary']}; margin-bottom: 4px; }}
  .field-label-lg {{ font-size: 13px; font-weight: 700; color: {c['textPrimary']}; margin-bottom: 8px; }}
  .write-line {{ height: 24px; border-bottom: 1px solid {c['borderStrong']}; }}
  .num-line {{ display: flex; align-items: flex-end; gap: 8px; height: 26px; font-size: 12px; font-weight: 600; color: {c['textSecondary']}; }}
  .write-line-inline {{ flex: 1; border-bottom: 1px solid {c['borderStrong']}; height: 18px; }}
  .inline-q {{ font-size: 12px; color: {c['textPrimary']}; margin-top: 4px; }}

  /* Mini-manual */
  .step-flow {{ display: flex; flex-direction: column; align-items: stretch; gap: 8px; margin-top: 8px; }}
  .flow-card {{
    display: flex;
    align-items: center;
    gap: 18px;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 14px;
    padding: 20px 22px;
  }}
  .flow-num {{
    width: 48px;
    height: 48px;
    border-radius: 12px;
    background: {c['primary']};
    color: #FFFFFF;
    font-family: 'Lora', Georgia, serif;
    font-size: 20px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .flow-tag {{ font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: {c['primary']}; }}
  .flow-content h3 {{ font-family: 'Lora', Georgia, serif; font-size: 17px; margin: 2px 0 4px; }}
  .flow-content p {{ font-size: 12.8px; color: {c['textSecondary']}; }}
  .flow-arrow {{ text-align: center; font-size: 18px; color: {c['textMuted']}; line-height: 1; }}
  .golden-rule {{
    margin-top: auto;
    padding: 18px 22px;
    border-radius: 14px;
    background: {c['accentSoft']};
    border: 1px solid #E8CFC2;
    text-align: center;
  }}
  .golden-kicker {{ font-size: 10px; font-weight: 700; letter-spacing: 0.14em; color: {c['accent']}; margin-bottom: 5px; }}
  .golden-text {{ font-family: 'Lora', Georgia, serif; font-size: 16.5px; color: {c['textPrimary']}; }}

  /* Hoja maestra 10 reglas */
  .rules-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 6px; }}
  .rule-item {{
    display: flex;
    align-items: flex-start;
    gap: 11px;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 13px 14px;
  }}
  .rule-badge {{
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: {c['primarySoft']};
    color: {c['primary']};
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .rule-num {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.1em; color: {c['textMuted']}; }}
  .rule-txt {{ font-size: 12.4px; font-weight: 600; color: {c['textPrimary']}; line-height: 1.4; margin-top: 2px; }}

  /* 3 Bases */
  .base-page {{ display: flex; flex-direction: column; height: 100%; }}
  .dim-pill {{
    display: inline-block;
    align-self: flex-start;
    padding: 5px 12px;
    border-radius: 999px;
    border: 1px solid;
    font-size: 11px;
    font-weight: 600;
    margin: 4px 0 18px;
  }}
  .statement-card {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 14px;
    padding: 20px 22px;
  }}
  .statement-big {{ font-family: 'Lora', Georgia, serif; font-size: 19px; font-weight: 600; line-height: 1.38; margin-bottom: 10px; }}
  .statement-sub {{ font-size: 13.5px; color: {c['textSecondary']}; line-height: 1.6; }}
  .editorial-quote {{
    margin-top: auto;
    padding-top: 18px;
    border-top: 2px solid;
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 19px;
    color: {c['textPrimary']};
    text-align: center;
  }}

  /* Mapa 5 pasos */
  .map-timeline {{ display: flex; flex-direction: column; gap: 11px; margin-top: 6px; }}
  .map-row {{ display: flex; align-items: center; gap: 14px; }}
  .map-num {{
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: {c['primary']};
    color: #FFFFFF;
    font-family: 'Lora', Georgia, serif;
    font-size: 15px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .map-card {{
    flex: 1;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 12px 16px;
  }}
  .map-card h3 {{ font-family: 'Lora', Georgia, serif; font-size: 15px; margin-bottom: 3px; }}
  .map-card p {{ font-size: 12px; color: {c['textSecondary']}; }}

  /* Preparación y Día ordenado */
  .icon-list {{ list-style: none; display: flex; flex-direction: column; gap: 9px; margin-top: 8px; }}
  .icon-list li {{ display: flex; align-items: flex-start; gap: 10px; font-size: 12.8px; color: {c['textSecondary']}; }}
  .mk-good {{ color: {c['primary']}; font-weight: 700; }}
  .mk-bad {{ color: {c['accent']}; font-weight: 700; }}
  .ordered-list {{ list-style: none; display: flex; flex-direction: column; gap: 14px; }}
  .ordered-list li {{ display: flex; align-items: flex-start; gap: 12px; font-size: 14px; color: {c['textPrimary']}; line-height: 1.5; }}
  .ord-dot {{ width: 9px; height: 9px; border-radius: 50%; background: {c['primary']}; margin-top: 6px; flex-shrink: 0; }}
  .hero-quote-box {{
    margin-top: auto;
    padding: 28px 24px;
    border-radius: 16px;
    background: {c['primarySoft']};
    text-align: center;
  }}
  .hero-quote {{ font-family: 'Lora', Georgia, serif; font-size: 21px; font-style: italic; color: {c['textPrimary']}; line-height: 1.45; }}

  /* Portadas de Semana / Sección */
  .week-cover, .section-cover {{
    margin: auto 0;
    text-align: center;
    padding: 0 22px;
  }}
  .week-badge {{
    display: inline-block;
    padding: 7px 18px;
    border-radius: 999px;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.12em;
    margin-bottom: 18px;
  }}
  .week-cover-title {{
    font-family: 'Lora', Georgia, serif;
    font-size: 36px;
    font-weight: 700;
    line-height: 1.18;
    color: {c['textPrimary']};
  }}
  .section-cover-sub {{
    font-family: 'Lora', Georgia, serif;
    font-size: 20px;
    font-weight: 500;
    color: {c['accent']};
    margin-top: 6px;
  }}
  .week-rule {{ width: 64px; height: 4px; border-radius: 4px; margin: 18px auto; }}
  .week-motto {{
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 19px;
    color: {c['textPrimary']};
    margin-bottom: 8px;
  }}
  .week-focus {{ font-size: 13px; color: {c['textSecondary']}; margin-bottom: 26px; }}
  .week-days-preview {{
    text-align: left;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 14px;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .wdp-row {{ display: flex; gap: 14px; font-size: 12.2px; padding-bottom: 6px; border-bottom: 1px dashed {c['border']}; }}
  .wdp-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
  .wdp-row span {{ font-weight: 700; color: {c['textMuted']}; width: 52px; flex-shrink: 0; }}
  .section-cover-copy {{ font-size: 14.5px; color: {c['textSecondary']}; line-height: 1.68; margin-bottom: 14px; }}
  .section-cover-quote {{
    margin-top: 26px;
    padding: 16px 20px;
    border-radius: 12px;
    background: {bg_tinted};
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 17px;
    color: {c['primary']};
  }}

  /* Tarjetas de Día (2 por página) */
  .day-pair {{ display: flex; flex-direction: column; gap: 22px; flex: 1; justify-content: flex-start; }}
  .day-card {{
    flex: 1;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 14px;
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }}
  .day-head {{ display: flex; align-items: baseline; gap: 9px; }}
  .day-check {{ font-size: 17px; color: {c['textMuted']}; line-height: 1; }}
  .day-num {{ font-size: 11px; font-weight: 700; letter-spacing: 0.1em; flex-shrink: 0; }}
  .day-title {{ font-family: 'Lora', Georgia, serif; font-size: 18px; font-weight: 600; color: {c['textPrimary']}; line-height: 1.25; }}
  .day-idea {{ font-size: 12.8px; color: {c['textSecondary']}; line-height: 1.55; }}
  .day-idea strong {{ color: {c['textPrimary']}; }}
  .day-box {{
    background: {bg_tinted};
    border-radius: 10px;
    padding: 12px 15px;
  }}
  .day-box-label {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.12em; margin-bottom: 4px; }}
  .day-box p {{ font-size: 12.8px; color: {c['textPrimary']}; line-height: 1.52; }}
  .day-expense {{ font-size: 12.2px; color: {c['textSecondary']}; line-height: 1.48; }}
  .day-expense strong {{ color: {c['textPrimary']}; }}
  .day-note-wrap {{
    margin-top: auto;
    display: flex;
    align-items: flex-end;
    gap: 8px;
    padding-top: 6px;
  }}
  .day-note-label {{ font-size: 10.5px; font-weight: 600; color: {c['textMuted']}; white-space: nowrap; }}
  .day-quote {{
    padding-top: 9px;
    border-top: 1px dashed {c['border']};
    font-family: 'Lora', Georgia, serif;
    font-style: italic;
    font-size: 13.8px;
    color: {c['primary']};
  }}
  .outcome-card {{
    flex: 1;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 14px;
    padding: 22px 24px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .outcome-kicker {{ font-size: 10px; font-weight: 700; letter-spacing: 0.12em; margin-bottom: 6px; }}
  .outcome-title {{ font-family: 'Lora', Georgia, serif; font-size: 19px; margin-bottom: 12px; }}

  /* Checklists */
  .checklist {{ list-style: none; display: flex; flex-direction: column; gap: 10px; }}
  .checklist-tight {{ gap: 6px; }}
  .checklist li {{ display: flex; align-items: flex-start; gap: 10px; font-size: 12.5px; color: {c['textPrimary']}; }}
  .checklist-tight li {{ font-size: 11.6px; }}
  .chk-box {{ font-size: 15px; color: {c['primary']}; line-height: 1.15; flex-shrink: 0; }}

  /* Tabla comparativa Día 1 vs 30 */
  .compare-table {{ width: 100%; border-collapse: collapse; background: {bg_card}; border-radius: 10px; overflow: hidden; border: 1px solid {c['border']}; }}
  .compare-table th, .compare-table td {{ padding: 8px 11px; border-bottom: 1px solid {c['border']}; font-size: 12px; text-align: left; }}
  .compare-table th {{ background: {bg_tinted}; font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.06em; color: {c['textSecondary']}; }}
  .compare-table .dim-dot {{ margin-right: 7px; vertical-align: middle; }}
  .td-center {{ text-align: center !important; }}
  .tr-total td {{ background: {c['primarySoft']}; border-bottom: none; }}

  /* Carta de cierre */
  .letter-wrap {{ margin: auto 0; }}
  .letter-p {{ font-size: 14px; line-height: 1.72; color: {c['textSecondary']}; margin-bottom: 14px; }}
  .letter-footer-box {{
    margin-top: 22px;
    padding: 18px 22px;
    border-radius: 14px;
    background: {c['primarySoft']};
    border-left: 4px solid {c['primary']};
  }}
  .letter-close-line {{ font-family: 'Lora', Georgia, serif; font-size: 14.5px; color: {c['textPrimary']}; margin-bottom: 6px; }}
  .letter-close-line:last-child {{ margin-bottom: 0; font-weight: 600; color: {c['primary']}; }}

  /* Cuaderno Diario */
  .diario-head {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 13px;
  }}
  .diario-top-row {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
  .diario-day-tag {{ padding: 4px 10px; border-radius: 999px; color: #FFFFFF; font-size: 10px; font-weight: 700; letter-spacing: 0.1em; }}
  .diario-date {{ font-size: 11px; color: {c['textSecondary']}; font-weight: 600; }}
  .diario-title {{ font-family: 'Lora', Georgia, serif; font-size: 17px; font-weight: 600; }}
  .diario-quote {{ font-family: 'Lora', Georgia, serif; font-style: italic; font-size: 12px; color: {c['textSecondary']}; margin-top: 3px; }}
  .diario-section {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 11px;
    padding: 11px 14px;
    margin-bottom: 10px;
  }}
  .diario-label {{ font-size: 11.5px; font-weight: 700; color: {c['textPrimary']}; margin-bottom: 5px; }}
  .diario-label-row {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }}
  .diario-done {{ font-size: 11px; font-weight: 700; color: {c['primary']}; }}
  .diario-hint {{ font-weight: 400; color: {c['textMuted']}; font-size: 10.5px; }}
  .diario-micro-reminder {{
    font-size: 10.8px;
    color: {c['textSecondary']};
    background: {bg_tinted};
    padding: 6px 10px;
    border-radius: 7px;
    margin-bottom: 5px;
    line-height: 1.4;
  }}
  .mood-scale {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; margin-top: 4px; }}
  .mood-scale span {{
    text-align: center;
    padding: 6px 4px;
    border-radius: 8px;
    border: 1px solid {c['borderStrong']};
    background: {bg_tinted};
    font-size: 10.8px;
    color: {c['textSecondary']};
  }}
  .mood-scale strong {{ color: {c['primary']}; margin-right: 3px; }}
  .expense-mini-table {{ width: 100%; border-collapse: collapse; margin-top: 4px; }}
  .expense-mini-table th {{ font-size: 10px; text-transform: uppercase; color: {c['textMuted']}; text-align: left; padding: 4px 6px; border-bottom: 1px solid {c['border']}; }}
  .expense-mini-table td {{ height: 24px; padding: 3px 6px; border-bottom: 1px solid {c['border']}; font-size: 10.5px; color: {c['textMuted']}; font-weight: 600; }}

  /* Tablas y Plantillas Parte IV */
  .three-col-box {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 6px; }}
  .cat-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }}
  .cat-badge {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 10.5px; font-weight: 700; }}
  .cat-3 {{ background: {c['primarySoft']}; color: {c['primary']}; }}
  .cat-2 {{ background: #F2ECE1; color: #7C6242; }}
  .cat-1 {{ background: {c['accentSoft']}; color: {c['accent']}; }}

  /* Semana estable */
  .week-plan-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; flex: 1; }}
  .week-plan-col {{ display: flex; flex-direction: column; gap: 9px; }}
  .day-plan-card {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 10px;
    padding: 9px 12px;
  }}
  .dp-title {{ font-size: 10.5px; font-weight: 700; letter-spacing: 0.1em; color: {c['primary']}; margin-bottom: 5px; }}
  .dp-line {{ display: flex; align-items: flex-end; gap: 6px; height: 20px; font-size: 10.5px; color: {c['textSecondary']}; }}
  .dp-line span {{ flex-shrink: 0; font-weight: 600; }}
  .dp-line i {{ flex: 1; border-bottom: 1px solid {c['borderStrong']}; height: 14px; font-style: normal; }}
  .quote-mini-card {{
    margin-top: auto;
    background: {c['primarySoft']};
    border-radius: 12px;
    padding: 16px;
    text-align: center;
  }}
  .quote-mini-card p {{ font-family: 'Lora', Georgia, serif; font-style: italic; font-size: 16px; color: {c['textPrimary']}; }}

  /* Hoja SOS */
  .sos-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
  .sos-badge {{
    padding: 8px 18px;
    border-radius: 12px;
    background: {c['accent']};
    color: #FFFFFF;
    font-family: 'Lora', Georgia, serif;
    font-size: 22px;
    font-weight: 700;
    letter-spacing: 0.1em;
  }}
  .sos-steps {{ display: flex; flex-direction: column; gap: 10px; margin-top: 6px; }}
  .sos-step {{
    display: flex;
    gap: 14px;
    align-items: flex-start;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 12px 15px;
  }}
  .sos-num {{
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background: {c['accentSoft']};
    color: {c['accent']};
    font-weight: 700;
    font-size: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .sos-step > div:last-child {{ flex: 1; }}
  .sos-step h3 {{ font-family: 'Lora', Georgia, serif; font-size: 14.5px; margin-bottom: 3px; }}
  .sos-step p {{ font-size: 12px; color: {c['textSecondary']}; line-height: 1.48; }}

  /* Triple Ancla */
  .triple-mantra {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px solid {c['border']};
    text-align: center;
    font-size: 11.5px;
    font-weight: 700;
    color: {c['primary']};
  }}
  .three-rules {{ display: flex; flex-direction: column; gap: 12px; margin-top: 10px; }}
  .tr-item {{ display: flex; gap: 12px; align-items: flex-start; }}
  .tr-num {{
    width: 26px;
    height: 26px;
    border-radius: 8px;
    background: {c['primary']};
    color: #FFFFFF;
    font-weight: 700;
    font-size: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .tr-item strong {{ display: block; font-size: 13px; color: {c['textPrimary']}; }}
  .tr-item p {{ font-size: 12px; color: {c['textSecondary']}; margin-top: 2px; }}
  .ex-list {{ display: flex; flex-direction: column; gap: 9px; }}
  .ex-item {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-left: 4px solid #5F6F7E;
    border-radius: 10px;
    padding: 10px 14px;
  }}
  .ex-item strong {{ display: block; font-size: 12.8px; color: {c['textPrimary']}; margin-bottom: 2px; }}
  .ex-item p {{ font-size: 11.6px; color: {c['textSecondary']}; }}

  /* Día Base */
  .db-list {{ display: flex; flex-direction: column; gap: 11px; margin-top: 6px; }}
  .db-row {{
    display: flex;
    gap: 14px;
    align-items: flex-start;
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 13px 16px;
  }}
  .db-icon {{
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: {c['primarySoft']};
    color: {c['primary']};
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .db-row h3 {{ font-family: 'Lora', Georgia, serif; font-size: 14.5px; margin-bottom: 3px; }}
  .db-row p {{ font-size: 12px; color: {c['textSecondary']}; line-height: 1.48; }}

  /* Cierre y Contraportada */
  .goodbye-wrap {{
    margin: auto 0;
    text-align: center;
    padding: 0 36px;
  }}
  .goodbye-brand {{ font-size: 14px; font-weight: 700; letter-spacing: 0.2em; margin-top: 12px; color: {c['primary']}; }}
  .goodbye-title {{ font-family: 'Lora', Georgia, serif; font-size: 28px; font-weight: 600; margin-bottom: 18px; }}
  .goodbye-p {{ font-size: 15px; line-height: 1.75; color: {c['textSecondary']}; margin-bottom: 14px; }}
  .goodbye-sign {{ margin-top: 26px; font-family: 'Lora', Georgia, serif; font-style: italic; font-size: 15px; color: {c['primary']}; }}

  .back-cover {{
    margin: auto 0;
    text-align: center;
  }}
  .back-brand {{ font-size: 22px; font-weight: 700; letter-spacing: 0.24em; margin-top: 18px; color: {c['textPrimary']}; }}
  .back-sub {{ font-size: 13px; color: {c['textSecondary']}; margin-top: 6px; }}
  .back-slogan {{ font-family: 'Lora', Georgia, serif; font-style: italic; font-size: 18px; color: {c['accent']}; margin: 18px 0 36px; }}
  .back-meta {{ display: inline-flex; gap: 10px; padding: 10px 20px; border-radius: 999px; background: {bg_tinted}; font-size: 11.5px; color: {c['textSecondary']}; font-weight: 600; }}

  /* Fase 0 — Blindaje Anti-IA: diagramas, ejemplos resueltos, Plan B y TOC clicable */
  .mb-xs {{ margin-bottom: 10px; }}
  a.toc-row {{ text-decoration: none; color: inherit; }}
  .transparency-box {{
    background: {bg_tinted};
    border: 1px solid {c['border']};
    border-left: 4px solid {c['primary']};
    border-radius: 10px;
    padding: 12px 14px;
    font-size: 11px;
    line-height: 1.5;
    color: {c['textSecondary']};
  }}
  .transparency-box strong {{ color: {c['textPrimary']}; }}
  .diagram-box {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 10px 12px;
  }}
  .day-card-full {{
    padding: 20px 22px;
  }}
  .day-card-full .day-idea {{ font-size: 13px; line-height: 1.58; margin-bottom: 12px; }}
  .day-card-full .day-box {{ padding: 12px 14px; margin-bottom: 12px; }}
  .day-card-full .day-box p {{ font-size: 12.6px; line-height: 1.52; }}
  .day-example-box {{
    background: #F2F6F2;
    border: 1px solid #D4DFD5;
    border-left: 4px solid #4A5D4E;
    border-radius: 10px;
    padding: 11px 14px;
    margin-bottom: 10px;
  }}
  .day-planb-box {{
    background: #FBF4EF;
    border: 1px solid #EBD7CA;
    border-left: 4px solid #C67D5B;
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 12px;
  }}
  .day-sub-label {{
    font-size: 9.8px;
    font-weight: 700;
    letter-spacing: 0.08em;
    margin-bottom: 4px;
  }}
  .day-example-box p, .day-planb-box p {{
    font-size: 12px;
    line-height: 1.5;
    color: {c['textPrimary']};
  }}
  .eval-split {{
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 14px;
    align-items: center;
  }}
  .pentagon-wrap {{
    background: {bg_card};
    border: 1px solid {c['border']};
    border-radius: 12px;
    padding: 8px;
    text-align: center;
  }}
  .pentagon-legend {{
    font-size: 10px;
    color: {c['textSecondary']};
    margin-top: 2px;
  }}
  .solved-table td {{
    font-size: 11.4px;
    padding: 6px 8px;
  }}
  .triple-mantra {{
    display: block;
    text-align: center;
  }}
</style>
</head>
<body>
  {"".join(pages)}
</body>
</html>
"""


def scrub_metadata(pdf_path: Path, meta: dict, outline: list[tuple[int, str, int]] | None = None) -> None:
    """Limpia por completo metadatos del navegador, escribe marcadores (outline) y asigna metadatos institucionales anónimos."""
    tmp_path = pdf_path.with_suffix(".tmp.pdf")
    doc = pymupdf.open(pdf_path)
    doc.set_metadata({
        "title": meta["title"],
        "author": meta["author"],
        "subject": f"{meta['methodFull']} — {meta['subtitle']}",
        "keywords": f"VIDA EN ORDEN, Método VIDA, App 30 Días, Cuaderno de Trabajo, {meta['instagram']}",
        "creator": meta["author"],
        "producer": meta["author"],
    })
    if outline:
        doc.set_toc([[lvl, title, page] for lvl, title, page in outline])
    doc.save(tmp_path, garbage=4, deflate=True)
    doc.close()
    tmp_path.replace(pdf_path)


def render_pdf(
    html_str: str,
    out_path: Path,
    meta: dict,
    expected_pages: int,
    outline: list[tuple[int, str, int]] | None = None,
) -> None:
    chrome_path = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    launch_kwargs = {"headless": True}
    if chrome_path:
        launch_kwargs["executable_path"] = chrome_path

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 816, "height": 1056})
        page.set_content(html_str, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.pdf(
            path=str(out_path),
            format="Letter",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        browser.close()

    scrub_metadata(out_path, meta, outline=outline)

    doc = pymupdf.open(out_path)
    actual = len(doc)
    md = doc.metadata
    toc_len = len(doc.get_toc())
    annots = sum(len(list(pg.links())) for pg in doc)
    doc.close()
    if actual != expected_pages:
        raise RuntimeError(f"{out_path.name}: se esperaban {expected_pages} páginas, pero se generaron {actual} (posible desborde CSS).")
    size_kb = out_path.stat().st_size / 1024
    print(f"✓ {out_path.relative_to(REPO_ROOT)} — {actual} págs · {size_kb:.0f} KB · bookmarks={toc_len} · links={annots} · Author={md.get('author')!r}")


def main() -> None:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    content = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    pages, toc_map, outline = build_pages(tokens, content)
    expected = len(pages)
    print(f"Generando Cuaderno Principal ({expected} páginas densas verificadas)...")
    print("Mapa de índice:", json.dumps(toc_map, ensure_ascii=False))

    # 1. Edición Digital Editorial (con índice clicable y marcadores)
    html_digital = build_html_document(tokens, pages, print_mode=False)
    render_pdf(
        html_digital,
        OUT_DIR / "VIDA-EN-ORDEN-Sistema-30-Dias-Digital.pdf",
        content["meta"],
        expected,
        outline=outline,
    )

    # 2. Edición Imprimible (ahorro de tinta)
    html_print = build_html_document(tokens, pages, print_mode=True)
    render_pdf(
        html_print,
        OUT_DIR / "VIDA-EN-ORDEN-Sistema-30-Dias-Impresion.pdf",
        content["meta"],
        expected,
        outline=outline,
    )

    # 3. Bono Imprimible Aparte: Cuaderno Diario (30 hojas diarias)
    diario_pages, diario_outline = build_diario_bonus_pages(tokens, content)
    html_diario = build_html_document(tokens, diario_pages, print_mode=True)
    render_pdf(
        html_diario,
        OUT_DIR / "VIDA-EN-ORDEN-Cuaderno-Diario-Imprimible-30-Dias.pdf",
        content["meta"],
        len(diario_pages),
        outline=diario_outline,
    )

    print("\nListo: guía principal (Digital + Impresión) y bono imprimible de 30 hojas generados sin metadatos personales.")


if __name__ == "__main__":
    main()
