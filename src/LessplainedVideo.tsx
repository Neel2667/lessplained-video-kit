import React from "react";
import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import theme from "../THEME.json";
import { loadInter } from "./fonts";
import { resolveSfx } from "./sfxCatalog";
import type { EpisodeSpec } from "./types";
import { BrandOverlay } from "./components/BrandOverlay";
import { CameraRig } from "./components/CameraRig";
import { KineticCaptions } from "./components/KineticCaptions";
import { MidrollSubscribePill } from "./components/MidrollSubscribePill";
import { RenderSceneByLayout } from "./components/SceneLayouts";

export const LessplainedVideo: React.FC<EpisodeSpec> = (episode) => {
  loadInter();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;

  const scenes = episode.scenes ?? [];
  const activeScene =
    scenes.find((s) => t >= s.start && t < s.end) ?? scenes[scenes.length - 1];

  const accentColor = activeScene?.accentColor ?? theme.palette.accentPrimary;
  const secondaryColor = activeScene?.secondaryColor ?? theme.palette.accentSecondary;

  return (
    <AbsoluteFill>
      <BrandOverlay
        niche={episode.niche}
        accentColor={accentColor}
        secondaryColor={secondaryColor}
      />

      {/* Loopable CC0 BGM */}
      {episode.bgmFile ? (
        <Audio
          src={staticFile(`bgm/${episode.bgmFile}`)}
          loop
          volume={(f) => {
            const fadeOutFrames = Math.round(0.8 * fps);
            const fade =
              f > durationInFrames - fadeOutFrames
                ? Math.max(0, (durationInFrames - f) / fadeOutFrames)
                : 1;
            return theme.audio.bgmVolume * fade;
          }}
        />
      ) : null}

      {/* Synthesized Kokoro voiceover track */}
      {episode.voiceoverAudio ? (
        <Audio
          src={staticFile(episode.voiceoverAudio)}
          volume={theme.audio.voiceVolume}
        />
      ) : null}

      {/* Scenes + synced wyzowl/sfx-kit cues */}
      {scenes.map((scene, idx) => {
        const startFrame = Math.round(scene.start * fps);
        const durFrames = Math.max(1, Math.round((scene.end - scene.start) * fps));
        const sfx = resolveSfx(scene.sfxId);
        const sfxStartFrame = sfx
          ? Math.max(0, startFrame - Math.round(sfx.syncAt * fps))
          : startFrame;

        return (
          <React.Fragment key={`${scene.kicker}-${idx}`}>
            <Sequence from={startFrame} durationInFrames={durFrames}>
              <CameraRig
                preset={scene.camera}
                sceneDurationFrames={durFrames}
                globalFrame={frame}
                totalDurationFrames={durationInFrames}
              >
                <RenderSceneByLayout scene={scene} />
              </CameraRig>
            </Sequence>

            {sfx ? (
              <Sequence from={sfxStartFrame} durationInFrames={Math.max(1, Math.ceil(sfx.duration * fps) + 10)}>
                <Audio src={staticFile(`sfx/${sfx.file}`)} volume={theme.audio.sfxVolume} />
              </Sequence>
            ) : null}
          </React.Fragment>
        );
      })}

      <MidrollSubscribePill />
      {activeScene ? <KineticCaptions scene={activeScene} /> : null}

      {/* Hard-cut accent flash on every scene change */}
      {scenes.map((scene, idx) => {
        if (idx === 0) return null;
        const startFrame = Math.round(scene.start * fps);
        const local = frame - startFrame;
        const flashFrames = Math.round(0.13 * fps);
        if (local < 0 || local >= flashFrames) return null;
        const p = local / flashFrames;
        return (
          <AbsoluteFill
            key={`flash-${idx}`}
            style={{
              background: `linear-gradient(135deg, ${
                scene.accentColor ?? theme.palette.accentPrimary
              }, ${scene.secondaryColor ?? theme.palette.accentSecondary})`,
              opacity: (1 - p) * (1 - p) * 0.45,
              mixBlendMode: "screen",
              zIndex: 55,
              pointerEvents: "none",
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
