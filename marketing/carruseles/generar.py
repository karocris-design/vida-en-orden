#!/usr/bin/env python3
"""
Máquina de Carruseles — VIDA EN ORDEN
Genera diapositivas PNG 1080x1350 conectadas a marca/design-tokens.json.
Funciona igual en Linux (nube) y macOS.
"""

import base64
import html
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent.parent
TOKENS_PATH = REPO_ROOT / "marca" / "design-tokens.json"
DATA_PATH = BASE_DIR / "carruseles.json"
OUT_DIR = BASE_DIR / "output"

_IMG_CACHE = {}


def load_data_uri(rel_path: str) -> str:
    if not rel_path:
        return ""
    if rel_path in _IMG_CACHE:
        return _IMG_CACHE[rel_path]
    full = BASE_DIR / rel_path
    if not full.exists():
        return ""
    ext = full.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    b64 = base64.b64encode(full.read_bytes()).decode("ascii")
    uri = f"data:{mime};base64,{b64}"
    _IMG_CACHE[rel_path] = uri
    return uri


RADAR_SVG = """
<svg viewBox="-55 0 470 315" width="440" height="295" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <polygon points="180,46 286,123 245,248 115,248 74,123" fill="rgba(242,236,225,0.6)" stroke="#CFC4B2" stroke-width="2"/>
  <polygon points="180,73 260,131 229,225 131,225 100,131" fill="none" stroke="#CFC4B2" stroke-width="1.5"/>
  <polygon points="180,100 233,139 213,202 147,202 127,139" fill="rgba(242,236,225,0.6)" stroke="#CFC4B2" stroke-width="1.5"/>
  <polygon points="180,127 207,147 196,179 164,179 153,147" fill="none" stroke="#CFC4B2" stroke-width="1.5"/>
  <line x1="180" y1="158" x2="180" y2="46" stroke="#CFC4B2" stroke-width="1.5"/>
  <line x1="180" y1="158" x2="286" y2="123" stroke="#CFC4B2" stroke-width="1.5"/>
  <line x1="180" y1="158" x2="245" y2="248" stroke="#CFC4B2" stroke-width="1.5"/>
  <line x1="180" y1="158" x2="115" y2="248" stroke="#CFC4B2" stroke-width="1.5"/>
  <line x1="180" y1="158" x2="74" y2="123" stroke="#CFC4B2" stroke-width="1.5"/>
  <polygon points="180,76 268,129 224,220 132,226 98,132" fill="rgba(74,93,78,0.28)" stroke="#243629" stroke-width="4" stroke-linejoin="round"/>
  <circle cx="180" cy="76" r="8" fill="#243629" stroke="#FFFFFF" stroke-width="2.5"/>
  <circle cx="268" cy="129" r="8" fill="#D96B43" stroke="#FFFFFF" stroke-width="2.5"/>
  <circle cx="224" cy="220" r="8" fill="#4A5D4E" stroke="#FFFFFF" stroke-width="2.5"/>
  <circle cx="132" cy="226" r="8" fill="#9B7B54" stroke="#FFFFFF" stroke-width="2.5"/>
  <circle cx="98" cy="132" r="8" fill="#4A5D6E" stroke="#FFFFFF" stroke-width="2.5"/>
  <text x="180" y="29" text-anchor="middle" fill="#141412" font-size="22" font-weight="800" font-family="Plus Jakarta Sans, sans-serif">Mente</text>
  <text x="298" y="130" text-anchor="start" fill="#141412" font-size="22" font-weight="800" font-family="Plus Jakarta Sans, sans-serif">Tiempo</text>
  <text x="255" y="280" text-anchor="middle" fill="#141412" font-size="22" font-weight="800" font-family="Plus Jakarta Sans, sans-serif">Energía</text>
  <text x="105" y="280" text-anchor="middle" fill="#141412" font-size="22" font-weight="800" font-family="Plus Jakarta Sans, sans-serif">Dinero</text>
  <text x="62" y="130" text-anchor="end" fill="#141412" font-size="22" font-weight="800" font-family="Plus Jakarta Sans, sans-serif">Hábitos</text>
</svg>
"""


def esc(text: str) -> str:
    return html.escape(str(text or ""))


