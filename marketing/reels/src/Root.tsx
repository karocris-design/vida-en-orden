import React from "react";
import { Composition } from "remotion";
import { VidaReel, type VidaReelProps } from "./VidaReel";
import { MasterReel, type MasterReelProps } from "./MasterReel";
import { StoryReel, type StoryReelProps } from "./StoryReel";
import data from "./reels.json";
import rawTimings from "./voice-timings.json";

const voiceTimings = rawTimings as Record<string, number>;

export const RemotionRoot: React.FC = () => {
  const { brand, reels } = data;
  return (
    <>
      {reels.map((r: any) => {
        const audioDur = voiceTimings[r.id];
        const hasAudio = typeof audioDur === "number" && audioDur > 0 && Boolean(r.audioFile);

        if (r.template === "master") {
          const durationInFrames = hasAudio
            ? Math.max(1740, Math.ceil((audioDur + 0.6) * 30))
            : 1740;
          const masterProps: MasterReelProps = {
            id: r.id,
            pilar: r.pilar,
            accent: r.accent,
            hookTop: r.hookTop,
            hookTurn: r.hookTurn,
            hookSub: r.hookSub,
            notItems: r.notItems || [],
            demos: r.demos || [],
            quote: r.quote,
            ctaHeadline: r.ctaHeadline,
            ctaSub: r.ctaSub,
            audioFile: r.audioFile,
            hasAudio,
            brandName: brand.name,
            brandSlogan: brand.slogan,
            brandHandle: brand.handle,
            linkLabel: brand.linkLabel,
          };
          return (
            <Composition
              key={r.id}
              id={r.id}
              component={MasterReel}
              durationInFrames={durationInFrames}
              fps={30}
              width={1080}
              height={1920}
              defaultProps={masterProps}
            />
          );
        }

        if (r.template === "story") {
          const durationInFrames = hasAudio
            ? Math.max(705, Math.ceil((audioDur + 0.5) * 30))
            : 705;
          const storyProps: StoryReelProps = {
            id: r.id,
            pilar: r.pilar,
            accent: r.accent,
            characterTag: r.characterTag || "Historia · Clara y Mateo",
            sceneHookImage: r.sceneHookImage || "story/slide-01.jpg",
            sceneStoryImage: r.sceneStoryImage || "story/slide-02.jpg",
            hookTop: r.hookTop,
            hookTurn: r.hookTurn,
            storySetup: r.storySetup || "",
            exampleItems: r.exampleItems || [],
            exampleTotal: r.exampleTotal,
            demoImage: r.demoImage,
            demoLabel: r.demoLabel,
            solutionTitle: r.solutionTitle || "",
            solutionTip: r.solutionTip || "",
            quote: r.quote,
            ctaHeadline: r.ctaHeadline,
            ctaSub: r.ctaSub,
            audioFile: r.audioFile,
            hasAudio,
            brandName: brand.name,
            brandSlogan: brand.slogan,
            brandHandle: brand.handle,
            linkLabel: brand.linkLabel,
          };
          return (
            <Composition
              key={r.id}
              id={r.id}
              component={StoryReel}
              durationInFrames={durationInFrames}
              fps={30}
              width={1080}
              height={1920}
              defaultProps={storyProps}
            />
          );
        }

        const durationInFrames = hasAudio
          ? Math.max(660, Math.ceil((audioDur + 0.5) * 30))
          : 660;

        const defaultProps: VidaReelProps = {
          id: r.id,
          pilar: r.pilar,
          accent: r.accent,
          hookTop: r.hookTop,
          hookTurn: r.hookTurn,
          hookSub: r.hookSub,
          demoImage: r.demoImage,
          demoLabel: r.demoLabel,
          steps: r.steps,
          quote: r.quote,
          ctaHeadline: r.ctaHeadline,
          ctaSub: r.ctaSub,
          audioFile: r.audioFile,
          hasAudio,
          brandName: brand.name,
          brandSlogan: brand.slogan,
          brandHandle: brand.handle,
          linkLabel: brand.linkLabel,
        };
        return (
          <Composition
            key={r.id}
            id={r.id}
            component={VidaReel}
            durationInFrames={durationInFrames}
            fps={30}
            width={1080}
            height={1920}
            defaultProps={defaultProps}
          />
        );
      })}
    </>
  );
};
