import React, { useEffect, useState } from "react";
import { Lottie, type LottieAnimationData } from "@remotion/lottie";
import {
  Activity,
  Atom,
  Bell,
  Brain,
  Clock,
  Cog,
  Compass,
  Cpu,
  Dna,
  Eye,
  Flame,
  FlaskConical,
  Gauge,
  Heart,
  Hourglass,
  Layers,
  Lightbulb,
  Lock,
  Magnet,
  MessageCircle,
  Microscope,
  Orbit,
  Radio,
  Rocket,
  Share2,
  Shield,
  Sparkles,
  Telescope,
  ThumbsUp,
  Wrench,
  Zap,
  type LucideIcon,
} from "lucide-react";
import { continueRender, delayRender, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

const ICON_MAP: Record<string, LucideIcon> = {
  activity: Activity,
  atom: Atom,
  bell: Bell,
  brain: Brain,
  clock: Clock,
  cog: Cog,
  compass: Compass,
  cpu: Cpu,
  dna: Dna,
  eye: Eye,
  flame: Flame,
  "flask-conical": FlaskConical,
  gauge: Gauge,
  heart: Heart,
  hourglass: Hourglass,
  layers: Layers,
  lightbulb: Lightbulb,
  lock: Lock,
  magnet: Magnet,
  "message-circle": MessageCircle,
  microscope: Microscope,
  orbit: Orbit,
  radio: Radio,
  rocket: Rocket,
  "share-2": Share2,
  shield: Shield,
  sparkles: Sparkles,
  telescope: Telescope,
  "thumbs-up": ThumbsUp,
  wrench: Wrench,
  zap: Zap,
};

interface HeroVisualProps {
  icon: string;
  lottie?: string | null;
  svgAsset?: string | null;
  accentColor: string;
  secondaryColor: string;
}

export const HeroVisual: React.FC<HeroVisualProps> = ({
  icon,
  lottie,
  svgAsset,
  accentColor,
  secondaryColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [lottieData, setLottieData] = useState<LottieAnimationData | null>(null);

  useEffect(() => {
    if (!lottie) {
      setLottieData(null);
      return;
    }
    const handle = delayRender(`Loading lottie/${lottie}.json`);
    fetch(staticFile(`lottie/${lottie}.json`))
      .then((res) => (res.ok ? res.json() : null))
      .then((json) => {
        setLottieData(json);
        continueRender(handle);
      })
      .catch(() => {
        setLottieData(null);
        continueRender(handle);
      });
  }, [lottie]);

  const pop = spring({ frame, fps, config: { damping: 12, stiffness: 200 } });
  const floatY = Math.sin((frame / fps) * 3.4) * 12;
  const orbitDeg = (frame / fps) * 46;
  const IconComp = ICON_MAP[icon] ?? Atom;

  return (
    <div
      style={{
        position: "relative",
        width: 330,
        height: 330,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        marginBottom: 44,
        transform: `translateY(${floatY.toFixed(1)}px) scale(${(0.84 + 0.16 * pop).toFixed(4)})`,
      }}
    >
      {/* Glowing outer ring */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: "50%",
          border: `3px solid ${accentColor}66`,
          boxShadow: `0 0 70px ${accentColor}44, inset 0 0 46px ${secondaryColor}33`,
        }}
      />

      {/* Rotating dashed orbit */}
      <div
        style={{
          position: "absolute",
          inset: -26,
          borderRadius: "50%",
          border: `2px dashed ${secondaryColor}77`,
          transform: `rotate(${orbitDeg.toFixed(1)}deg)`,
        }}
      />

      {svgAsset ? (
        <Img
          src={staticFile(`science-svgs/${svgAsset}`)}
          style={{
            width: 205,
            height: 205,
            objectFit: "contain",
            filter: `drop-shadow(0 0 24px ${accentColor}77)`,
          }}
        />
      ) : lottieData ? (
        <div
          style={{
            width: 190,
            height: 190,
            filter: `drop-shadow(0 0 24px ${accentColor}77)`,
          }}
        >
          <Lottie animationData={lottieData} style={{ width: 190, height: 190 }} />
        </div>
      ) : (
        <div
          style={{
            color: accentColor,
            filter: `drop-shadow(0 0 28px ${accentColor}88)`,
          }}
        >
          <IconComp size={160} strokeWidth={1.7} />
        </div>
      )}
    </div>
  );
};
