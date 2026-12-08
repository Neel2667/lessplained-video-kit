import React from "react";
import { Heart, MessageCircle, Share2, ThumbsUp } from "lucide-react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import theme from "../../THEME.json";
import type { SceneSpec } from "../types";
import { HeroVisual } from "./HeroVisual";

interface SceneProps {
  scene: SceneSpec;
}

const GlassCards: React.FC<{
  bullets: string[];
  accentColor: string;
  secondaryColor: string;
  split?: boolean;
}> = ({ bullets, accentColor, secondaryColor, split = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (bullets.length === 0) return null;

  return (
    <div
      style={{
        width: "100%",
        maxWidth: 900,
        display: split ? "grid" : "flex",
        gridTemplateColumns: split ? "1fr 1fr" : undefined,
        flexDirection: split ? undefined : "column",
        gap: 22,
      }}
    >
      {bullets.map((text, idx) => {
        const delay = Math.round((0.16 + idx * 0.14) * fps);
        const prog = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: { damping: 14, stiffness: 120 },
        });
        const y = interpolate(prog, [0, 1], [34, 0]);
        return (
          <div
            key={idx}
            style={{
              backgroundColor: theme.palette.cardBg,
              border: `2px solid ${accentColor}55`,
              borderRadius: 28,
              padding: "28px 32px",
              boxShadow: "0 20px 60px rgba(0, 0, 0, 0.42)",
              fontSize: 33,
              fontWeight: 700,
              lineHeight: 1.28,
              color: theme.palette.textPrimary,
              display: "flex",
              alignItems: "center",
              gap: 20,
              opacity: prog,
              transform: `translateY(${y.toFixed(1)}px)`,
              fontFamily: "Inter, -apple-system, sans-serif",
            }}
          >
            <div
              style={{
                flexShrink: 0,
                width: 50,
                height: 50,
                borderRadius: 16,
                background: `linear-gradient(135deg, ${accentColor}, ${secondaryColor})`,
                color: "#070B14",
                fontSize: 26,
                fontWeight: 900,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              {split ? (idx === 0 ? "A" : "B") : idx + 1}
            </div>
            <div>{text}</div>
          </div>
        );
      })}
    </div>
  );
};

const SceneHeader: React.FC<{ kicker: string; headline: string; accentColor: string }> = ({
  kicker,
  headline,
  accentColor,
}) => (
  <>
    <div
      style={{
        fontSize: 26,
        fontWeight: 800,
        letterSpacing: "0.16em",
        textTransform: "uppercase",
        color: accentColor,
        marginBottom: 22,
        textAlign: "center",
        fontFamily: "Inter, -apple-system, sans-serif",
      }}
    >
      {kicker}
    </div>
    <h1
      style={{
        fontSize: 70,
        lineHeight: 1.08,
        fontWeight: 900,
        letterSpacing: "-0.025em",
        textAlign: "center",
        margin: "0 0 34px 0",
        color: theme.palette.textPrimary,
        textShadow: "0 12px 40px rgba(0,0,0,0.55)",
        maxWidth: 900,
        fontFamily: "Inter, -apple-system, sans-serif",
      }}
    >
      {headline}
    </h1>
  </>
);

export const HookScene: React.FC<SceneProps> = ({ scene }) => {
  const c1 = scene.accentColor ?? theme.palette.accentPrimary;
  const c2 = scene.secondaryColor ?? theme.palette.accentSecondary;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <SceneHeader kicker={scene.kicker} headline={scene.headline} accentColor={c1} />
      <GlassCards bullets={scene.bullets ?? []} accentColor={c1} secondaryColor={c2} />
    </>
  );
};

export const DiagramScene: React.FC<SceneProps> = ({ scene }) => {
  const c1 = scene.accentColor ?? theme.palette.accentPrimary;
  const c2 = scene.secondaryColor ?? theme.palette.accentSecondary;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <SceneHeader kicker={scene.kicker} headline={scene.headline} accentColor={c1} />
      <GlassCards bullets={scene.bullets ?? []} accentColor={c1} secondaryColor={c2} />
    </>
  );
};

