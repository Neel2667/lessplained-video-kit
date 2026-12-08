import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import theme from "../../THEME.json";
import type { SceneSpec } from "../types";

interface KineticCaptionsProps {
  scene: SceneSpec;
}

export const KineticCaptions: React.FC<KineticCaptionsProps> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const text = scene.voiceover.trim();
  if (!text) return null;

  const words = text.split(/\s+/);
  const dur = Math.max(0.2, scene.end - scene.start);
  const progress = Math.min(0.9999, Math.max(0, (t - scene.start) / dur));

  let activeIdx = Math.floor(progress * words.length);
  if (scene.wordTimings && scene.wordTimings.length === words.length) {
    for (let i = 0; i < scene.wordTimings.length; i++) {
      if (t >= scene.wordTimings[i].start) {
        activeIdx = i;
      }
    }
  }

  const windowSize = 6;
  const chunkStart = Math.floor(activeIdx / windowSize) * windowSize;
  const chunk = words.slice(chunkStart, chunkStart + windowSize);

  return (
    <div
      style={{
        position: "absolute",
        bottom: 248,
        left: 84,
        right: 84,
        zIndex: 45,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "12px 16px",
          padding: "24px 34px",
          borderRadius: 30,
          backgroundColor: "rgba(7, 11, 20, 0.8)",
          border: "1.5px solid rgba(148, 163, 184, 0.24)",
          boxShadow: "0 20px 50px rgba(0, 0, 0, 0.55)",
          fontFamily: "Inter, -apple-system, sans-serif",
        }}
      >
        {chunk.map((word, offset) => {
          const globalIdx = chunkStart + offset;
          const isActive = globalIdx === activeIdx;
          const isSpoken = globalIdx < activeIdx;

          return (
            <span
              key={`${chunkStart}-${offset}`}
              style={{
                fontSize: 44,
                fontWeight: 850,
                lineHeight: 1.2,
                color: isActive
                  ? theme.palette.accentWarm
                  : isSpoken
                  ? theme.palette.textPrimary
                  : "rgba(248, 250, 252, 0.6)",
                transform: isActive ? "scale(1.1)" : "scale(1)",
                textShadow: isActive ? "0 0 24px rgba(245, 158, 11, 0.55)" : "none",
              }}
            >
              {word}
            </span>
          );
        })}
      </div>
    </div>
  );
};
