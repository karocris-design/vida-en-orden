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

export type MasterDemoSlide = {
  image: string;
  tag: string;
  title: string;
  sub: string;
};

export type MasterReelProps = {
  id: string;
  pilar: string;
  accent: string;
  hookTop: string;
  hookTurn: string;
  hookSub: string;
  notItems: string[];
  demos: MasterDemoSlide[];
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

const C = {
  bg: "#F7F6F2",
  surface: "#FFFFFF",
  ink: "#0E110F",
  inkSec: "#262B28",
  forest: "#1E3A2A",
  forestDark: "#13251B",
  terra: "#C44D28",
  terraSoft: "#FCECE6",
  border: "#D9D5CB",
};

const MasterHookScene: React.FC<{
  pilar: string;
  hookTop: string;
  hookTurn: string;
  hookSub: string;
}> = ({ pilar, hookTop, hookTurn, hookSub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isTurn = frame >= 55;
  const popTop = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  const popTurn = spring({
    frame: Math.max(0, frame - 55),
    fps,
    config: { damping: 13, stiffness: 185 },
  });

  const bg = isTurn ? C.forestDark : C.bg;
  const fg = isTurn ? "#FFFFFF" : C.ink;
  const scale = isTurn
    ? interpolate(popTurn, [0, 1], [0.92, 1.02])
    : interpolate(popTop, [0, 1], [0.94, 1.02]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        justifyContent: "center",
        alignItems: "center",
        padding: "120px 72px",
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 112,
          padding: "12px 28px",
          borderRadius: 999,
          backgroundColor: isTurn ? "rgba(255,255,255,0.14)" : C.terraSoft,
          color: isTurn ? "#F6DF7B" : "#9A3314",
          fontSize: 24,
          fontWeight: 800,
          letterSpacing: "0.1em",
          textTransform: "uppercase",
        }}
      >
        {pilar}
      </div>

      <div style={{ transform: `scale(${scale})`, textAlign: "center", maxWidth: 930 }}>
        <div
          style={{
            fontSize: isTurn ? 84 : 80,
            fontWeight: 800,
            lineHeight: 1.08,
            letterSpacing: "-0.028em",
            color: fg,
          }}
        >
          {isTurn ? hookTurn : hookTop}
        </div>
        {isTurn && (
          <div
            style={{
              marginTop: 36,
              fontSize: 36,
              fontWeight: 600,
              lineHeight: 1.35,
              color: "#D8E7DE",
              opacity: interpolate(frame, [60, 74], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {hookSub}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

const MasterNotScene: React.FC<{ notItems: string[] }> = ({ notItems }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.bg,
        padding: "140px 68px 130px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        gap: 34,
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <div
        style={{
          display: "inline-block",
          alignSelf: "flex-start",
          padding: "10px 24px",
          borderRadius: 999,
          backgroundColor: C.terraSoft,
          color: "#9A3314",
          fontSize: 24,
          fontWeight: 800,
          letterSpacing: "0.08em",
          textTransform: "uppercase",
        }}
      >
        Primero · Cero promesas mágicas
      </div>

      <div
        style={{
          fontSize: 70,
          fontWeight: 800,
          lineHeight: 1.08,
          letterSpacing: "-0.025em",
          color: C.ink,
        }}
      >
        Qué <span style={{ color: C.terra }}>NO es</span> VIDA EN ORDEN:
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 24, marginTop: 10 }}>
        {notItems.map((item, idx) => {
          const startF = idx * 95 + 15;
          const pop = spring({
            frame: Math.max(0, frame - startF),
            fps,
            config: { damping: 14, stiffness: 155 },
          });
          const visible = frame >= startF;
          return (
            <div
              key={idx}
              style={{
                backgroundColor: C.surface,
                border: `2px solid ${C.border}`,
                borderLeft: `12px solid ${C.terra}`,
                borderRadius: 26,
                padding: "30px 34px",
                display: "flex",
                alignItems: "center",
                gap: 24,
                opacity: visible ? interpolate(pop, [0, 1], [0, 1]) : 0.14,
                transform: `translateY(${visible ? interpolate(pop, [0, 1], [28, 0]) : 16}px)`,
                boxShadow: "0 14px 36px rgba(14,17,15,0.07)",
              }}
            >
              <div
                style={{
                  width: 64,
                  height: 64,
                  borderRadius: 18,
                  backgroundColor: C.terra,
                  color: "#FFFFFF",
                  fontSize: 34,
                  fontWeight: 800,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                ✕
              </div>
              <div
                style={{
                  fontSize: 36,
                  fontWeight: 700,
                  lineHeight: 1.25,
                  color: C.ink,
                }}
              >
                {item}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const MasterDemoScene: React.FC<{ demos: MasterDemoSlide[] }> = ({ demos }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // 870 frames divididos en 4 pantallas (~217 frames = 7.2s cada una)
  const perSlide = 215;
  const activeIdx = Math.min(demos.length - 1, Math.floor(frame / perSlide));
  const localFrame = frame - activeIdx * perSlide;
  const pop = spring({ frame: localFrame, fps, config: { damping: 15, stiffness: 145 } });
  const imgPan = interpolate(localFrame, [0, perSlide], [0, -75], { extrapolateRight: "clamp" });
  const active = demos[activeIdx];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.bg,
        padding: "96px 56px 104px",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "space-between",
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <div style={{ textAlign: "center" }}>
        <div
          style={{
            display: "inline-block",
            padding: "10px 26px",
            borderRadius: 999,
            backgroundColor: C.forest,
            color: "#FFFFFF",
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
          }}
        >
          {active.tag} · {activeIdx + 1} / {demos.length}
        </div>
      </div>

      {/* Marco de iPhone con pantalla REAL de la App */}
      <div
        style={{
          width: 600,
          height: 1120,
          borderRadius: 58,
          backgroundColor: "#141614",
          padding: 16,
          boxShadow: "0 32px 80px rgba(14, 17, 15, 0.24)",
          position: "relative",
          transform: `scale(${interpolate(pop, [0, 1], [0.96, 1])})`,
        }}
      >
        <div
          style={{
            position: "absolute",
            top: 28,
            left: "50%",
            transform: "translateX(-50%)",
            width: 148,
            height: 28,
            borderRadius: 20,
            backgroundColor: "#0A0C0A",
            zIndex: 10,
          }}
        />
        <div
          style={{
            width: "100%",
            height: "100%",
            borderRadius: 44,
            overflow: "hidden",
            backgroundColor: C.bg,
            display: "flex",
            flexDirection: "column",
          }}
        >
          <div style={{ height: 48, flexShrink: 0, backgroundColor: C.bg }} />
          <div style={{ flex: 1, overflow: "hidden" }}>
            <Img
              src={staticFile(active.image)}
              style={{
                width: "100%",
                height: "auto",
                transform: `translateY(${imgPan}px)`,
              }}
            />
          </div>
        </div>
      </div>

      {/* Tarjeta inferior de explicación */}
      <div
        style={{
          width: "100%",
          maxWidth: 940,
          backgroundColor: C.surface,
          border: `2px solid ${C.border}`,
          borderLeft: `12px solid ${C.forest}`,
          borderRadius: 28,
          padding: "28px 34px",
          boxShadow: "0 18px 42px rgba(14, 17, 15, 0.08)",
          transform: `translateY(${interpolate(pop, [0, 1], [20, 0])}px)`,
          opacity: interpolate(pop, [0, 1], [0.2, 1]),
        }}
      >
        <div style={{ fontSize: 38, fontWeight: 800, color: C.ink, marginBottom: 8 }}>
          {active.title}
        </div>
        <div style={{ fontSize: 30, fontWeight: 600, lineHeight: 1.3, color: C.inkSec }}>
          {active.sub}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const MasterCtaScene: React.FC<{
  quote: string;
  ctaHeadline: string;
  ctaSub: string;
  brandName: string;
  brandSlogan: string;
  brandHandle: string;
}> = ({ quote, ctaHeadline, ctaSub, brandName, brandSlogan, brandHandle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 145 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.forestDark,
        padding: "115px 68px",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "space-between",
        textAlign: "center",
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        color: "#FFFFFF",
      }}
    >
      <div>
        <div style={{ fontSize: 28, fontWeight: 800, letterSpacing: "0.22em", color: "#A8CBB6" }}>
          {brandName}
        </div>
        <div
          style={{
            marginTop: 8,
            fontFamily: "Georgia, serif",
            fontStyle: "italic",
            fontSize: 32,
            color: "#F6DF7B",
          }}
        >
          {brandSlogan}
        </div>
      </div>

      <div
        style={{
          width: "100%",
          backgroundColor: "#FFFFFF",
          color: C.ink,
          borderRadius: 36,
          padding: "48px 42px",
          borderTop: `12px solid ${C.terra}`,
          transform: `scale(${interpolate(pop, [0, 1], [0.94, 1])})`,
          boxShadow: "0 26px 70px rgba(0,0,0,0.35)",
        }}
      >
        <p
          style={{
            fontFamily: "Georgia, serif",
            fontStyle: "italic",
            fontSize: 34,
            lineHeight: 1.32,
            color: C.inkSec,
            margin: "0 0 28px",
          }}
        >
          “{quote}”
        </p>

        <div
          style={{
            fontSize: 50,
            fontWeight: 800,
            lineHeight: 1.12,
            letterSpacing: "-0.02em",
            color: C.ink,
            marginBottom: 26,
          }}
        >
          {ctaHeadline}
        </div>

        {/* Dos pastillas de precio ultra claras */}
        <div style={{ display: "flex", gap: 16, justifyContent: "center", marginBottom: 26 }}>
          <div
            style={{
              flex: 1,
              backgroundColor: C.bg,
              border: `2px solid ${C.border}`,
              borderRadius: 22,
              padding: "20px 18px",
            }}
          >
            <div style={{ fontSize: 22, fontWeight: 800, color: C.inkSec }}>ESENCIAL</div>
            <div style={{ fontSize: 52, fontWeight: 800, color: C.ink }}>$99</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: C.forest }}>MXN · pago único</div>
          </div>
          <div
            style={{
              flex: 1,
              backgroundColor: C.forestDark,
              border: `2px solid ${C.forest}`,
              borderRadius: 22,
              padding: "20px 18px",
              color: "#FFFFFF",
            }}
          >
            <div style={{ fontSize: 22, fontWeight: 800, color: "#F6DF7B" }}>★ COMPLETO</div>
            <div style={{ fontSize: 52, fontWeight: 800, color: "#FFFFFF" }}>$199</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: "#C8DEC9" }}>App 30d + PDF + Bonos</div>
          </div>
        </div>

        <div
          style={{
            display: "inline-block",
            backgroundColor: C.terra,
            color: "#FFFFFF",
            padding: "20px 38px",
            borderRadius: 999,
            fontSize: 30,
            fontWeight: 800,
          }}
        >
          {ctaSub}
        </div>
      </div>

      <div
        style={{
          fontSize: 26,
          fontWeight: 700,
          color: "#E3EFE8",
          backgroundColor: "rgba(255,255,255,0.12)",
          padding: "16px 32px",
          borderRadius: 999,
        }}
      >
        ✓ Día 1 gratis sin cuenta · ✓ Garantía 7 días Hotmart · {brandHandle}
      </div>
    </AbsoluteFill>
  );
};

export const MasterReel: React.FC<MasterReelProps> = (props) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progressPct = Math.min(100, (frame / durationInFrames) * 100);
  const ctaDuration = Math.max(420, durationInFrames - 1320);

  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {/* Música de fondo con auto-ducking estilo Edits */}
      <DuckedMusic reelId={props.id} hasAudio={props.hasAudio} />

      {/* Locución principal (100% volumen) */}
      {props.hasAudio && props.audioFile ? (
        <Audio src={staticFile(props.audioFile)} volume={1} />
      ) : null}

      {/* 3 SFX locales (.wav, 20-24% volumen) */}
      <Sequence from={0} durationInFrames={15}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.24} />
      </Sequence>
      <Sequence from={55} durationInFrames={14}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.2} />
      </Sequence>
      <Sequence from={150} durationInFrames={14}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.2} />
      </Sequence>
      {[165, 260, 355].map((f, i) => (
        <Sequence key={`not-pop-${i}`} from={f} durationInFrames={10}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.2} />
        </Sequence>
      ))}
      <Sequence from={450} durationInFrames={14}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      {[465, 665, 880, 1095].map((f, i) => (
        <Sequence key={`demo-pop-${i}`} from={f} durationInFrames={10}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.21} />
        </Sequence>
      ))}
      <Sequence from={1320} durationInFrames={14}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      <Sequence from={1335} durationInFrames={10}>
        <Audio src={staticFile("sfx/pop.wav")} volume={0.2} />
      </Sequence>

      <Sequence from={0} durationInFrames={150}>
        <MasterHookScene
          pilar={props.pilar}
          hookTop={props.hookTop}
          hookTurn={props.hookTurn}
          hookSub={props.hookSub}
        />
      </Sequence>

      <Sequence from={150} durationInFrames={300}>
        <MasterNotScene notItems={props.notItems} />
      </Sequence>

      <Sequence from={450} durationInFrames={870}>
        <MasterDemoScene demos={props.demos} />
      </Sequence>

      <Sequence from={1320} durationInFrames={ctaDuration}>
        <MasterCtaScene
          quote={props.quote}
          ctaHeadline={props.ctaHeadline}
          ctaSub={props.ctaSub}
          brandName={props.brandName}
          brandSlogan={props.brandSlogan}
          brandHandle={props.brandHandle}
        />
      </Sequence>

      {/* Barra superior de progreso */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 10,
          backgroundColor: "rgba(14,17,15,0.1)",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            backgroundColor: C.terra,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
