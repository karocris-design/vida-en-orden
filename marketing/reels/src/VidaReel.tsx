import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { DuckedMusic } from "./DuckedMusic";

export type ReelStep = {
  num: string;
  text: string;
};

export type VidaReelProps = {
  id: string;
  pilar: string;
  accent: string;
  hookTop: string;
  hookTurn: string;
  hookSub: string;
  demoImage: string;
  demoLabel: string;
  steps: ReelStep[];
  quote: string;
  ctaHeadline: string;
  ctaSub: string;
  audioFile?: string;
  hasAudio?: boolean;
  brandName: string;
  brandSlogan: string;
  brandHandle: string;
  linkLabel: string;
};

const COLORS = {
  bg: "#FAF7F2",
  surface: "#FFFFFF",
  muted: "#F2ECE1",
  text: "#232320",
  textSec: "#5C5851",
  border: "#E4DDD0",
  sage: "#4A5D4E",
};

const LogoMark: React.FC<{ color?: string; size?: number }> = ({
  color = COLORS.sage,
  size = 54,
}) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
    <circle cx="32" cy="32" r="30" fill={color} />
    <circle cx="32" cy="32" r="20.5" stroke="#FAF7F2" strokeWidth="2.4" />
    <line x1="25.5" y1="12.5" x2="25.5" y2="51.5" stroke="#FAF7F2" strokeWidth="2.1" />
    <line x1="38.5" y1="12.5" x2="38.5" y2="51.5" stroke="#FAF7F2" strokeWidth="2.1" />
    <line x1="12.5" y1="25.5" x2="51.5" y2="25.5" stroke="#FAF7F2" strokeWidth="2.1" />
    <line x1="12.5" y1="38.5" x2="51.5" y2="38.5" stroke="#FAF7F2" strokeWidth="2.1" />
  </svg>
);

/**
 * ESCENA 1 (0.0s – 2.8s · Frames 0–84):
 * Regla de métricas: titular GIGANTE al centro desde frame 0 + corte visual antes del seg 2.5
 * con contraste directo "No es X, es Y" para frenar el scroll en 0-3s.
 */
