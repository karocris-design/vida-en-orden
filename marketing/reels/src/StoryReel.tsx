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

export type StoryExampleItem = {
  label: string;
  detail: string;
  tag?: string;
};

export type StoryReelProps = {
  id: string;
  pilar: string;
  accent: string;
  characterTag: string;
  sceneHookImage: string;
  sceneStoryImage: string;
  hookTop: string;
  hookTurn: string;
  storySetup: string;
  exampleItems: StoryExampleItem[];
  exampleTotal?: string;
  demoImage: string;
  demoLabel: string;
  solutionTitle: string;
  solutionTip: string;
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
  forestDark: "#101E16",
  forest: "#1E3A2A",
  cream: "#F6F0E4",
  surface: "#FFFFFF",
  ink: "#0E110F",
  inkSec: "#262B28",
  terra: "#C44D28",
  terraBright: "#E0663F",
  terraSoft: "#FCECE6",
  gold: "#F2D16B",
};

const StoryHookScene: React.FC<{
  characterTag: string;
  sceneHookImage: string;
  hookTop: string;
  hookTurn: string;
}> = ({ characterTag, sceneHookImage, hookTop, hookTurn }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const imgScale = interpolate(frame, [0, 105], [1.06, 1.15], {
    extrapolateRight: "clamp",
  });
  const imgY = interpolate(frame, [0, 105], [0, -16], {
    extrapolateRight: "clamp",
  });
  const topPop = spring({ frame, fps, config: { damping: 14, stiffness: 150 } });
  const turnPop = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: { damping: 13, stiffness: 140 },
  });

  return (
    <AbsoluteFill style={{ backgroundColor: C.forestDark }}>
      {/* Full-bleed Clara & Mateo illustrated scene from frame 0.0 */}
      <Img
        src={staticFile(sceneHookImage)}
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
          objectPosition: "center 68%",
          transform: `scale(${imgScale}) translateY(${imgY}px)`,
        }}
      />

      {/* High-contrast editorial dark scrim top & bottom so frame 0.0 stops the scroll */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(16,30,22,0.92) 0%, rgba(16,30,22,0.72) 34%, rgba(16,30,22,0.12) 58%, rgba(16,30,22,0.88) 100%)",
        }}
      />

      <AbsoluteFill
        style={{
          padding: "96px 64px 110px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        }}
      >
        <div>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 12,
              backgroundColor: C.terra,
              color: "#FFFFFF",
              padding: "12px 24px",
              borderRadius: 999,
              fontSize: 25,
              fontWeight: 800,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              marginBottom: 28,
              opacity: topPop,
              transform: `translateY(${(1 - topPop) * 16}px)`,
            }}
          >
            {characterTag}
          </div>

          <div
            style={{
              fontSize: 64,
              fontWeight: 800,
              lineHeight: 1.07,
              letterSpacing: "-0.025em",
              color: "#FFFFFF",
              textShadow: "0 6px 24px rgba(0,0,0,0.45)",
              opacity: topPop,
              transform: `translateY(${(1 - topPop) * 20}px)`,
            }}
          >
            {hookTop}
          </div>

          <div
            style={{
              marginTop: 22,
              fontSize: 58,
              fontWeight: 800,
              lineHeight: 1.09,
              letterSpacing: "-0.022em",
              color: C.gold,
              textShadow: "0 6px 24px rgba(0,0,0,0.5)",
              opacity: turnPop,
              transform: `translateY(${(1 - turnPop) * 22}px)`,
            }}
          >
            {hookTurn}
          </div>
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            color: "rgba(255,255,255,0.92)",
            fontSize: 26,
            fontWeight: 700,
          }}
        >
          <span>@vida.orden</span>
          <span
            style={{
              backgroundColor: "rgba(255,255,255,0.16)",
              padding: "10px 20px",
              borderRadius: 999,
              fontSize: 23,
            }}
          >
            Historia real · Ejemplo concreto ↓
          </span>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const StoryExampleScene: React.FC<{
  sceneStoryImage: string;
  storySetup: string;
  exampleItems: StoryExampleItem[];
  exampleTotal?: string;
}> = ({ sceneStoryImage, storySetup, exampleItems, exampleTotal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const imgScale = interpolate(frame, [0, 225], [1.0, 1.08], {
    extrapolateRight: "clamp",
  });
  const headerPop = spring({ frame, fps, config: { damping: 15, stiffness: 140 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.cream,
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        display: "flex",
        flexDirection: "column",
        padding: "88px 60px 84px",
        justifyContent: "space-between",
      }}
    >
      {/* Top illustrated Clara & Mateo scene card */}
      <div
        style={{
          height: 520,
          borderRadius: 32,
          overflow: "hidden",
          position: "relative",
          border: "3px solid #E2D9C8",
          boxShadow: "0 18px 42px rgba(16,30,22,0.12)",
          opacity: headerPop,
        }}
      >
        <Img
          src={staticFile(sceneStoryImage)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: "center 72%",
            transform: `scale(${imgScale})`,
          }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background:
              "linear-gradient(180deg, rgba(16,30,22,0.82) 0%, rgba(16,30,22,0.08) 48%, rgba(16,30,22,0.12) 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            top: 26,
            left: 30,
            right: 30,
            color: "#FFFFFF",
            fontSize: 34,
            fontWeight: 800,
            lineHeight: 1.22,
            textShadow: "0 4px 16px rgba(0,0,0,0.45)",
          }}
        >
          {storySetup}
        </div>
      </div>

      {/* Concrete example breakdown cards */}
      <div style={{ display: "flex", flexDirection: "column", gap: 22, marginTop: 28 }}>
        {exampleItems.map((item, i) => {
          const itemPop = spring({
            frame: Math.max(0, frame - (14 + i * 24)),
            fps,
            config: { damping: 14, stiffness: 150 },
          });
          return (
            <div
              key={i}
              style={{
                backgroundColor: C.surface,
                border: "2px solid #DED6C6",
                borderLeft: `10px solid ${i === 2 ? C.terra : C.forest}`,
                borderRadius: 24,
                padding: "26px 32px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 20,
                boxShadow: "0 10px 26px rgba(14,17,15,0.06)",
                opacity: itemPop,
                transform: `translateY(${(1 - itemPop) * 28}px)`,
              }}
            >
              <div style={{ flex: 1 }}>
                <div
                  style={{
                    fontSize: 34,
                    fontWeight: 800,
                    color: C.ink,
                    lineHeight: 1.18,
                  }}
                >
                  {item.label}
                </div>
                <div
                  style={{
                    fontSize: 27,
                    fontWeight: 600,
                    color: C.inkSec,
                    marginTop: 6,
                    lineHeight: 1.25,
                  }}
                >
                  {item.detail}
                </div>
              </div>
              {item.tag ? (
                <div
                  style={{
                    backgroundColor: i === 2 ? C.terraSoft : "#E6EFE9",
                    color: i === 2 ? C.terra : C.forest,
                    fontSize: 30,
                    fontWeight: 800,
                    padding: "12px 22px",
                    borderRadius: 16,
                    whiteSpace: "nowrap",
                  }}
                >
                  {item.tag}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>

      {/* Bottom punchline total */}
      {exampleTotal ? (
        <div
          style={{
            marginTop: 24,
            backgroundColor: C.forestDark,
            color: "#FFFFFF",
            borderRadius: 24,
            padding: "26px 34px",
            textAlign: "center",
            fontSize: 34,
            fontWeight: 800,
            letterSpacing: "-0.01em",
            boxShadow: "0 14px 32px rgba(16,30,22,0.22)",
          }}
        >
          {exampleTotal}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const StoryDemoScene: React.FC<{
  demoImage: string;
  demoLabel: string;
  solutionTitle: string;
  solutionTip: string;
}> = ({ demoImage, demoLabel, solutionTitle, solutionTip }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 130 } });
  const panY = interpolate(frame, [0, 225], [0, -28], {
    extrapolateRight: "clamp",
  });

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
            backgroundColor: "rgba(242,209,107,0.18)",
            border: "2px solid rgba(242,209,107,0.5)",
            color: C.gold,
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: "0.09em",
            textTransform: "uppercase",
            padding: "10px 24px",
            borderRadius: 999,
            marginBottom: 20,
          }}
        >
          {demoLabel}
        </div>
        <div
          style={{
            color: "#FFFFFF",
            fontSize: 48,
            fontWeight: 800,
            lineHeight: 1.12,
            letterSpacing: "-0.02em",
          }}
        >
          {solutionTitle}
        </div>
      </div>

      {/* Real App screenshot inside clean phone mockup */}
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
          fontSize: 30,
          fontWeight: 700,
          textAlign: "center",
          lineHeight: 1.28,
        }}
      >
        {solutionTip}
      </div>
    </AbsoluteFill>
  );
};

const StoryCtaScene: React.FC<{
  quote: string;
  ctaHeadline: string;
  ctaSub: string;
  brandName: string;
  brandHandle: string;
  linkLabel: string;
}> = ({ quote, ctaHeadline, ctaSub, brandName, brandHandle, linkLabel }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });
  const pulse = 1 + Math.sin(frame / 7) * 0.02;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.forestDark,
        fontFamily: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
        padding: "110px 64px 100px",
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
            fontSize: 26,
            fontWeight: 800,
            letterSpacing: "0.18em",
            color: C.gold,
            textTransform: "uppercase",
            marginBottom: 24,
          }}
        >
          {brandName} · {brandHandle}
        </div>
        <div
          style={{
            fontSize: 42,
            fontWeight: 700,
            lineHeight: 1.28,
            color: "rgba(255,255,255,0.92)",
            maxWidth: 880,
          }}
        >
          “{quote}”
        </div>
      </div>

      {/* Pricing + Free Day 1 Anchor Card */}
      <div
        style={{
          width: "100%",
          backgroundColor: C.cream,
          borderRadius: 36,
          padding: "46px 42px",
          color: C.ink,
          boxShadow: "0 28px 64px rgba(0,0,0,0.45)",
          transform: `scale(${0.92 + pop * 0.08})`,
        }}
      >
        <div
          style={{
            display: "inline-block",
            backgroundColor: C.terraSoft,
            color: C.terra,
            fontSize: 25,
            fontWeight: 800,
            padding: "10px 22px",
            borderRadius: 999,
            marginBottom: 22,
          }}
        >
          SIN CREAR CUENTA · PAGO ÚNICO DE POR VIDA
        </div>
        <div
          style={{
            fontSize: 54,
            fontWeight: 800,
            lineHeight: 1.1,
            color: C.ink,
            marginBottom: 18,
          }}
        >
          {ctaHeadline}
        </div>
        <div
          style={{
            fontSize: 31,
            fontWeight: 600,
            color: C.inkSec,
            lineHeight: 1.32,
            marginBottom: 34,
          }}
        >
          {ctaSub}
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 18,
            marginBottom: 34,
          }}
        >
          <div
            style={{
              backgroundColor: "#FFFFFF",
              border: "3px solid #D9D2C5",
              borderRadius: 24,
              padding: "24px 18px",
            }}
          >
            <div style={{ fontSize: 24, fontWeight: 700, color: C.inkSec }}>Plan Esencial</div>
            <div style={{ fontSize: 58, fontWeight: 800, color: C.forest, marginTop: 4 }}>
              $99
            </div>
            <div style={{ fontSize: 22, fontWeight: 600, color: C.inkSec }}>
              MXN · Pago único
            </div>
          </div>
          <div
            style={{
              backgroundColor: C.forest,
              border: `3px solid ${C.gold}`,
              borderRadius: 24,
              padding: "24px 18px",
              color: "#FFFFFF",
            }}
          >
            <div style={{ fontSize: 24, fontWeight: 700, color: C.gold }}>
              Plan Completo ★
            </div>
            <div style={{ fontSize: 58, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>
              $199
            </div>
            <div style={{ fontSize: 22, fontWeight: 600, color: "rgba(255,255,255,0.88)" }}>
              App + Guía PDF + Bonos
            </div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: C.terra,
            color: "#FFFFFF",
            borderRadius: 22,
            padding: "26px 32px",
            fontSize: 34,
            fontWeight: 800,
            transform: `scale(${pulse})`,
          }}
        >
          👉 {linkLabel}
        </div>
      </div>

      <div style={{ color: "rgba(255,255,255,0.78)", fontSize: 26, fontWeight: 600 }}>
        Día 1 gratis + Test V.I.D.A. 3 min · Garantía 7 días en Hotmart
      </div>
    </AbsoluteFill>
  );
};

