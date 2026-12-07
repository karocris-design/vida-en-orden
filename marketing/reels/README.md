# Motor Local de Reels *Faceless* — VIDA EN ORDEN (Remotion 4)

Genera Reels verticales (`1080×1920`, 30 fps, 22 segundos) **100% en tu Mac, a costo $0 y sin gastar créditos de IA ni APIs externas**.

## Reglas de métricas integradas automáticamente
- **Duración ganadora:** 22 segundos (`660` frames a 30 fps), dentro del rango probado de 20–24 s.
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
*(Remotion descarga su propio motor de render/FFmpeg local al hacer `npm install`.)*

### 2. Ver y ajustar los Reels en vivo (Remotion Studio)
```bash
cd marketing/reels
npm run studio
```
Se abre en tu navegador (`http://localhost:3000`) con los 4 Reels del Lote 1 listos para previsualizar cuadro por cuadro.

### 3. Exportar los 4 MP4 listos para Instagram Reels, TikTok y YouTube Shorts
```bash
cd marketing/reels
npm run render:all
```
Los videos finales se guardan localmente en `marketing/reels/out/` (carpeta ignorada por Git para no subir archivos pesados):
- `01-pendientes-test.mp4` — *"No te falta disciplina. Traes 25 pendientes abiertos."* (Test V.I.D.A.)
- `02-fugas-dinero.mp4` — *"No es tu sueldo. Son \$2,600 al mes en fugas."* (Regla 3–2–1)
- `03-descarga-mental.mp4` — *"No necesitas otra agenda. Vacía tu cabeza en 3 min."* (Descarga mental)
- `04-dia-base-miercoles.mp4` — *"Tu rutina no falla por flojera. Falla cada miércoles."* (Día Base + Plan B 60 s)

Para renderizar solo uno:
```bash
npm run render:01   # o render:02, render:03, render:04
```

### 4. Si actualizas la Webapp y quieres refrescar las pantallas de demo
```bash
cd marketing/reels
npm run capture
```
*(Requiere `playwright` en Python: `python3 -m pip install playwright && python3 -m playwright install chromium`.)*

---

## Cómo editar textos o crear el Lote 2 (sin tocar código)
Abre `marketing/reels/src/reels.json`. Cada Reel es un bloque con:
- `hookTop`, `hookTurn`, `hookSub`: gancho inicial desde 0.0 s y corte de contraste antes de los 2.5 s.
- `demoImage` y `demoLabel`: captura real dentro de `public/demos/`.
- `steps`: las 3 tarjetas rápidas del sistema.
- `quote`, `ctaHeadline` y `ctaSub`: cierre y llamado a guardar/abrir el link.
- `caption` y `primerComentario`: texto listo para pegar al subir el video + música suave en tendencia dentro de Instagram/TikTok.

---

## Motor local de Carruseles (también $0 / 0 créditos)
Desde la raíz del proyecto:
```bash
python3 marketing/carruseles/generar.py
```
Genera todas las láminas PNG (`1080×1350`) y actualiza el catálogo móvil en `marketing/carruseles/output/`.
