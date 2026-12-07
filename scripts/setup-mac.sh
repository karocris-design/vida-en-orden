#!/usr/bin/env bash
set -euo pipefail

echo "=========================================="
echo "  VIDA EN ORDEN — Setup local para macOS"
echo "=========================================="

# 1. Verificar Homebrew
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew no está instalado. Instálalo primero desde https://brew.sh"
  exit 1
fi

# 2. Dependencias base para Webapp + Máquina de Carruseles/Reels
echo "→ Verificando Node.js, FFmpeg y Poppler..."
command -v node >/dev/null 2>&1 || brew install node
command -v ffmpeg >/dev/null 2>&1 || brew install ffmpeg
command -v pdftotext >/dev/null 2>&1 || brew install poppler

# 3. Instalar dependencias locales de Reels (Remotion) y Carruseles (Playwright)
if [ -f "marketing/reels/package.json" ]; then
  echo "→ Instalando motor local de Reels (Remotion)..."
  (cd marketing/reels && npm install)
fi

if command -v python3 >/dev/null 2>&1; then
  if ! python3 -c "import playwright" >/dev/null 2>&1; then
    echo "→ Instalando Playwright para Carruseles y capturas locales..."
    python3 -m pip install --user playwright || true
    python3 -m playwright install chromium || true
  fi
fi

echo ""
echo "Listo (100% local, costo $0 / 0 créditos). Comandos principales:"
echo "  1. Ver / ajustar Reels en Remotion Studio:  cd marketing/reels && npm run studio"
echo "  2. Renderizar los 4 Reels MP4 en tu Mac:    cd marketing/reels && npm run render:all"
echo "  3. Regenerar Carruseles PNG:                python3 marketing/carruseles/generar.py"
echo "  4. Abrir Webapp local:                      npx serve -l 4173 ."