def render_body(slide: dict, carousel: dict, accent: str) -> str:
    stype = slide["type"]

    if stype == "cover":
        return f"""
        <div class="cover-poster">
          <div class="cover-pill">{esc(slide['eyebrow'])}</div>
          <h1 class="cover-title">
            {esc(slide['headline'])}
            <span class="cover-highlight">{esc(slide['highlight'])}</span>
          </h1>
          <div class="cover-rule"></div>
          <p class="cover-subtitle">{esc(slide['subtitle'])}</p>
        </div>
        """

    if stype == "contrast":
        bad_li = "".join(f'<li><span class="mark mark-bad">✕</span><span>{esc(x)}</span></li>' for x in slide["badItems"])
        good_li = "".join(f'<li><span class="mark mark-good">✓</span><span>{esc(x)}</span></li>' for x in slide["goodItems"])
        return f"""
        <div class="content-wrap">
          <div class="eyebrow-pill">{esc(slide['eyebrow'])}</div>
          <h2 class="slide-title">{esc(slide['headline'])}</h2>
          <div class="contrast-stack">
            <div class="contrast-card card-bad">
              <div class="card-tag tag-bad">{esc(slide['badTitle'])}</div>
              <ul class="bullet-list">{bad_li}</ul>
            </div>
            <div class="contrast-card card-good">
              <div class="card-tag tag-good">{esc(slide['goodTitle'])}</div>
              <ul class="bullet-list">{good_li}</ul>
            </div>
          </div>
        </div>
        """

    if stype == "concept":
        img_uri = load_data_uri(slide.get("image") or carousel.get("conceptImage", ""))
        strip_html = f"""
          <div class="concept-photo-strip">
            <img src="{img_uri}" alt="" />
          </div>
        """ if img_uri else ""
        return f"""
        <div class="content-wrap">
          <div class="eyebrow-pill">{esc(slide['eyebrow'])}</div>
          <h2 class="slide-title concept-title">{esc(slide['headline'])}</h2>
          {strip_html}
          <div class="bold-card concept-main">
            <p class="body-lg">{esc(slide['body'])}</p>
          </div>
          <div class="callout-dark">
            <p class="callout-label">{esc(slide['calloutLabel'])}</p>
            <p class="callout-text">{esc(slide['calloutText'])}</p>
          </div>
        </div>
        """

    if stype == "steps":
        cards = []
        for item in slide["items"]:
            cards.append(f"""
            <div class="bold-card step-card">
              <div class="step-num">{esc(item['num'])}</div>
              <div class="step-copy">
                <h3>{esc(item['title'])}</h3>
                <p>{esc(item['desc'])}</p>
              </div>
            </div>
            """)
        return f"""
        <div class="content-wrap">
          <div class="eyebrow-pill">{esc(slide['eyebrow'])}</div>
          <h2 class="slide-title">{esc(slide['headline'])}</h2>
          <div class="steps-stack">
            {''.join(cards)}
          </div>
        </div>
        """

    if stype == "quote":
        return f"""
        <div class="quote-wrap">
          <div class="quote-mark">“</div>
          <p class="quote-eyebrow">{esc(slide['eyebrow'])}</p>
          <blockquote class="quote-text">{esc(slide['quote'])}</blockquote>
          <div class="quote-rule"></div>
          <p class="quote-subnote">{esc(slide['subnote'])}</p>
        </div>
        """

    if stype == "cta":
        return f"""
        <div class="cta-wrap">
          <div class="cta-eyebrow">{esc(slide['eyebrow'])}</div>
          <h2 class="cta-title">{esc(slide['headline'])}</h2>
          <div class="cta-radar-card">
            {RADAR_SVG}
          </div>
          <p class="cta-body">{esc(slide['body'])}</p>
          <div class="cta-pill">
            <span>{esc(slide['badge'])}</span>
          </div>
        </div>
        """

    raise ValueError(f"Tipo de slide no soportado: {stype}")