export const CompareScene: React.FC<SceneProps> = ({ scene }) => {
  const c1 = scene.accentColor ?? theme.palette.accentSecondary;
  const c2 = scene.secondaryColor ?? theme.palette.accentPrimary;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <SceneHeader kicker={scene.kicker} headline={scene.headline} accentColor={c1} />
      <GlassCards bullets={scene.bullets ?? []} accentColor={c1} secondaryColor={c2} split />
    </>
  );
};

export const StatScene: React.FC<SceneProps> = ({ scene }) => {
  const c1 = scene.accentColor ?? theme.palette.accentPrimary;
  const c2 = scene.secondaryColor ?? theme.palette.accentSecondary;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <div
        style={{
          fontSize: 26,
          fontWeight: 800,
          letterSpacing: "0.16em",
          textTransform: "uppercase",
          color: c1,
          marginBottom: 16,
          fontFamily: "Inter, -apple-system, sans-serif",
        }}
      >
        {scene.kicker}
      </div>
      {scene.stat ? (
        <div
          style={{
            fontSize: 126,
            fontWeight: 900,
            lineHeight: 1,
            letterSpacing: "-0.04em",
            background: `linear-gradient(135deg, #F8FAFC 10%, ${c1} 55%, ${c2} 100%)`,
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            marginBottom: 20,
            textAlign: "center",
            fontFamily: "Inter, -apple-system, sans-serif",
          }}
        >
          {scene.stat}
        </div>
      ) : null}
      <h1
        style={{
          fontSize: 64,
          fontWeight: 900,
          textAlign: "center",
          margin: "0 0 32px 0",
          color: theme.palette.textPrimary,
          fontFamily: "Inter, -apple-system, sans-serif",
        }}
      >
        {scene.headline}
      </h1>
      <GlassCards bullets={scene.bullets ?? []} accentColor={c1} secondaryColor={c2} />
    </>
  );
};

export const PayoffScene: React.FC<SceneProps> = ({ scene }) => {
  const c1 = scene.accentColor ?? theme.palette.accentSuccess;
  const c2 = scene.secondaryColor ?? theme.palette.accentPrimary;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <SceneHeader kicker={scene.kicker} headline={scene.headline} accentColor={c1} />
      <GlassCards bullets={scene.bullets ?? []} accentColor={c1} secondaryColor={c2} />
    </>
  );
};

export const LoopOutro: React.FC<SceneProps> = ({ scene }) => {
  const c1 = scene.accentColor ?? theme.palette.accentPrimary;
  const c2 = scene.secondaryColor ?? theme.palette.accentWarm;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <SceneHeader kicker={scene.kicker} headline={scene.headline} accentColor={c1} />
      <GlassCards bullets={scene.bullets ?? []} accentColor={c1} secondaryColor={c2} />
      <div
        style={{
          display: "flex",
          gap: 32,
          marginTop: 34,
          color: c1,
          opacity: 0.9,
        }}
      >
        <ThumbsUp size={42} />
        <MessageCircle size={42} />
        <Share2 size={42} />
        <Heart size={42} color={theme.palette.accentWarm} />
      </div>
    </>
  );
};

export const RenderSceneByLayout: React.FC<SceneProps> = ({ scene }) => {
  switch (scene.layout) {
    case "hook_reveal":
      return <HookScene scene={scene} />;
    case "split_compare":
      return <CompareScene scene={scene} />;
    case "stat_callout":
      return <StatScene scene={scene} />;
    case "payoff_burst":
      return <PayoffScene scene={scene} />;
    case "loop_question":
      return <LoopOutro scene={scene} />;
    case "diagram_focus":
    case "timeline_step":
    default:
      return <DiagramScene scene={scene} />;
  }
};
