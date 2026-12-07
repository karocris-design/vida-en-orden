import React from "react";
import { Composition } from "remotion";
import { VidaReel, type VidaReelProps } from "./VidaReel";
import data from "./reels.json";

export const RemotionRoot: React.FC = () => {
  const { brand, reels } = data;
  return (
    <>
      {reels.map((r) => {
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
            durationInFrames={660}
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