def build_comic_slide_html(tokens: dict, carousel: dict, slide: dict, idx: int, total: int) -> str:
    img_uri = load_data_uri(slide.get("image", ""))
    left_text = slide.get("leftText", "")
    right_text = slide.get("rightText", "")
    highlight_cta = slide.get("highlightCta", "")
    left_size = slide.get("leftSize", 44)
    right_size = slide.get("rightSize", 42)
    left_top = slide.get("leftTop", 155)
    right_top = slide.get("rightTop", 230)

    def fmt_lines(txt: str) -> str:
        # Permite resaltar frases con **texto** en negrita
        parts = esc(txt).split("**")
        out = []
        for i, p in enumerate(parts):
            out.append(f"<strong>{p}</strong>" if i % 2 == 1 else p)
        return "".join(out).replace("\n", "<br/>")

    cta_html = (
        f'<div class="comic-cta-highlight">{fmt_lines(highlight_cta)}</div>'
        if highlight_cta
        else ""
    )

    left_block = f"""
      <div class="speech left" style="top: {left_top}px; font-size: {left_size}px;">
        <div class="speech-text">{fmt_lines(left_text)}</div>
        {cta_html}
        <svg class="tail tail-left" viewBox="0 0 90 100" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M22 6 C14 48, 34 82, 74 92" stroke="#1F1F1C" stroke-width="4.5" stroke-linecap="round"/>
        </svg>
      </div>
    """ if left_text else ""

    right_block = f"""
      <div class="speech right" style="top: {right_top}px; font-size: {right_size}px;">
        <div class="speech-text">{fmt_lines(right_text)}</div>
        <svg class="tail tail-right" viewBox="0 0 90 100" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M68 6 C76 48, 56 82, 16 92" stroke="#1F1F1C" stroke-width="4.5" stroke-linecap="round"/>
        </svg>
      </div>
    """ if right_text else ""

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,600;1,500&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px;
      height: 1350px;
      overflow: hidden;
      background: #FAF7F2;
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .comic-canvas {{
      position: relative;
      width: 1080px;
      height: 1350px;
      background: #FAF7F2;
      overflow: hidden;
    }}
    .comic-art {{
      position: absolute;
      left: 0;
      right: 0;
      bottom: 42px;
      width: 1080px;
      height: 1308px;
      object-fit: cover;
      object-position: center bottom;
      mix-blend-mode: multiply;
      pointer-events: none;
    }}
    .comic-top {{
      position: absolute;
      top: 44px;
      left: 60px;
      right: 60px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      z-index: 10;
    }}
    .comic-handle {{
      font-size: 24px;
      font-weight: 700;
      color: #4A5D4E;
      letter-spacing: 0.02em;
    }}
    .comic-num {{
      font-size: 24px;
      font-weight: 700;
      color: #4A5D4E;
    }}
    .speech {{
      position: absolute;
      z-index: 10;
      color: #141412;
      font-weight: 600;
      line-height: 1.18;
      letter-spacing: -0.015em;
      text-align: center;
    }}
    .speech strong {{
      font-weight: 800;
      color: #141412;
    }}
    .speech.left {{
      left: 48px;
      width: 500px;
    }}
    .speech.right {{
      right: 48px;
      width: 455px;
    }}
    .comic-cta-highlight {{
      display: inline-block;
      margin-top: 20px;
      padding: 12px 24px;
      border-radius: 14px;
      background: #F4D9B6;
      color: #141412;
      font-size: 34px;
      font-weight: 800;
      line-height: 1.2;
      box-shadow: 0 4px 0 rgba(198, 125, 91, 0.35);
    }}
    .tail {{
      display: block;
      width: 72px;
      height: 78px;
      margin-top: 10px;
    }}
    .tail-left {{
      margin-left: 145px;
    }}
    .tail-right {{
      margin-left: auto;
      margin-right: 120px;
    }}
    .comic-footer {{
      position: absolute;
      bottom: 26px;
      left: 60px;
      right: 60px;
      text-align: center;
      font-size: 21px;
      font-weight: 600;
      color: #4A5D4E;
      letter-spacing: 0.03em;
      z-index: 10;
    }}
  </style>
</head>
<body>
  <div class="comic-canvas">
    <img class="comic-art" src="{img_uri}" alt="" />
    <header class="comic-top">
      <span class="comic-handle">@vida.orden</span>
      <span class="comic-num">({idx + 1:02d})</span>
    </header>
    {left_block}
    {right_block}
    <footer class="comic-footer">VIDA EN ORDEN · Menos ruido. Más vida.</footer>
  </div>
