import React from "react";
import { Bell } from "lucide-react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import theme from "../../THEME.json";

export const MidrollSubscribePill: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const startFrame = Math.round(theme.midrollCta.startSec * fps);
  const durFrames = Math.round(theme.midrollCta.durationSec * fps);

  if (frame < startFrame || frame > startFrame + durFrames) {
    return null;
  }

  const localFrame = frame - startFrame;
  const enter = spring({
    frame: localFrame,
    fps,
    config: { damping: 14, stiffness: 140 },
  });
  const exit = interpolate(
    localFrame,
    [Math.max(1, durFrames - Math.round(0.35 * fps)), durFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const yOffset = interpolate(enter, [0, 1], [-40, 0]);
  const pulse = 1 + Math.sin((localFrame / fps) * 6) * 0.025;

  return (
    <div
      style={{
        position: "absolute",
        top: 204,
        left: "50%",
        zIndex: 50,
        display: "flex",
        alignItems: "center",
        gap: 16,
        padding: "16px 34px",
        borderRadius: 999,
        background: `linear-gradient(135deg, ${theme.palette.accentPrimary}, ${theme.palette.accentSecondary})`,
        boxShadow: "0 20px 50px rgba(56, 189, 248, 0.36)",
        color: "#070B14",
        fontFamily: "Inter, -apple-system, sans-serif",
        fontSize: 30,
        fontWeight: 900,
        opacity: Math.min(enter, exit),
        transform: `translate(-50%, ${yOffset.toFixed(1)}px) scale(${pulse.toFixed(4)})`,
      }}
    >
      <Bell size={28} strokeWidth={2.6} />
      <span>
        {theme.midrollCta.text} {theme.midrollCta.subtext}
      </span>
    </div>
  );
};
