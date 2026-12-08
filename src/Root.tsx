import React from "react";
import { Composition } from "remotion";
import defaultEpisode from "../episodes/ep01.json";
import theme from "../THEME.json";
import { LessplainedVideo } from "./LessplainedVideo";
import {
  PremiumShowcase,
  SHOWCASE_DURATION,
  SHOWCASE_FPS,
} from "./library/remocn/Showcase";
import type { EpisodeSpec } from "./types";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="LessplainedEpisode"
        component={LessplainedVideo}
        width={theme.video.width}
        height={theme.video.height}
        fps={theme.video.fps}
        durationInFrames={Math.round(defaultEpisode.durationSec * theme.video.fps)}
        defaultProps={defaultEpisode as EpisodeSpec}
        calculateMetadata={({ props }) => {
          const dur = Number(props.durationSec) || theme.video.targetDurationSec;
          return {
            durationInFrames: Math.max(60, Math.round(dur * theme.video.fps)),
            width: theme.video.width,
            height: theme.video.height,
            fps: theme.video.fps,
          };
        }}
      />
      {/* Premium component smoke-test: vendored Remocn library at 9:16 / 60fps */}
      <Composition
        id="PremiumShowcase"
        component={PremiumShowcase}
        durationInFrames={SHOWCASE_DURATION}
        fps={SHOWCASE_FPS}
        width={theme.video.width}
        height={theme.video.height}
      />
    </>
  );
};
