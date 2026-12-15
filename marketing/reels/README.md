# Motor Local de Reels *Faceless* CON VOZ — VIDA EN ORDEN (Remotion 4 + Gemini TTS)

Genera Reels verticales (`1080×1920`, 30 fps, ~22 segundos) **con locución en voz natural estilo EducArte, 100% en tu Mac y a costo $0**.

## Reglas permanentes (OBLIGATORIAS para todos los lotes)
- **Voz obligatoria en todos los Reels (nunca mudos):** locución en español natural, cálida, cercana y ágil estilo **EducArte** (Gemini TTS capa gratuita, voz `Orus` o tu `.gemini_voice_id`, con recorte automático de silencios muertos >260 ms → 130 ms).
- **3 efectos de sonido locales (SFX en `.wav` nativo, 0 ffmpeg extra, 0 licencias):** generados en local (`npm run sfx` → `public/sfx/`): impacto suave en `0.0 s` (`impact.wav`, 24%), *whoosh* limpio en el corte de `1.3 s` y entrada de la App `2.8 s` (`whoosh.wav`, 20–22%) y *pop* discreto en cada paso/tarjeta (`pop.wav`, 20–22%) para dar ritmo sin tapar jamás la voz.
- **Duración ganadora:** ~22 segundos (rango probado de 20–24 s; se ajusta automáticamente si la voz dura unas décimas más para no cortar ninguna palabra).
- **Gancho visual inmediato (0.0 s):** título gigante centrado desde el primer fotograma + corte de contraste antes de los 2.5 s (`frame 38`) con la fórmula *"No es X, es Y"*.
- **Demo real en pantalla:** muestra capturas reales de tu Test V.I.D.A. y App de 30 Días dentro de un marco de celular con movimiento suave.
- **CTA sin fricción:** sin pedir *"comenta palabra"* (evita el bloqueo de cuentas pequeñas); cierra invitando a guardar/compartir + enlace en perfil + primer comentario fijado.

---

## Cómo usarlo en tu Mac (paso a paso, costo $0)

### 1. Bajar los últimos cambios e instalar (solo la primera vez)
```bash
cd ~/Documents/vida-en-orden   # o la carpeta donde tienes clonado el repo
git pull origin main
cd marketing/reels
npm install
```
*(El generador de voz detecta automáticamente tu `GEMINI_API_KEY` y `.gemini_voice_id` desde `educ-arte-studio` o `Fabrica-Valor-Motivacion`. Si no los encuentra, copia tu `.env` dentro de `marketing/reels/.env`.)*

### 2. Generar las voces estilo EducArte (opcional: `render:all` ya lo hace solo)
```bash
cd marketing/reels
npm run voice          # genera solo los .wav faltantes (4 peticiones gratis, pausa 22s c/u)
npm run voice:test     # prueba rápida de 6s para escuchar la voz antes de generar el lote
npm run voice:force    # regenera todas las voces si cambiaste algún texto
```
Los audios `.wav` se guardan en `marketing/reels/public/audio/` y sus duraciones exactas se sincronizan en `src/voice-timings.json`.

### 3. Ver y ajustar los Reels con voz en vivo (Remotion Studio)
```bash
cd marketing/reels
npm run studio
```
Se abre en tu navegador (`http://localhost:3000`) con los 4 Reels del Lote 1 listos para previsualizar con audio cuadro por cuadro.

### 4. Exportar los 4 MP4 CON VOZ listos para Instagram Reels, TikTok y YouTube Shorts
```bash
cd marketing/reels
npm run render:all
```
Si falta algún audio `.wav`, `render:all` **genera las voces automáticamente primero** y luego exporta los videos finales en `marketing/reels/out/`:
- `01-pendientes-test.mp4` — *"No te falta disciplina. Traes 25 pendientes abiertos."* (Test V.I.D.A.)
- `02-fugas-dinero.mp4` — *"No es tu sueldo. Son \$2,600 al mes en fugas."* (Regla 3–2–1)
- `03-descarga-mental.mp4` — *"No necesitas otra agenda. Vacía tu cabeza en 3 min."* (Descarga mental)
- `04-dia-base-miercoles.mp4` — *"Tu rutina no falla por flojera. Falla cada miércoles."* (Día Base + Plan B 60 s)

Para renderizar solo uno (también genera su voz si falta):
```bash
npm run render:01   # o render:02, render:03, render:04
```

### 5. Si actualizas la Webapp y quieres refrescar las pantallas de demo
```bash
cd marketing/reels
npm run capture
```
*(Requiere `playwright` en Python: `python3 -m pip install playwright && python3 -m playwright install chromium`.)*

---

## Cómo editar textos o crear el Lote 2 (sin tocar código)
Abre `marketing/reels/src/reels.json`. Cada Reel es un bloque con:
- `voiceScript` y `audioFile`: **obligatorios** — guion hablado de ~53–56 palabras (~20 s) y ruta del `.wav` en `public/audio/`.
- `hookTop`, `hookTurn`, `hookSub`: gancho inicial desde 0.0 s y corte de contraste antes de los 2.5 s.
- `demoImage` y `demoLabel`: captura real dentro de `public/demos/`.
- `steps`: las 3 tarjetas rápidas del sistema.
- `quote`, `ctaHeadline` y `ctaSub`: cierre y llamado a guardar/abrir el link.
- `caption` y `primerComentario`: texto listo para pegar al subir el video + música suave de fondo en tendencia (a volumen bajo, ~10–15%, para no tapar la voz) + compartir en Historias ese mismo día.

---

## Motor local de Carruseles (también $0 / 0 créditos)
Desde la raíz del proyecto:
```bash
python3 marketing/carruseles/generar.py
```
Genera todas las láminas PNG (`1080×1350`) y actualiza el catálogo móvil en `marketing/carruseles/output/`.
