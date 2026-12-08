/**
 * Premium Component Showcase — validates the vendored Remocn library
 * renders inside our 1080x1920 @ 60fps pipeline, and doubles as a
 * live catalog: open in Remotion Studio (`npm run studio`, composition
 * "PremiumShowcase") to preview every tier of component we can now use.
 *
 * All components are frame-driven and deterministic (no Math.random,
 * no Date) — safe for cloud rendering.
 */
import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from "remotion";
import { SoftBlurIn } from "./components/soft-blur-in";
import { StaggeredFadeUp } from "./components/staggered-fade-up";
import { MarkerHighlight } from "./components/marker-highlight";
import { SlotMachineRoll } from "./components/slot-machine-roll";
import { ShaderMeshGradientAurora } from "./components/shader-mesh-gradient-aurora";
import { ShaderGrainGradientNebula } from "./components/shader-grain-gradient-nebula";

export const SHOWCASE_FPS = 60;

// Keep import surface honest: list every vendored component here as we
// adopt it into scenes, so the catalog cannot silently rot.
export const PREMIUM_TIERS = {
  text: [
    "soft-blur-in",
    "per-character-rise",
    "tracking-in",
    "typewriter",
    "shimmer-sweep",
    "slot-machine-roll",
    "split-word",
    "word-stack",
    "kinetic-morph-text",
    "outline-trace",
    "marker-highlight",
    "staggered-fade-up",
    "spring-scale-in",
    "blur-out-up",
  ],
  captions: [
    "caption-karaoke",
    "caption-marker",
    "caption-rise",
    "caption-word-pop",
    "caption-typewriter",
    "caption-highlight-box",
  ],
  camera: [
    "crash-zoom",
    "dolly-zoom",
    "parallax-depth",
    "macro-pan",
    "impact-shake",
    "lens-zoom",
    "zoom-blur",
  ],
  transitions: [
    "whip-pan",
    "push-through",
    "focus-pull",
    "grain-dissolve",
    "iris-wipe",
    "wave-wipe",
    "shared-axis-y",
  ],
  backgrounds: [
    "shader-mesh-gradient-aurora",
    "shader-grain-gradient-nebula",
    "shader-warp",
    "spotlight",
    "backdrop",
  ],
  data: [
    "rolling-number",
    "stat-sequence",
    "compact-stat",
    "animated-bar-chart",
    "benchmark-race",
    "leaderboard-climb",
  ],
  diagrams: [
    "exploded-view",
    "flow-arrow",
    "branch-tree",
    "timeline",
    "roadmap-timeline",
    "sankey-flow",
    "orbit-lock",
    "node-trail",
    "ecosystem-constellation",
    "neural-pulse",
    "dot-globe",
  ],
  effects: [
    "confetti",
    "ink-bloom",
    "radial-burst",
    "bloom-ring",
    "light-leak",
    "scan-reveal",
    "bracket-focus",
    "three-steps",
    "check-list",
    "index-list",
  ],
} as const;

const SEGMENT = 150; // 2.5s per beat at 60fps

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: "#070B14",
      justifyContent: "center",
      alignItems: "center",
      overflow: "hidden",
    }}
  >
    {children}
  </AbsoluteFill>
);

/** Beat 1 — shader background + Apple-style soft blur title reveal. */
const BeatText: React.FC = () => (
  <AbsoluteFill>
    <ShaderMeshGradientAurora speed={0.6} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <SoftBlurIn
        text="Premium Motion"
        fontSize={92}
        fontWeight={700}
        color="#F8FAFC"
        speed={1}
      />
    </AbsoluteFill>
  </AbsoluteFill>
);

/**
 * Beat 2 — kinetic word stagger, then marker highlight.
 * NOTE: remocn text components are full-frame scenes (position:absolute,
 * inset:0) — sequence them, never stack them in one flow.
 */
const BeatKinetic: React.FC = () => (
  <Stage>
    <Sequence durationInFrames={75}>
      <StaggeredFadeUp
        text="Built for retention"
        fontSize={72}
        fontWeight={700}
        color="#F8FAFC"
        staggerDelay={4}
      />
    </Sequence>
    <Sequence from={75} durationInFrames={75}>
      <MarkerHighlight
        before="not "
        highlight="cheap"
        after=" looking"
        fontSize={64}
        fontWeight={600}
        baseColor="#94A3B8"
        markerColor="#38BDF8"
        highlightedTextColor="#070B14"
      />
    </Sequence>
  </Stage>
);

/** Beat 3 — slot-machine value roll over the nebula backdrop. */
const BeatStat: React.FC = () => (
  <AbsoluteFill>
    <ShaderGrainGradientNebula speed={0.5} />
    {/* SlotMachineRoll is itself a full-frame centered scene; layer the
        caption below it with absolute positioning, not document flow. */}
    <SlotMachineRoll
      to="1080×1920"
      fontSize={110}
      fontWeight={700}
      color="#F8FAFC"
    />
    <div
      style={{
        position: "absolute",
        top: "62%",
        left: 0,
        right: 0,
        textAlign: "center",
        fontFamily: "system-ui, sans-serif",
        fontSize: 34,
        color: "#94A3B8",
        letterSpacing: 6,
      }}
    >
      60 FPS PREMIUM OUTPUT
    </div>
  </AbsoluteFill>
);

export const PremiumShowcase: React.FC = () => {
  const frame = useCurrentFrame();
  const fade = interpolate(frame, [0, 12], [0, 1], {
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <Sequence durationInFrames={SEGMENT}>
        <BeatText />
      </Sequence>
      <Sequence from={SEGMENT} durationInFrames={SEGMENT}>
        <BeatKinetic />
      </Sequence>
      <Sequence from={SEGMENT * 2} durationInFrames={SEGMENT}>
        <BeatStat />
      </Sequence>
    </AbsoluteFill>
  );
};

export const SHOWCASE_DURATION = SEGMENT * 3;