</body>
</html>
"""


def build_grid_slide_html(tokens: dict, carousel: dict, slide: dict, idx: int, total: int) -> str:
    def fmt_rich(txt: str) -> str:
        # **texto** -> terracota acento negrita; ==texto== -> resaltador amarillo
        s = esc(txt)
        parts = s.split("**")
        out = []
        for i, p in enumerate(parts):
            out.append(f'<span class="accent-word">{p}</span>' if i % 2 == 1 else p)
        s = "".join(out)
        hparts = s.split("==")
        hout = []
        for i, p in enumerate(hparts):
            hout.append(f'<mark class="hl-mark">{p}</mark>' if i % 2 == 1 else p)
        return "".join(hout).replace("\n", "<br/>")

    eyebrow = slide.get("eyebrow", "")
    headline = slide.get("headline", "")
    sub = slide.get("sub", "")
    bullets = slide.get("bullets", [])
    closing = slide.get("closing", "")
    badge = slide.get("badge", "")
    img_path = slide.get("demoImage", "")
    img_uri = load_data_uri(img_path) if img_path else ""

    eyebrow_html = f'<div class="grid-eyebrow">{esc(eyebrow)}</div>' if eyebrow else ""
    sub_html = f'<p class="grid-sub">{fmt_rich(sub)}</p>' if sub else ""
    bullets_html = (
        '<ul class="grid-checks">'
        + "".join(
            f'<li><span class="chk">✓</span><span>{fmt_rich(b)}</span></li>'
            for b in bullets
        )
        + "</ul>"
        if bullets
        else ""
    )
    demo_html = (
        f"""
        <div class="grid-demo-frame">
          <div class="grid-demo-notch"></div>
          <img src="{img_uri}" alt="" />
        </div>
        """
        if img_uri
        else ""
    )
    closing_html = f'<p class="grid-closing">{fmt_rich(closing)}</p>' if closing else ""
    badge_html = f'<div class="grid-badge">{esc(badge)}</div>' if badge else ""
    footer_cue = "Guárdalo ↗" if idx == total - 1 else "Desliza →"

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,600;1,500&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px;
      height: 1350px;
      overflow: hidden;
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .grid-canvas {{
      width: 1080px;
      height: 1350px;
      background-color: #FAF7F2;
      background-image:
        linear-gradient(to right, rgba(74, 93, 78, 0.085) 1.5px, transparent 1.5px),
        linear-gradient(to bottom, rgba(74, 93, 78, 0.085) 1.5px, transparent 1.5px);
      background-size: 44px 44px;
      padding: 56px 70px 52px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      color: #141412;
    }}
    .grid-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .grid-brand {{
      font-size: 24px;
      font-weight: 700;
      color: #4A5D4E;
      letter-spacing: 0.02em;
    }}
    .grid-counter {{
      font-size: 24px;
      font-weight: 800;
      color: #FFFFFF;
      background: #4A5D4E;
      padding: 8px 20px;
      border-radius: 999px;
    }}
    .grid-main {{
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 28px;
      padding: 22px 0;
    }}
    .grid-eyebrow {{
      display: inline-block;
      align-self: flex-start;
      padding: 10px 22px;
      border-radius: 999px;
      background: rgba(198, 125, 91, 0.14);
      color: #9A4A27;
      font-size: 24px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    .grid-headline {{
      font-size: {60 if img_uri else 72}px;
      font-weight: 800;
      line-height: 1.09;
      letter-spacing: -0.025em;
      color: #141412;
    }}
    .accent-word {{
      color: #C44D28;
    }}
    .hl-mark {{
      background: #F6DF7B;
      color: #141412;
      padding: 2px 10px;
      border-radius: 8px;
    }}
    .grid-sub {{
      font-size: {34 if img_uri else 40}px;
      font-weight: 600;
      line-height: 1.28;
      color: #36332E;
    }}
    .grid-checks {{
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 20px;
      margin-top: 6px;
    }}
    .grid-checks li {{
      display: flex;
      align-items: flex-start;
      gap: 18px;
      font-size: 36px;
      font-weight: 700;
      line-height: 1.25;
      color: #141412;
    }}
    .chk {{
      width: 48px;
      height: 48px;
      border-radius: 12px;
      background: #4A5D4E;
      color: #FFFFFF;
      font-size: 28px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      margin-top: 2px;
    }}
    .grid-demo-frame {{
      align-self: center;
      width: 470px;
      height: 670px;
      border-radius: 44px;
      background: #1C1C19;
      padding: 14px;
      box-shadow: 0 26px 60px rgba(20, 20, 18, 0.22);
      position: relative;
      overflow: hidden;
      margin-top: 4px;
    }}
    .grid-demo-notch {{
      position: absolute;
      top: 22px;
      left: 50%;
      transform: translateX(-50%);
      width: 110px;
      height: 22px;
      border-radius: 999px;
      background: #11110F;
      z-index: 5;
    }}
    .grid-demo-frame img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top center;
      border-radius: 32px;
      display: block;
    }}
    .grid-closing {{
      font-size: 36px;
      font-weight: 800;
      line-height: 1.25;
      color: #141412;
      border-left: 8px solid #C44D28;
      padding-left: 22px;
      margin-top: 8px;
    }}
    .grid-badge {{
      display: inline-flex;
      align-self: flex-start;
      background: #4A5D4E;
      color: #FFFFFF;
      padding: 20px 36px;
      border-radius: 999px;
      font-size: 30px;
      font-weight: 800;
      letter-spacing: 0.01em;
      box-shadow: 0 12px 28px rgba(74, 93, 78, 0.28);
      margin-top: 6px;
    }}
    .grid-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-top: 2px solid rgba(74, 93, 78, 0.16);
      padding-top: 22px;
    }}
    .grid-footer-brand {{
      font-size: 22px;
      font-weight: 700;
      color: #4A5D4E;
      letter-spacing: 0.04em;
    }}
    .grid-footer-cue {{
      font-size: 24px;
      font-weight: 800;
      color: #C44D28;
    }}
  </style>
</head>
<body>
  <div class="grid-canvas">
    <header class="grid-top">
      <span class="grid-brand">@vida.orden · {esc(carousel['pilar'])}</span>
      <span class="grid-counter">{idx + 1:02d} / {total:02d}</span>
    </header>
    <main class="grid-main">
      {eyebrow_html}
      <h1 class="grid-headline">{fmt_rich(headline)}</h1>
      {sub_html}
      {demo_html}
      {bullets_html}
      {closing_html}
      {badge_html}
    </main>
    <footer class="grid-footer">
      <span class="grid-footer-brand">VIDA EN ORDEN · Menos ruido. Más vida.</span>
      <span class="grid-footer-cue">{footer_cue}</span>
    </footer>
  </div>
</body>
</html>
"""


