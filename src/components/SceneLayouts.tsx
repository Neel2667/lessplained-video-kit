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
        const delay = Math.round((0.05 + idx * 0.08) * fps);
        const prog = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: { damping: 15, stiffness: 240 },
        });
        const y = interpolate(prog, [0, 1], [46, 0]);
        const sc = interpolate(prog, [0, 1], [0.88, 1]);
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
              opacity: Math.min(1, prog * 1.6),
              transform: `translateY(${y.toFixed(1)}px) scale(${sc.toFixed(3)})`,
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

const KickerLine: React.FC<{ kicker: string; accentColor: string }> = ({
  kicker,
  accentColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const prog = spring({ frame, fps, config: { damping: 16, stiffness: 300 } });
  return (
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
        opacity: prog,
        transform: `translateY(${((1 - prog) * -30).toFixed(1)}px)`,
      }}
    >
      {kicker}
    </div>
  );
};

const SlamHeadline: React.FC<{ headline: string; size?: number }> = ({
  headline,
  size = 70,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = headline.split(/\s+/);
  return (
    <h1
      style={{
        fontSize: size,
        lineHeight: 1.08,
        fontWeight: 900,
        letterSpacing: "-0.025em",
        textAlign: "center",
        margin: "0 0 34px 0",
        color: theme.palette.textPrimary,
        textShadow: "0 12px 40px rgba(0,0,0,0.55)",
        maxWidth: 900,
        fontFamily: "Inter, -apple-system, sans-serif",
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: "0 18px",
      }}
    >
      {words.map((w, i) => {
        const delay = Math.round((0.04 + i * 0.05) * fps);
        const p = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: { damping: 13, stiffness: 260 },
        });
        return (
          <span
            key={`${w}-${i}`}
            style={{
              display: "inline-block",
              opacity: p,
              transform: `translateY(${((1 - p) * 56).toFixed(1)}px) scale(${(
                0.85 +
                0.15 * p
              ).toFixed(3)})`,
            }}
          >
            {w}
          </span>
        );
      })}
    </h1>
  );
};

const SceneHeader: React.FC<{ kicker: string; headline: string; accentColor: string }> = ({
  kicker,
  headline,
  accentColor,
}) => (
  <>
    <KickerLine kicker={kicker} accentColor={accentColor} />
    <SlamHeadline headline={headline} />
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
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const statPop = spring({ frame, fps, config: { damping: 11, stiffness: 210 } });
  const pulse = 1 + Math.sin((frame / fps) * 5.2) * 0.03;
  return (
    <>
      <HeroVisual icon={scene.icon} lottie={scene.lottie} svgAsset={scene.svgAsset} accentColor={c1} secondaryColor={c2} />
      <KickerLine kicker={scene.kicker} accentColor={c1} />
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
            opacity: Math.min(1, statPop * 1.4),
            transform: `scale(${((0.55 + 0.45 * statPop) * pulse).toFixed(3)})`,
          }}
        >
          {scene.stat}
        </div>
      ) : null}
      <SlamHeadline headline={scene.headline} size={64} />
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
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const icons = [ThumbsUp, MessageCircle, Share2, Heart];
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
        }}
      >
        {icons.map((Icon, i) => {
          const p = spring({
            frame: Math.max(0, frame - Math.round((0.35 + i * 0.07) * fps)),
            fps,
            config: { damping: 12, stiffness: 260 },
          });
          return (
            <div
              key={i}
              style={{
                opacity: Math.min(1, p * 1.5),
                transform: `translateY(${((1 - p) * 34).toFixed(1)}px) scale(${(
                  0.7 +
                  0.3 * p
                ).toFixed(3)})`,
              }}
            >
              <Icon
                size={42}
                color={i === 3 ? theme.palette.accentWarm : undefined}
              />
            </div>
          );
        })}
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
