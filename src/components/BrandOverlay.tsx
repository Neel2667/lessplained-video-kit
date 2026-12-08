import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import theme from "../../THEME.json";

interface BrandOverlayProps {
  niche: string;
  accentColor: string;
  secondaryColor: string;
}

const MOTES = Array.from({ length: 24 }, (_, i) => {
  const s1 = Math.sin(i * 12.9898) * 43758.5453;
  const s2 = Math.sin(i * 78.233) * 19341.123;
  const r1 = s1 - Math.floor(s1);
  const r2 = s2 - Math.floor(s2);
  return {
    x: 80 + r1 * 920,
    y: 140 + r2 * 1640,
    r: 2.5 + (i % 4) * 1.4,
    phase: r1 * Math.PI * 2,
    ampX: 22 + (i % 5) * 9,
    ampY: 32 + (i % 3) * 12,
    cycles: 1 + (i % 3),
  };
});

export const BrandOverlay: React.FC<BrandOverlayProps> = ({
  niche,
  accentColor,
  secondaryColor,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const loopAngle = (frame / Math.max(1, durationInFrames)) * Math.PI * 2;
  const progressPct = (frame / Math.max(1, durationInFrames)) * 100;

  return (
    <AbsoluteFill style={{ backgroundColor: theme.palette.bgPrimary }}>
      {/* Ambient radial glow */}
      <div
        style={{
          position: "absolute",
          inset: "-20%",
          filter: "blur(110px)",
          opacity: 0.62,
          background: `radial-gradient(circle at 30% 28%, ${accentColor}55 0%, transparent 52%), radial-gradient(circle at 72% 68%, ${secondaryColor}55 0%, transparent 55%)`,
        }}
      />

      {/* Subtle periodic parallax grid */}
      <div
        style={{
          position: "absolute",
          inset: -120,
          backgroundImage:
            "linear-gradient(rgba(148,163,184,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.06) 1px, transparent 1px)",
          backgroundSize: "90px 90px",
          transform: `translate3d(${(Math.sin(loopAngle) * 26).toFixed(1)}px, ${(Math.cos(loopAngle) * 26).toFixed(1)}px, 0)`,
          WebkitMaskImage:
            "radial-gradient(circle at 50% 45%, rgba(0,0,0,0.9) 12%, transparent 72%)",
        }}
      />

      {/* Deterministic seamless-loop particles */}
      <svg
        viewBox="0 0 1080 1920"
        style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }}
      >
        {MOTES.map((m, idx) => {
          const cx = m.x + Math.sin(loopAngle * m.cycles + m.phase) * m.ampX;
          const cy = m.y + Math.cos(loopAngle * m.cycles + m.phase) * m.ampY;
          const op = 0.22 + 0.24 * (0.5 + 0.5 * Math.sin(loopAngle * 2 + m.phase));
          return (
            <circle
              key={idx}
              cx={cx}
              cy={cy}
              r={m.r}
              fill={idx % 2 === 0 ? accentColor : secondaryColor}
              opacity={op}
            />
          );
        })}
      </svg>

      {/* Safe-zone @Lessplained Brand Pill */}
      <div
        style={{
          position: "absolute",
          top: 104,
          left: 72,
          zIndex: 40,
          display: "flex",
          alignItems: "center",
          gap: 16,
          padding: "12px 24px 12px 14px",
          borderRadius: 999,
          backgroundColor: "rgba(15, 23, 42, 0.76)",
          border: "1.5px solid rgba(148, 163, 184, 0.3)",
          boxShadow: "0 12px 36px rgba(0, 0, 0, 0.45)",
        }}
      >
        <Img
          src={staticFile(theme.logoFile)}
          style={{
            width: 52,
            height: 52,
            borderRadius: "50%",
            objectFit: "cover",
            border: `2px solid ${accentColor}`,
          }}
        />
        <span
          style={{
            fontSize: 28,
            fontWeight: 700,
            color: theme.palette.textPrimary,
            fontFamily: "Inter, -apple-system, sans-serif",
          }}
        >
          {theme.handle}
        </span>
      </div>

      {/* Niche Pill */}
      <div
        style={{
          position: "absolute",
          top: 112,
          right: 72,
          zIndex: 40,
          padding: "12px 22px",
          borderRadius: 999,
          fontSize: 20,
          fontWeight: 800,
          letterSpacing: "0.08em",
          textTransform: "uppercase",
          color: accentColor,
          backgroundColor: `${accentColor}1E`,
          border: `1.5px solid ${accentColor}55`,
          fontFamily: "Inter, -apple-system, sans-serif",
        }}
      >
        {niche}
      </div>

      {/* Bottom signature + progress track */}
      <div
        style={{
          position: "absolute",
          bottom: 146,
          left: 84,
          right: 84,
          zIndex: 40,
          display: "flex",
          justifyContent: "space-between",
          fontSize: 22,
          fontWeight: 700,
          color: "rgba(148, 163, 184, 0.78)",
          letterSpacing: "0.05em",
          fontFamily: "Inter, -apple-system, sans-serif",
        }}
      >
        <span>LESSPLAINED ORIGINALS</span>
        <span>@LESSPLAINED</span>
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 118,
          left: 84,
          right: 84,
          height: 6,
          borderRadius: 999,
          backgroundColor: "rgba(148, 163, 184, 0.22)",
          overflow: "hidden",
          zIndex: 40,
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progressPct.toFixed(2)}%`,
            borderRadius: 999,
            background: `linear-gradient(90deg, ${accentColor}, ${secondaryColor}, ${theme.palette.accentWarm})`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
