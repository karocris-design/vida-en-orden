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

export type AuthorityCardItem = {
  label: string;
  detail: string;
  badge: string;
  highlight?: boolean;
};

export type AuthorityReelProps = {
  id: string;
  mode: "authority" | "challenge";
  formatTag: string;
  heroImage: string;
  secondaryImage: string;
  hookTop: string;
  hookHighlight: string;
  hookSub: string;
  sectionTitle: string;
  cards: AuthorityCardItem[];
  revealPunchline: string;
  demoImage: string;
  demoLabel: string;
  bridgeTitle: string;
  bridgeSub: string;
  ctaHeadline: string;
  ctaSub: string;
  ctaButton: string;
  audioFile?: string;
  hasAudio?: boolean;
  brandName: string;
  brandHandle: string;
  linkLabel: string;
};

const C = {
  forestDark: "#0E1C14",
  forest: "#1E3A2A",
  cream: "#F6F0E4",
  surface: "#FFFFFF",
  ink: "#0E110F",
  inkSec: "#262B28",
  terra: "#C44D28",
  terraBright: "#E65C32",
  terraSoft: "#FCECE6",
  marker: "#F6D55C",
  sageSoft: "#E6EFE9",
};

const AuthorityHookScene: React.FC<{
  formatTag: string;
  heroImage: string;
  hookTop: string;
  hookHighlight: string;
  hookSub: string;
}> = ({ formatTag, heroImage, hookTop, hookHighlight, hookSub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Sharp contrast cut at 1.3s (frame 39) to kill 0-3s drop-off
  const isPostCut = frame >= 39;
  const imgScale = isPostCut
    ? interpolate(frame, [39, 84], [1.14, 1.2], { extrapolateRight: "clamp" })
    : interpolate(frame, [0, 39], [1.04, 1.1], { extrapolateRight: "clamp" });

  const pop1 = spring({ frame, fps, config: { damping: 13, stiffness: 170 } });
  const pop2 = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: { damping: 13, stiffness: 160 },
  });

  return (
    <AbsoluteFill style={{ backgroundColor: C.forestDark }}>
      <Img
        src={staticFile(heroImage)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
          objectPosition: "center 62%",
          transform: `scale(${imgScale})`,
        }}
      />

      {/* Deep high-contrast vignette so giant typography pops on mobile feeds */}
      <AbsoluteFill
        style={{
          background: isPostCut
            ? "linear-gradient(180deg, rgba(14,28,20,0.88) 0%, rgba(14,28,20,0.52) 45%, rgba(14,28,20,0.92) 100%)"
            : "linear-gradient(180deg, rgba(14,28,20,0.92) 0%, rgba(14,28,20,0.68) 42%, rgba(14,28,20,0.88) 100%)",
        }}
      />

      <AbsoluteFill
        style={{
          padding: "108px 60px 110px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div
            style={{
              backgroundColor: C.terraBright,
              color: "#FFFFFF",
              fontSize: 25,
              fontWeight: 800,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              padding: "12px 24px",
              borderRadius: 999,
              opacity: pop1,
            }}
          >
            {formatTag}
          </div>
          <div
            style={{
              color: "rgba(255,255,255,0.9)",
              fontSize: 25,
              fontWeight: 800,
            }}
          >
            @vida.orden
          </div>
        </div>

        {/* Center GIANT bold typography — 100% readable in thumbnail */}
        <div style={{ textAlign: "center" }}>
          <div
            style={{
              fontSize: 74,
              fontWeight: 900,
              lineHeight: 1.04,
              letterSpacing: "-0.03em",
              color: "#FFFFFF",
              textShadow: "0 8px 28px rgba(0,0,0,0.55)",
              opacity: pop1,
              transform: `scale(${0.92 + pop1 * 0.08})`,
            }}
          >
            {hookTop}
          </div>

          <div
            style={{
              display: "inline-block",
              marginTop: 24,
              backgroundColor: C.marker,
              color: C.ink,
              fontSize: 64,
              fontWeight: 900,
              lineHeight: 1.08,
              letterSpacing: "-0.025em",
              padding: "16px 32px",
              borderRadius: 22,
              boxShadow: "0 16px 40px rgba(0,0,0,0.4)",
              opacity: pop2,
              transform: `translateY(${(1 - pop2) * 20}px)`,
            }}
          >
            {hookHighlight}
          </div>

          <div
            style={{
              marginTop: 30,
              fontSize: 34,
              fontWeight: 700,
              lineHeight: 1.28,
              color: "rgba(255,255,255,0.94)",
              textShadow: "0 4px 16px rgba(0,0,0,0.5)",
              opacity: pop2,
            }}
          >
            {hookSub}
          </div>
        </div>

        <div
          style={{
            textAlign: "center",
            color: C.marker,
            fontSize: 26,
            fontWeight: 800,
            letterSpacing: "0.04em",
          }}
        >
          VIDA EN ORDEN · Menos ruido. Más vida.
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const AuthorityBodyScene: React.FC<{
  mode: "authority" | "challenge";
  secondaryImage: string;
  sectionTitle: string;
  cards: AuthorityCardItem[];
  revealPunchline: string;
}> = ({ mode, secondaryImage, sectionTitle, cards, revealPunchline }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isChallenge = mode === "challenge";
  const countdownProgress = interpolate(frame, [0, 270], [1, 0], {
    extrapolateRight: "clamp",
  });
  const secondsLeft = Math.max(0, Math.ceil(10 * countdownProgress));
  const showReveal = isChallenge ? frame >= 245 : frame >= 150;
  const revealPop = spring({
    frame: Math.max(0, frame - (isChallenge ? 245 : 150)),
    fps,
    config: { damping: 13, stiffness: 150 },
  });

  const imgScale = interpolate(frame, [0, 345], [1.0, 1.08], {
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.cream,
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        padding: "82px 58px 80px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
      }}
    >
      {/* Top header + optional live 10s Zeigarnik timer */}
      <div>
        {isChallenge ? (
          <div
            style={{
              backgroundColor: C.forestDark,
              borderRadius: 24,
              padding: "20px 28px",
              marginBottom: 22,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 20,
            }}
          >
            <div style={{ flex: 1 }}>
              <div
                style={{
                  color: C.marker,
                  fontSize: 24,
                  fontWeight: 800,
                  letterSpacing: "0.08em",
                  textTransform: "uppercase",
                  marginBottom: 10,
                }}
              >
                {secondsLeft > 0 ? "⏱️ RETO ACTIVO · MIRA BIEN" : "✅ TIEMPO · AQUÍ ESTÁ LA FUGA"}
              </div>
              <div
                style={{
                  width: "100%",
                  height: 16,
                  backgroundColor: "rgba(255,255,255,0.18)",
                  borderRadius: 999,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    width: `${countdownProgress * 100}%`,
                    height: "100%",
                    backgroundColor: secondsLeft <= 3 ? C.terraBright : C.marker,
                    borderRadius: 999,
                  }}
                />
              </div>
            </div>
            <div
              style={{
                backgroundColor: secondsLeft <= 3 ? C.terraBright : C.marker,
                color: secondsLeft <= 3 ? "#FFFFFF" : C.ink,
                fontSize: 48,
                fontWeight: 900,
                width: 96,
                height: 82,
                borderRadius: 18,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              {secondsLeft}s
            </div>
          </div>
        ) : null}

        <div
          style={{
            height: isChallenge ? 340 : 450,
            borderRadius: 30,
            overflow: "hidden",
            position: "relative",
            border: "3px solid #DFD6C5",
            boxShadow: "0 18px 40px rgba(14,28,20,0.12)",
          }}
        >
          <Img
            src={staticFile(secondaryImage)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              objectPosition: "center 64%",
              transform: `scale(${imgScale})`,
            }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              background:
                "linear-gradient(180deg, rgba(14,28,20,0.84) 0%, rgba(14,28,20,0.08) 54%, rgba(14,28,20,0.22) 100%)",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: 24,
              left: 28,
              right: 28,
              color: "#FFFFFF",
              fontSize: 38,
              fontWeight: 900,
              lineHeight: 1.15,
              textShadow: "0 4px 16px rgba(0,0,0,0.5)",
            }}
          >
            {sectionTitle}
          </div>
        </div>
      </div>

      {/* 3 bold, high-contrast cards */}
      <div style={{ display: "flex", flexDirection: "column", gap: 20, marginTop: 24 }}>
        {cards.map((card, i) => {
          const itemPop = spring({
            frame: Math.max(0, frame - (12 + i * 28)),
            fps,
            config: { damping: 14, stiffness: 155 },
          });
          const isHot = card.highlight;
          return (
            <div
              key={i}
              style={{
                backgroundColor: isHot ? "#FFF7E0" : C.surface,
                border: isHot ? `3px solid ${C.terra}` : "2px solid #DDD4C3",
                borderLeft: `12px solid ${isHot ? C.terraBright : C.forest}`,
                borderRadius: 24,
                padding: "24px 30px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 20,
                boxShadow: "0 10px 26px rgba(14,17,15,0.06)",
                opacity: itemPop,
                transform: `translateY(${(1 - itemPop) * 26}px)`,
              }}
            >
              <div style={{ flex: 1 }}>
                <div
                  style={{
                    fontSize: 36,
                    fontWeight: 800,
                    color: C.ink,
                    lineHeight: 1.16,
                  }}
                >
                  {card.label}
                </div>
                <div
                  style={{
                    fontSize: 27,
                    fontWeight: 600,
                    color: C.inkSec,
                    marginTop: 6,
                    lineHeight: 1.24,
                  }}
                >
                  {card.detail}
                </div>
              </div>
              <div
                style={{
                  backgroundColor: isHot ? C.terraBright : C.forest,
                  color: "#FFFFFF",
                  fontSize: 30,
                  fontWeight: 900,
                  padding: "12px 22px",
                  borderRadius: 16,
                  whiteSpace: "nowrap",
                }}
              >
                {card.badge}
              </div>
            </div>
          );
        })}
      </div>

      {/* Punchline reveal */}
      <div
        style={{
          marginTop: 22,
          backgroundColor: showReveal ? C.forestDark : "#E7DFD0",
          color: showReveal ? "#FFFFFF" : C.ink,
          borderRadius: 24,
          padding: "26px 32px",
          textAlign: "center",
          fontSize: 34,
          fontWeight: 900,
          lineHeight: 1.22,
          transform: showReveal ? `scale(${0.95 + revealPop * 0.05})` : "scale(1)",
          boxShadow: showReveal ? "0 14px 34px rgba(14,28,20,0.26)" : "none",
        }}
      >
        {showReveal ? revealPunchline : "Guarda este video y compruébalo hoy ↓"}
      </div>
    </AbsoluteFill>
  );
};

const AuthorityBridgeScene: React.FC<{
  demoImage: string;
  demoLabel: string;
  bridgeTitle: string;
  bridgeSub: string;
}> = ({ demoImage, demoLabel, bridgeTitle, bridgeSub }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });
  const panY = interpolate(frame, [0, 130], [0, -24], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(165deg, ${C.forest} 0%, ${C.forestDark} 100%)`,
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        padding: "88px 60px 84px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        alignItems: "center",
      }}
    >
      <div style={{ width: "100%", textAlign: "center", opacity: enter }}>
        <div
          style={{
            display: "inline-block",
            backgroundColor: C.marker,
            color: C.ink,
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            padding: "10px 24px",
            borderRadius: 999,
            marginBottom: 18,
          }}
        >
          {demoLabel}
        </div>
        <div
          style={{
            color: "#FFFFFF",
            fontSize: 50,
            fontWeight: 900,
            lineHeight: 1.1,
            letterSpacing: "-0.02em",
          }}
        >
          {bridgeTitle}
        </div>
      </div>

      <div
        style={{
          width: 650,
          height: 1120,
          borderRadius: 52,
          padding: 16,
          backgroundColor: "#0B110E",
          border: "5px solid rgba(255,255,255,0.22)",
          boxShadow: "0 34px 70px rgba(0,0,0,0.48)",
          overflow: "hidden",
          transform: `scale(${0.92 + enter * 0.08})`,
        }}
      >
        <div
          style={{
            width: "100%",
            height: "100%",
            borderRadius: 38,
            overflow: "hidden",
            backgroundColor: C.cream,
          }}
        >
          <Img
            src={staticFile(demoImage)}
            style={{
              width: "100%",
              height: "104%",
              objectFit: "cover",
              objectPosition: "top center",
              transform: `translateY(${panY}px)`,
            }}
          />
        </div>
      </div>

      <div
        style={{
          width: "100%",
          backgroundColor: "rgba(255,255,255,0.12)",
          border: "1px solid rgba(255,255,255,0.2)",
          borderRadius: 22,
          padding: "22px 30px",
          color: "#FFFFFF",
          fontSize: 31,
          fontWeight: 700,
          textAlign: "center",
          lineHeight: 1.28,
        }}
      >
        {bridgeSub}
      </div>
    </AbsoluteFill>
  );
};

// 20% Soft Bridge to Free Test V.I.D.A. / Day 1 — ZERO cold prices ($99/$199 live in Pinned Posts & App)
const AuthoritySoftCtaScene: React.FC<{
  ctaHeadline: string;
  ctaSub: string;
  ctaButton: string;
  brandName: string;
  brandHandle: string;
  linkLabel: string;
}> = ({ ctaHeadline, ctaSub, ctaButton, brandName, brandHandle, linkLabel }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 145 } });
  const pulse = 1 + Math.sin(frame / 7) * 0.02;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.forestDark,
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        padding: "120px 64px 110px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        alignItems: "center",
        textAlign: "center",
      }}
    >
      <div style={{ opacity: pop }}>
        <div
          style={{
            fontSize: 28,
            fontWeight: 900,
            letterSpacing: "0.16em",
            color: C.marker,
            textTransform: "uppercase",
          }}
        >
          {brandName} · {brandHandle}
        </div>
        <div
          style={{
            marginTop: 14,
            fontSize: 34,
            fontWeight: 600,
            color: "rgba(255,255,255,0.88)",
          }}
        >
          Menos ruido. Más vida.
        </div>
      </div>

      <div
        style={{
          width: "100%",
          backgroundColor: C.cream,
          borderRadius: 36,
          padding: "56px 46px",
          color: C.ink,
          boxShadow: "0 28px 64px rgba(0,0,0,0.45)",
          transform: `scale(${0.92 + pop * 0.08})`,
        }}
      >
        <div
          style={{
            display: "inline-block",
            backgroundColor: C.sageSoft,
            color: C.forest,
            fontSize: 26,
            fontWeight: 900,
            padding: "12px 26px",
            borderRadius: 999,
            marginBottom: 26,
          }}
        >
          100% GRATIS · SIN CREAR CUENTA NI CORREO
        </div>

        <div
          style={{
            fontSize: 58,
            fontWeight: 900,
            lineHeight: 1.08,
            color: C.ink,
            marginBottom: 22,
          }}
        >
          {ctaHeadline}
        </div>

        <div
          style={{
            fontSize: 33,
            fontWeight: 600,
            color: C.inkSec,
            lineHeight: 1.34,
            marginBottom: 42,
          }}
        >
          {ctaSub}
        </div>

        <div
          style={{
            backgroundColor: C.terraBright,
            color: "#FFFFFF",
            borderRadius: 24,
            padding: "28px 34px",
            fontSize: 36,
            fontWeight: 900,
            transform: `scale(${pulse})`,
            boxShadow: "0 14px 32px rgba(196,77,40,0.38)",
          }}
        >
          {ctaButton}
        </div>

        <div
          style={{
            marginTop: 24,
            fontSize: 28,
            fontWeight: 800,
            color: C.forest,
          }}
        >
          👉 {linkLabel}
        </div>
      </div>

      <div style={{ color: "rgba(255,255,255,0.82)", fontSize: 28, fontWeight: 700 }}>
        📌 Guárdalo · 📩 Envíalo a quien lo necesite hoy
      </div>
    </AbsoluteFill>
  );
};

export const AuthorityReel: React.FC<AuthorityReelProps> = (props) => {
  const { durationInFrames } = useVideoConfig();

  const s1Dur = 84; // 0.0s – 2.8s (High-contrast hook + 1.3s cut)
  const s2Dur = 345; // 2.8s – 14.3s (10s Zeigarnik challenge OR 3 authority cards)
  const s3Dur = 126; // 14.3s – 18.5s (Real Test Radar / Day 1 bridge)
  const s4Start = s1Dur + s2Dur + s3Dur;
  const s4Dur = Math.max(120, durationInFrames - s4Start);

  return (
    <AbsoluteFill style={{ backgroundColor: C.forestDark }}>
      <DuckedMusic reelId={props.id} hasAudio={props.hasAudio} />

      {props.hasAudio && props.audioFile ? (
        <Audio src={staticFile(props.audioFile)} volume={1} />
      ) : null}

      {/* 3 subtle local WAV SFX (no extra ffmpeg needed on Mac) */}
      <Sequence from={0} durationInFrames={30}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.22} />
      </Sequence>
      <Sequence from={39} durationInFrames={24}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.2} />
      </Sequence>
      <Sequence from={s1Dur - 4} durationInFrames={28}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      {[12, 40, 68].map((offset, i) => (
        <Sequence key={i} from={s1Dur + offset} durationInFrames={20}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.2} />
        </Sequence>
      ))}
      <Sequence from={s1Dur + s2Dur - 4} durationInFrames={28}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      <Sequence from={s4Start - 4} durationInFrames={28}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>

      <Sequence from={0} durationInFrames={s1Dur}>
        <AuthorityHookScene
          formatTag={props.formatTag}
          heroImage={props.heroImage}
          hookTop={props.hookTop}
          hookHighlight={props.hookHighlight}
          hookSub={props.hookSub}
        />
      </Sequence>

      <Sequence from={s1Dur} durationInFrames={s2Dur}>
        <AuthorityBodyScene
          mode={props.mode}
          secondaryImage={props.secondaryImage}
          sectionTitle={props.sectionTitle}
          cards={props.cards}
          revealPunchline={props.revealPunchline}
        />
      </Sequence>

      <Sequence from={s1Dur + s2Dur} durationInFrames={s3Dur}>
        <AuthorityBridgeScene
          demoImage={props.demoImage}
          demoLabel={props.demoLabel}
          bridgeTitle={props.bridgeTitle}
          bridgeSub={props.bridgeSub}
        />
      </Sequence>

      <Sequence from={s4Start} durationInFrames={s4Dur}>
        <AuthoritySoftCtaScene
          ctaHeadline={props.ctaHeadline}
          ctaSub={props.ctaSub}
          ctaButton={props.ctaButton}
          brandName={props.brandName}
          brandHandle={props.brandHandle}
          linkLabel={props.linkLabel}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