def build_verdad_slide_html(tokens: dict, carousel: dict, slide: dict, idx: int, total: int) -> str:
    img_uri = load_data_uri(slide.get("image", ""))
    kicker = slide.get("kicker", "VIDA EN ORDEN")
    headline = slide.get("headline", "")
    body = slide.get("body", "")
    footer_note = slide.get("footerNote", "Guárdalo · Envíalo a alguien que lo necesite")

    def fmt_accent(txt: str) -> str:
        parts = esc(txt).split("**")
        out = []
        for i, p in enumerate(parts):
            out.append(f'<span class="v-accent">{p}</span>' if i % 2 == 1 else p)
        return "".join(out).replace("\n", "<br/>")

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,600;1,500&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px;
      height: 1350px;
      overflow: hidden;
      background: #FAF7F2;
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .v-canvas {{
      position: relative;
      width: 1080px;
      height: 1350px;
      background: #F6F0E4;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      padding: 44px 64px 28px;
    }}
    .v-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-shrink: 0;
    }}
    .v-handle {{
      font-size: 24px;
      font-weight: 800;
      color: #1E3A2A;
      letter-spacing: 0.04em;
    }}
    .v-kicker {{
      font-size: 20px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #9A3314;
      background: #FCECE6;
      padding: 8px 18px;
      border-radius: 999px;
    }}
    .v-copy {{
      margin-top: 34px;
      margin-bottom: 18px;
      text-align: center;
      flex-shrink: 0;
    }}
    .v-headline {{
      font-size: 54px;
      font-weight: 800;
      line-height: 1.1;
      letter-spacing: -0.026em;
      color: #0E110F;
      margin-bottom: 18px;
    }}
    .v-accent {{
      color: #C44D28;
    }}
    .v-rule {{
      width: 72px;
      height: 5px;
      border-radius: 999px;
      background: #1E3A2A;
      margin: 0 auto 18px;
    }}
    .v-body {{
      font-size: 30px;
      font-weight: 600;
      line-height: 1.34;
      color: #262B28;
      max-width: 900px;
      margin: 0 auto;
    }}
    .v-art-wrap {{
      flex: 1;
      min-height: 0;
      width: 1080px;
      margin: 0 -64px;
      display: flex;
      align-items: flex-end;
      justify-content: center;
      overflow: hidden;
    }}
    .v-art {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 88%;
      mix-blend-mode: multiply;
      -webkit-mask-image: linear-gradient(to bottom, transparent 0%, black 14%);
      mask-image: linear-gradient(to bottom, transparent 0%, black 14%);
      pointer-events: none;
    }}
    .v-footer {{
      margin-top: 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 21px;
      font-weight: 700;
      color: #1E3A2A;
      flex-shrink: 0;
    }}
    .v-footer-right {{
      color: #C44D28;
    }}
  </style>
</head>
<body>
  <div class="v-canvas">
    <header class="v-top">
      <span class="v-handle">@vida.orden</span>
      <span class="v-kicker">{esc(kicker)}</span>
    </header>
    <section class="v-copy">
      <h1 class="v-headline">{fmt_accent(headline)}</h1>
      <div class="v-rule"></div>
      <p class="v-body">{fmt_accent(body)}</p>
    </section>
    <div class="v-art-wrap">
      <img class="v-art" src="{img_uri}" alt="" />
    </div>
    <footer class="v-footer">
      <span>VIDA EN ORDEN · Menos ruido. Más vida.</span>
      <span class="v-footer-right">{esc(footer_note)}</span>
    </footer>
  </div>