export const StoryReel: React.FC<StoryReelProps> = (props) => {
  const { durationInFrames } = useVideoConfig();

  const s1Dur = 105; // 0.0s – 3.5s (Clara & Mateo visual hook)
  const s2Dur = 225; // 3.5s – 11.0s (Story + 3 concrete examples)
  const s3Dur = 225; // 11.0s – 18.5s (Real App demo + solution)
  const s4Start = s1Dur + s2Dur + s3Dur;
  const s4Dur = Math.max(150, durationInFrames - s4Start);

  return (
    <AbsoluteFill style={{ backgroundColor: C.forestDark }}>
      {/* Música de fondo con auto-ducking estilo Edits */}
      <DuckedMusic reelId={props.id} hasAudio={props.hasAudio} />

      {/* EducArte-style agile narration */}
      {props.hasAudio && props.audioFile ? (
        <Audio src={staticFile(props.audioFile)} volume={1} />
      ) : null}

      {/* 3 subtle local WAV SFX (no extra ffmpeg needed on Mac) */}
      <Sequence from={0} durationInFrames={30}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.22} />
      </Sequence>
      <Sequence from={s1Dur - 4} durationInFrames={30}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      {[14, 38, 62].map((offset, i) => (
        <Sequence key={i} from={s1Dur + offset} durationInFrames={20}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.2} />
        </Sequence>
      ))}
      <Sequence from={s1Dur + s2Dur - 4} durationInFrames={30}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>
      <Sequence from={s4Start - 4} durationInFrames={30}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.22} />
      </Sequence>

      <Sequence from={0} durationInFrames={s1Dur}>
        <StoryHookScene
          characterTag={props.characterTag}
          sceneHookImage={props.sceneHookImage}
          hookTop={props.hookTop}
          hookTurn={props.hookTurn}
        />
      </Sequence>

      <Sequence from={s1Dur} durationInFrames={s2Dur}>
        <StoryExampleScene
          sceneStoryImage={props.sceneStoryImage}
          storySetup={props.storySetup}
          exampleItems={props.exampleItems}
          exampleTotal={props.exampleTotal}
        />
      </Sequence>

      <Sequence from={s1Dur + s2Dur} durationInFrames={s3Dur}>
        <StoryDemoScene
          demoImage={props.demoImage}
          demoLabel={props.demoLabel}
          solutionTitle={props.solutionTitle}
          solutionTip={props.solutionTip}
        />
      </Sequence>

      <Sequence from={s4Start} durationInFrames={s4Dur}>
        <StoryCtaScene
          quote={props.quote}
          ctaHeadline={props.ctaHeadline}
          ctaSub={props.ctaSub}
          brandName={props.brandName}
          brandHandle={props.brandHandle}
          linkLabel={props.linkLabel}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
