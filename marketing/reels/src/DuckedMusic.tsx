import React from "react";
import { Audio, interpolate, staticFile, useVideoConfig } from "remotion";
import rawDucking from "./voice-ducking.json";

const duckingMap = rawDucking as Record<string, number[]>;

/**
 * Música de fondo con Auto-Ducking estilo Instagram Edits:
 * - Baja automáticamente a ~10% cuando detecta voz hablada (curva real por 0.1s en voice-ducking.json).
 * - Sube suavemente a ~27% en las pausas y al cierre cuando termina la locución.
 * - Incluye fade-in inicial (0.4s) y fade-out limpio al final (0.9s).
 */
export const DuckedMusic: React.FC<{
  reelId: string;
  hasAudio?: boolean;
}> = ({ reelId, hasAudio }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const curve = duckingMap[reelId];

  const volumeFn = (f: number) => {
    const t = f / fps;
    let baseVol = 0.24;

    if (curve && curve.length > 1) {
      const idxFloat = t * 10; // 10 muestras por segundo (0.1s)
      const i0 = Math.floor(idxFloat);
      if (i0 >= curve.length - 1) {
        // Después de que termina la locución, la música sube suave para el cierre
        baseVol = 0.27;
      } else {
        const i1 = i0 + 1;
        const frac = idxFloat - i0;
        baseVol = curve[i0] * (1 - frac) + curve[i1] * frac;
      }
    } else if (hasAudio) {
      // Respaldo inteligente si aún no se ha corrido analyze-ducking.mjs:
      // entra en 0.24, baja suave a 0.11 durante la locución y sube a 0.26 en el cierre
      const outroStart = Math.max(30, durationInFrames - Math.round(fps * 2.2));
      if (f < 15) {
        baseVol = interpolate(f, [0, 15], [0.24, 0.11], { extrapolateRight: "clamp" });
      } else if (f > outroStart) {
        baseVol = interpolate(f, [outroStart, outroStart + 18], [0.11, 0.26], { extrapolateRight: "clamp" });
      } else {
        baseVol = 0.11;
      }
    }

    // Fade-in al inicio y fade-out suave al final
    const fadeIn = interpolate(f, [0, 12], [0, 1], { extrapolateRight: "clamp" });
    const fadeOut = interpolate(f, [durationInFrames - 28, durationInFrames], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

    return Math.max(0, baseVol * fadeIn * fadeOut);
  };

  return <Audio src={staticFile("music/bg-calma.wav")} loop volume={volumeFn} />;
};