</body>
</html>
"""


def build_slide_html(tokens: dict, carousel: dict, slide: dict, idx: int, total: int) -> str:
    colors = tokens["colors"]
    accent = colors["dimensions"].get(carousel.get("accentDim", "mente"), colors["primary"])
    stype = slide["type"]

    if stype == "comic":
        return build_comic_slide_html(tokens, carousel, slide, idx, total)
    if stype == "grid":
        return build_grid_slide_html(tokens, carousel, slide, idx, total)
    if stype == "verdad":
        return build_verdad_slide_html(tokens, carousel, slide, idx, total)

    is_dark_slide = stype in ("cover", "quote", "cta")
    bg_class = "theme-dark" if is_dark_slide else "theme-light"

    bg_style = ""
    if stype == "cover":
        cover_uri = load_data_uri(slide.get("image") or carousel.get("coverImage", ""))
        if cover_uri:
            bg_style = (
                f"background-image: linear-gradient(180deg, rgba(16, 24, 19, 0.56) 0%, "
                f"rgba(16, 24, 19, 0.78) 46%, rgba(14, 20, 16, 0.96) 100%), "
                f"url('{cover_uri}'); background-size: cover; background-position: center;"
            )
    elif stype == "quote":
        quote_theme = slide.get("theme", "sage")
        quote_bg_uri = load_data_uri("assets/bg-calma-sage.jpg" if quote_theme == "sage" else "assets/bg-pausa-warm.jpg")
        if quote_bg_uri:
            bg_style = (
                f"background-image: linear-gradient(155deg, rgba(22, 34, 26, 0.86) 0%, rgba(14, 22, 17, 0.95) 100%), "
                f"url('{quote_bg_uri}'); background-size: cover; background-position: center;"
            )

    dots = "".join(
        f'<span class="dot {"active" if i == idx else ""}"></span>'
        for i in range(total)
    )
    footer_right = "Guarda este post ↗" if idx == total - 1 else "Desliza →"
    body_html = render_body(slide, carousel, accent)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,600;0,700;1,500;1,700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px;
      height: 1350px;
      overflow: hidden;
      font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}
    .canvas {{
      width: 1080px;
      height: 1350px;
      padding: 54px 62px 50px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
    }}
    .theme-light {{
      background-color: #FAF7F2;
      background-image:
        radial-gradient(circle at 96% 4%, rgba(217, 107, 67, 0.10) 0%, transparent 36%),
        radial-gradient(circle at 6% 96%, rgba(36, 54, 41, 0.08) 0%, transparent 38%);
      color: #141412;
    }}
    .theme-dark {{
      background: linear-gradient(155deg, #213226 0%, #152119 100%);
      color: #FFFFFF;
    }}
    .top-stripe {{
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 12px;
      background: linear-gradient(90deg, #243629 0%, #D96B43 100%);
    }}

    /* TOP & FOOTER */
    .slide-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 20px;
      border-bottom: 2px solid rgba(20, 20, 18, 0.14);
    }}
    .theme-dark .slide-top {{
      border-bottom-color: rgba(255, 255, 255, 0.22);
    }}
    .brand-lockup {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .brand-name {{
      font-size: 24px;
      font-weight: 800;
      letter-spacing: 0.16em;
      color: #1F2E23;
    }}
    .theme-dark .brand-name {{
      color: #FFFFFF;
    }}
    .brand-sep {{
      width: 2px;
      height: 22px;
      background: rgba(20, 20, 18, 0.28);
    }}
    .theme-dark .brand-sep {{
      background: rgba(255, 255, 255, 0.4);
    }}
    .brand-pilar {{
      font-size: 23px;
      font-weight: 700;
      color: #3D3A34;
    }}
    .theme-dark .brand-pilar {{
      color: rgba(255, 255, 255, 0.90);
    }}
    .slide-counter {{
      font-size: 24px;
      font-weight: 800;
      font-variant-numeric: tabular-nums;
      color: #FFFFFF;
      background: #1F2E23;
      padding: 8px 22px;
      border-radius: 999px;
    }}
    .theme-dark .slide-counter {{
      background: rgba(255, 255, 255, 0.18);
      border: 1.5px solid rgba(255, 255, 255, 0.35);
      color: #FFFFFF;
    }}

    .slide-main {{
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
      padding: 20px 0;
    }}

    .slide-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 20px;
      border-top: 2px solid rgba(20, 20, 18, 0.14);
    }}
    .theme-dark .slide-footer {{
      border-top-color: rgba(255, 255, 255, 0.22);
    }}
    .slogan {{
      font-family: 'Lora', Georgia, serif;
      font-style: italic;
      font-size: 26px;
      font-weight: 600;
      color: #2E2C27;
    }}
    .theme-dark .slogan {{
      color: rgba(255, 255, 255, 0.90);
    }}
    .footer-right {{
      display: flex;
      align-items: center;
      gap: 22px;
    }}
    .dots {{
      display: flex;
      gap: 9px;
      align-items: center;
    }}
    .dot {{
      width: 11px;
      height: 11px;
      border-radius: 999px;
      background: rgba(20, 20, 18, 0.22);
    }}
    .dot.active {{
      width: 34px;
      background: #D96B43;
    }}
    .theme-dark .dot {{
      background: rgba(255, 255, 255, 0.35);
    }}
    .theme-dark .dot.active {{
      background: #F4A982;
    }}
    .swipe-cue {{
      font-size: 25px;
      font-weight: 800;
      color: #141412;
    }}
    .theme-dark .swipe-cue {{
      color: #FFFFFF;
    }}

    /* SHARED BOLD TYPOGRAPHY */
    .eyebrow-pill {{
      display: inline-block;
      align-self: flex-start;
      padding: 10px 24px;
      border-radius: 999px;
      background: #D96B43;
      color: #FFFFFF;
      font-size: 23px;
      font-weight: 800;
      letter-spacing: 0.10em;
      text-transform: uppercase;
      margin-bottom: 22px;
    }}
    .slide-title {{
      font-family: 'Lora', Georgia, serif;
      font-size: 64px;
      font-weight: 700;
      line-height: 1.12;
      letter-spacing: -0.02em;
      margin-bottom: 34px;
      color: #141412;
    }}

    /* COVER POSTER (FULL BLEED, GIANT HIGH-CONTRAST) */
    .cover-poster {{
      display: flex;
      flex-direction: column;
      justify-content: flex-end;
      height: 100%;
      padding-bottom: 24px;
    }}
    .cover-pill {{
      display: inline-block;
      align-self: flex-start;
      padding: 12px 26px;
      border-radius: 999px;
      background: #D96B43;
      color: #FFFFFF;
      font-size: 24px;
      font-weight: 800;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      margin-bottom: 28px;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32);
    }}
    .cover-title {{
      font-family: 'Lora', Georgia, serif;
      font-size: 86px;
      font-weight: 700;
      line-height: 1.08;
      letter-spacing: -0.025em;
      color: #FFFFFF;
      margin-bottom: 28px;
      text-shadow: 0 6px 26px rgba(0, 0, 0, 0.45);
    }}
    .cover-highlight {{
      display: block;
      margin-top: 8px;
      font-style: italic;
      font-weight: 700;
      color: #F4A982;
    }}
    .cover-rule {{
      width: 112px;
      height: 7px;
      border-radius: 999px;
      background: #D96B43;
      margin-bottom: 26px;
    }}
    .cover-subtitle {{
      font-size: 35px;
      font-weight: 600;
      line-height: 1.38;
      color: rgba(255, 255, 255, 0.94);
      max-width: 900px;
    }}

    /* BOLD CARDS (MODERN EDITORIAL OFFSET SHADOW) */
    .bold-card {{
      background: #FFFFFF;
      border: 3px solid #1F2E23;
      border-radius: 26px;
      padding: 32px 36px;
      box-shadow: 8px 8px 0 rgba(31, 46, 35, 0.16);
    }}

    /* CONTRAST (DARK CHARCOAL VS DEEP FOREST GREEN) */
    .contrast-stack {{
      display: flex;
      flex-direction: column;
      gap: 26px;
    }}
    .contrast-card {{
      border-radius: 28px;
      padding: 34px 38px;
    }}
    .card-bad {{
      background: #272522;
      border: 3px solid #3D3933;
      color: #F5EFE6;
    }}
    .card-good {{
      background: #1F3325;
      border: 3px solid #1F3325;
      border-left: 14px solid #D96B43;
      color: #FFFFFF;
      box-shadow: 0 18px 40px rgba(20, 34, 24, 0.24);
    }}
    .card-tag {{
      font-size: 24px;
      font-weight: 800;
      letter-spacing: 0.10em;
      text-transform: uppercase;
      margin-bottom: 20px;
    }}
    .tag-bad {{ color: #F2957B; }}
    .tag-good {{ color: #F4A982; }}
    .bullet-list {{
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .bullet-list li {{
      display: flex;
      align-items: flex-start;
      gap: 18px;
      font-size: 34px;
      font-weight: 600;
      line-height: 1.32;
    }}
    .mark {{
      width: 44px;
      height: 44px;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      font-weight: 800;
      flex-shrink: 0;
      margin-top: 2px;
    }}
    .mark-bad {{
      background: #D95338;
      color: #FFFFFF;
    }}
    .mark-good {{
      background: #D96B43;
      color: #FFFFFF;
    }}

    /* CONCEPT */
    .concept-title {{
      margin-bottom: 22px;
      font-size: 60px;
    }}
    .concept-photo-strip {{
      width: 100%;
      height: 190px;
      border-radius: 22px;
      overflow: hidden;
      border: 3px solid #1F2E23;
      margin-bottom: 22px;
    }}
    .concept-photo-strip img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 62%;
      display: block;
    }}
    .concept-main {{
      margin-bottom: 22px;
      padding: 32px 36px;
    }}
    .body-lg {{
      font-size: 35px;
      font-weight: 600;
      line-height: 1.40;
      color: #141412;
    }}
    .callout-dark {{
      background: #1F3325;
      border-left: 14px solid #D96B43;
      border-radius: 0 26px 26px 0;
      padding: 32px 38px;
      color: #FFFFFF;
    }}
    .callout-label {{
      font-size: 23px;
      font-weight: 800;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: #F4A982;
      margin-bottom: 12px;
    }}
    .callout-text {{
      font-family: 'Lora', Georgia, serif;
      font-style: italic;
      font-size: 36px;
      font-weight: 600;
      line-height: 1.36;
      color: #FFFFFF;
    }}

    /* STEPS */
    .steps-stack {{
      display: flex;
      flex-direction: column;
      gap: 22px;
    }}
    .step-card {{
      display: flex;
      align-items: flex-start;
      gap: 26px;
      padding: 28px 32px;
    }}
    .step-num {{
      width: 82px;
      height: 82px;
      border-radius: 22px;
      background: #1F2E23;
      color: #FFFFFF;
      font-family: 'Lora', Georgia, serif;
      font-size: 36px;
      font-weight: 700;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      border-bottom: 6px solid #D96B43;
    }}
    .step-copy h3 {{
      font-size: 37px;
      font-weight: 800;
      line-height: 1.20;
      color: #141412;
      margin-bottom: 8px;
    }}
    .step-copy p {{
      font-size: 30px;
      font-weight: 500;
      line-height: 1.36;
      color: #2B2A26;
    }}

    /* QUOTE */
    .quote-wrap {{
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      justify-content: center;
      padding: 0 8px;
    }}
    .quote-mark {{
      font-family: 'Lora', Georgia, serif;
      font-size: 150px;
      line-height: 0.7;
      color: #D96B43;
      margin-bottom: 16px;
    }}
    .quote-eyebrow {{
      font-size: 25px;
      font-weight: 800;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: #F4A982;
      margin-bottom: 24px;
    }}
    .quote-text {{
      font-family: 'Lora', Georgia, serif;
      font-size: 72px;
      font-weight: 700;
      line-height: 1.18;
      letter-spacing: -0.02em;
      color: #FFFFFF;
      margin-bottom: 34px;
    }}
    .quote-rule {{
      width: 110px;
      height: 7px;
      border-radius: 999px;
      background: #D96B43;
      margin-bottom: 28px;
    }}
    .quote-subnote {{
      font-size: 34px;
      font-weight: 600;
      line-height: 1.40;
      color: rgba(255, 255, 255, 0.92);
      max-width: 860px;
    }}

    /* CTA (BOLD DARK FOREST + BRIGHT TERRACOTTA BUTTON) */
    .cta-wrap {{
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }}
    .cta-eyebrow {{
      display: inline-block;
      padding: 10px 24px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.14);
      border: 1.5px solid rgba(255, 255, 255, 0.30);
      color: #F4A982;
      font-size: 23px;
      font-weight: 800;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      margin-bottom: 20px;
    }}
    .cta-title {{
      font-family: 'Lora', Georgia, serif;
      font-size: 62px;
      font-weight: 700;
      line-height: 1.12;
      margin-bottom: 26px;
      max-width: 900px;
      color: #FFFFFF;
    }}
    .cta-radar-card {{
      background: #FFFFFF;
      border: 4px solid #F4A982;
      border-radius: 30px;
      padding: 18px 36px;
      margin-bottom: 26px;
      box-shadow: 0 18px 44px rgba(0, 0, 0, 0.28);
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .cta-body {{
      font-size: 32px;
      font-weight: 600;
      line-height: 1.38;
      color: rgba(255, 255, 255, 0.94);
      max-width: 860px;
      margin-bottom: 30px;
    }}
    .cta-pill {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 24px 46px;
      border-radius: 999px;
      background: #D96B43;
      color: #FFFFFF;
      font-size: 30px;
      font-weight: 800;
      letter-spacing: 0.01em;
      box-shadow: 0 14px 34px rgba(0, 0, 0, 0.35);
    }}
  </style>
</head>
<body>
  <div class="canvas {bg_class}" style="{bg_style}">
    <div class="top-stripe"></div>
    <header class="slide-top">
      <div class="brand-lockup">
        <span class="brand-name">{esc(tokens['brand']['name'])}</span>
        <span class="brand-sep"></span>
        <span class="brand-pilar">{esc(carousel['pilar'])}</span>
      </div>
      <div class="slide-counter">{idx + 1:02d} / {total:02d}</div>
    </header>

    <main class="slide-main">
      {body_html}
    </main>

    <footer class="slide-footer">
      <span class="slogan">{esc(tokens['brand']['slogan'])}</span>
      <div class="footer-right">
        <div class="dots">{dots}</div>
        <span class="swipe-cue">{footer_right}</span>
      </div>
    </footer>
  </div>
</body>
</html>
"""