const HookScene: React.FC<{
  pilar: string;
  accent: string;
  hookTop: string;
  hookTurn: string;
  hookSub: string;
}> = ({ pilar, accent, hookTop, hookTurn, hookSub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Corte rápido a los 1.3s (frame 39) — bien antes del seg 2.5
  const isTurn = frame >= 38;
  const popTop = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });
  const popTurn = spring({
    frame: Math.max(0, frame - 38),
    fps,
    config: { damping: 12, stiffness: 190 },
  });

  const bgColor = isTurn ? accent : COLORS.bg;
  const txtColor = isTurn ? "#FAF7F2" : COLORS.text;
  const scale = isTurn
    ? interpolate(popTurn, [0, 1], [0.92, 1.02])
    : interpolate(popTop, [0, 1], [0.94, 1.03]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bgColor,
        justifyContent: "center",
        alignItems: "center",
        padding: "120px 76px",
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 110,
          padding: "12px 26px",
          borderRadius: 999,
          backgroundColor: isTurn ? "rgba(255,255,255,0.16)" : "#FFFFFF",
          border: isTurn ? "1px solid rgba(255,255,255,0.3)" : `1px solid ${COLORS.border}`,
          color: isTurn ? "#FFFFFF" : accent,
          fontSize: 26,
          fontWeight: 700,
          letterSpacing: "0.1em",
          textTransform: "uppercase",
        }}
      >
        {pilar}
      </div>

      <div
        style={{
          transform: `scale(${scale})`,
          textAlign: "center",
          maxWidth: 920,
        }}
      >
        <div
          style={{
            fontFamily: "Georgia, 'Times New Roman', serif",
            fontSize: isTurn ? 92 : 88,
            fontWeight: 700,
            lineHeight: 1.08,
            color: txtColor,
            letterSpacing: "-0.015em",
          }}
        >
          {isTurn ? hookTurn : hookTop}
        </div>

        {isTurn && (
          <div
            style={{
              marginTop: 34,
              fontSize: 36,
              lineHeight: 1.38,
              fontWeight: 500,
              color: "rgba(250, 247, 242, 0.92)",
              opacity: interpolate(frame, [42, 56], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {hookSub}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/**
 * ESCENA 2 (2.8s – 16.5s · Frames 84–495):
 * Demo real de la App / Test dentro de un marco editorial de iPhone con movimiento suave
 * + 3 tarjetas cortas sincronizadas (1 cada ~4.2s) para retener hasta el cierre.
 */
const DemoScene: React.FC<{
  accent: string;
  demoImage: string;
  demoLabel: string;
  steps: ReelStep[];
}> = ({ accent, demoImage, demoLabel, steps }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const phoneY = interpolate(enter, [0, 1], [60, 0]);
  const imgPan = interpolate(frame, [0, 410], [0, -70], { extrapolateRight: "clamp" });

  // Qué paso está activo en cada tramo de ~135 frames (4.5s)
  const activeIdx = Math.min(steps.length - 1, Math.floor(frame / 135));
  const stepLocalFrame = frame - activeIdx * 135;
  const cardPop = spring({
    frame: stepLocalFrame,
    fps,
    config: { damping: 15, stiffness: 150 },
  });
  const activeStep = steps[activeIdx];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.bg,
        padding: "110px 64px 120px",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "space-between",
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      {/* Encabezado sutil */}
      <div style={{ textAlign: "center" }}>
        <div
          style={{
            display: "inline-block",
            padding: "10px 24px",
            borderRadius: 999,
            backgroundColor: "#FFFFFF",
            border: `2px solid ${accent}`,
            color: accent,
            fontSize: 26,
            fontWeight: 700,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
          }}
        >
          {demoLabel}
        </div>
      </div>

      {/* Mockup editorial de iPhone con pantalla REAL de la App */}
      <div
        style={{
          transform: `translateY(${phoneY}px)`,
          width: 590,
          height: 1120,
          borderRadius: 58,
          backgroundColor: "#1F1F1C",
          padding: 16,
          boxShadow: "0 32px 80px rgba(35, 35, 32, 0.22)",
          position: "relative",
        }}
      >
        <div
          style={{
            position: "absolute",
            top: 28,
            left: "50%",
            transform: "translateX(-50%)",
            width: 148,
            height: 30,
            borderRadius: 20,
            backgroundColor: "#141412",
            zIndex: 10,
          }}
        />
        <div
          style={{
            width: "100%",
            height: "100%",
            borderRadius: 44,
            overflow: "hidden",
            backgroundColor: COLORS.bg,
            display: "flex",
            flexDirection: "column",
          }}
        >
          <div style={{ height: 50, flexShrink: 0, backgroundColor: COLORS.bg }} />
          <div style={{ flex: 1, overflow: "hidden" }}>
            <Img
              src={staticFile(demoImage)}
              style={{
                width: "100%",
                height: "auto",
                transform: `translateY(${imgPan}px)`,
              }}
            />
          </div>
        </div>
      </div>

      {/* Tarjeta flotante sincronizada con los 3 pasos concretos */}
      <div
        style={{
          width: "100%",
          maxWidth: 920,
          backgroundColor: "#FFFFFF",
          borderRadius: 28,
          border: `1.5px solid ${COLORS.border}`,
          borderLeft: `12px solid ${accent}`,
          padding: "28px 34px",
          boxShadow: "0 18px 42px rgba(35, 35, 32, 0.08)",
          display: "flex",
          alignItems: "center",
          gap: 24,
          transform: `translateY(${interpolate(cardPop, [0, 1], [24, 0])}px)`,
          opacity: interpolate(cardPop, [0, 1], [0.2, 1]),
        }}
      >
        <div
          style={{
            width: 72,
            height: 72,
            borderRadius: 20,
            backgroundColor: accent,
            color: "#FFFFFF",
            fontFamily: "Georgia, serif",
            fontSize: 34,
            fontWeight: 700,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          {activeStep.num}
        </div>
        <div
          style={{
            fontSize: 35,
            fontWeight: 600,
            lineHeight: 1.28,
            color: COLORS.text,
          }}
        >
          {activeStep.text}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * ESCENA 3 (16.5s – 22.0s · Frames 495–660):
 * Frase editorial + CTA directo sin "comenta PALABRA" (guardado + enlace en el perfil).
 */
const CtaScene: React.FC<{
  accent: string;
  quote: string;
  ctaHeadline: string;
  ctaSub: string;
  brandName: string;
  brandSlogan: string;
  brandHandle: string;
  linkLabel: string;
}> = ({ accent, quote, ctaHeadline, ctaSub, brandName, brandSlogan, brandHandle, linkLabel }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.bg,
        padding: "130px 76px",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "space-between",
        textAlign: "center",
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
        <LogoMark color={accent} size={78} />
        <div
          style={{
            fontSize: 28,
            fontWeight: 700,
            letterSpacing: "0.2em",
            color: COLORS.text,
          }}
        >
          {brandName}
        </div>
        <div
          style={{
            fontFamily: "Georgia, serif",
            fontStyle: "italic",
            fontSize: 30,
            color: accent,
          }}
        >
          {brandSlogan}
        </div>
      </div>

      <div
        style={{
          transform: `scale(${interpolate(pop, [0, 1], [0.94, 1])})`,
          backgroundColor: "#FFFFFF",
          border: `2px solid ${COLORS.border}`,
          borderTop: `10px solid ${accent}`,
          borderRadius: 34,
          padding: "54px 48px",
          width: "100%",
          boxShadow: "0 20px 50px rgba(35, 35, 32, 0.08)",
        }}
      >
        <p
          style={{
            fontFamily: "Georgia, serif",
            fontStyle: "italic",
            fontSize: 40,
            lineHeight: 1.35,
            color: COLORS.textSec,
            margin: "0 0 38px",
          }}
        >
          “{quote}”
        </p>

        <div
          style={{
            fontFamily: "Georgia, serif",
            fontSize: 56,
            fontWeight: 700,
            lineHeight: 1.12,
            color: COLORS.text,
            marginBottom: 22,
          }}
        >
          {ctaHeadline}
        </div>

        <div
          style={{
            display: "inline-block",
            backgroundColor: accent,
            color: "#FFFFFF",
            padding: "20px 38px",
            borderRadius: 999,
            fontSize: 30,
            fontWeight: 700,
            marginTop: 8,
          }}
        >
          {ctaSub}
        </div>
      </div>

      <div
        style={{
          fontSize: 28,
          fontWeight: 600,
          color: COLORS.textSec,
          backgroundColor: COLORS.muted,
          padding: "16px 32px",
          borderRadius: 999,
        }}
      >
        📌 Guárdalo · {brandHandle} · {linkLabel.replace("Enlace en el perfil · ", "")}
      </div>
    </AbsoluteFill>
  );
};

export const VidaReel: React.FC<VidaReelProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progressPct = Math.min(100, (frame / durationInFrames) * 100);
  const ctaDuration = Math.max(165, durationInFrames - 495);

  // Pasos de DemoScene inician en frame 84 cada 135 frames (paso 1 entra suave en frame 90 tras el whoosh)
  const stepPopFrames = props.steps.map((_, i) => (i === 0 ? 90 : 84 + i * 135));

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.bg }}>
      {/* Música de fondo con auto-ducking estilo Edits (baja al hablar, sube en pausas y cierre) */}
      <DuckedMusic reelId={props.id} hasAudio={props.hasAudio} />

      {/* Locución principal (volumen 100%) */}
      {props.hasAudio && props.audioFile ? (
        <Audio src={staticFile(props.audioFile)} volume={1} />
      ) : null}

      {/* SFX sutiles locales (.wav, 20–24% volumen para nunca tapar la voz) */}
      <Sequence from={0} durationInFrames={15}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.24} />
      </Sequence>
      <Sequence from={38} durationInFrames={14}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.2} />
      </Sequence>
      <Sequence from={84} durationInFrames={14}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      {stepPopFrames.map((popFrame, idx) => (
        <Sequence key={`pop-${idx}`} from={popFrame} durationInFrames={10}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.22} />
        </Sequence>
      ))}
      <Sequence from={495} durationInFrames={10}>
        <Audio src={staticFile("sfx/pop.wav")} volume={0.2} />
      </Sequence>

      <Sequence from={0} durationInFrames={84}>
        <HookScene
          pilar={props.pilar}
          accent={props.accent}
          hookTop={props.hookTop}
          hookTurn={props.hookTurn}
          hookSub={props.hookSub}
        />
      </Sequence>

      <Sequence from={84} durationInFrames={411}>
        <DemoScene
          accent={props.accent}
          demoImage={props.demoImage}
          demoLabel={props.demoLabel}
          steps={props.steps}
        />
      </Sequence>

      <Sequence from={495} durationInFrames={ctaDuration}>
        <CtaScene
          accent={props.accent}
          quote={props.quote}
          ctaHeadline={props.ctaHeadline}
          ctaSub={props.ctaSub}
          brandName={props.brandName}
          brandSlogan={props.brandSlogan}
          brandHandle={props.brandHandle}
          linkLabel={props.linkLabel}
        />
      </Sequence>

      {/* Barra superior minimalista de progreso */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 10,
          backgroundColor: "rgba(35,35,32,0.08)",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            backgroundColor: props.accent,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