def main():
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    chrome_path = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    launch_kwargs = {"headless": True}
    if chrome_path:
        launch_kwargs["executable_path"] = chrome_path

    manifest = {"carruseles": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)

        for carousel in data["carruseles"]:
            cdir = OUT_DIR / carousel["id"]
            cdir.mkdir(parents=True, exist_ok=True)
            slides = carousel["slides"]
            slide_paths = []

            for i, slide in enumerate(slides):
                html_doc = build_slide_html(tokens, carousel, slide, i, len(slides))
                page.set_content(html_doc, wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                out_file = cdir / f"slide-{i + 1:02d}.png"
                page.screenshot(path=str(out_file), full_page=False)
                slide_paths.append(f"output/{carousel['id']}/slide-{i + 1:02d}.png")
                print(f"✓ {out_file.relative_to(REPO_ROOT)}")

            manifest["carruseles"].append({
                "id": carousel["id"],
                "numero": carousel["numero"],
                "pilar": carousel["pilar"],
                "titulo": carousel["titulo"],
                "captionIG": carousel["captionIG"],
                "primerComentarioIG": carousel.get("primerComentarioIG", ""),
                "pinterestTitle": carousel.get("pinterestTitle", carousel["titulo"]),
                "pinterestDesc": carousel.get("pinterestDesc", ""),
                "hashtags": carousel["hashtags"],
                "slides": slide_paths
            })

        browser.close()

    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nListo: {len(manifest['carruseles'])} carruseles generados en {OUT_DIR.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
