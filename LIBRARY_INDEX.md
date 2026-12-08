# Lessplained Component & Asset Library Index

This kit combines multiple open-source libraries into one GitHub-ready repository so AI coding agents can generate studio-grade vertical explainers in bulk without inventing animations or sounds from scratch.

## 0. Premium Layer (start here — see [PREMIUM_COMPONENTS.md](PREMIUM_COMPONENTS.md))
- **`src/library/remocn/`** — **71 curated Remocn components** (MIT, frame-driven, deterministic, 30fps-timeline auto-adapts to 60fps) across 10 tiers: typography, word-synced captions, camera, transitions, WebGL shader backgrounds, stats, diagrams, effects + `Showcase.tsx` (renderable proof composition)
- **`references/shotcraft/`** — **125 shot recipe cards** (exact easing/params/pitfalls per shot), **158 tuned demo TSX** + visual-system fixtures (`Look`/`Polish`/`Brand`), and the **aesthetic rulebook** (rhythm/texture/sound/copy judgment cases) — Apache-2.0
- **Remotion 4.0.542** (upgraded — required by Remocn's `Interactive.create`)

## 1. Remotion Motion-Graphics Libraries (`1,081` Components)
- **`src/library/ali/` (`100` families, `1,000` templates)** — from `ali-abassi/remotion-templates`
  - Includes `science-visuals.tsx`, `math-visuals.tsx`, `isometric-scenes.tsx`, `explainer-diagrams.tsx`, `timeline-history.tsx`, `kinetic-typography.tsx`, `chart-animations.tsx`, `data-viz.tsx`, `infographics.tsx`, `stats-counters.tsx`, `particle-systems.tsx`, `network-graphs.tsx`, `process-flows.tsx`, `map-journeys.tsx`, `abstract-geometry.tsx`, `transitions.tsx`, `social-reels.tsx`, `channel-intros.tsx`, `outro-endcards.tsx`, `logo-stings.tsx`, `lower-thirds.tsx`, `3d-device-stages.tsx`, and 78 more.
  - Full searchable index: `src/library/ali/registry.json` and `src/library/ali/SKILL.md`.
- **`src/library/rve/` (`81` standalone components)** — from `reactvideoeditor/remotion-templates`
  - Includes `area-chart.tsx`, `pie-chart.tsx`, `donut-chart.tsx`, `line-chart.tsx`, `comparison-chart.tsx`, `stat-counter.tsx`, `whip-pan.tsx`, `zoom-through.tsx`, `parallax-pan.tsx`, `ken-burns.tsx`, `camera-shake.tsx`, `subscribe-reminder.tsx`, `notification-pop.tsx`, `typewriter-subtitle.tsx`, `popping-text.tsx`, `text-highlight.tsx`, `liquid-wave.tsx`, `particle-explosion.tsx`, etc.
- **`src/components/`** — `@Lessplained`'s core 9:16 wrapper components (`BrandOverlay`, `CameraRig`, `HeroVisual`, `KineticCaptions`, `MidrollSubscribePill`, `HookScene`, `DiagramScene`, `CompareScene`, `StatScene`, `PayoffScene`, `LoopOutro`).

## 2. Vector Illustrations & Animated Icons
- **`assets/science-svgs/` (`498` CC0/MIT/BSD SVGs)** — from `duerrsimon/bioicons`
  - Categories: `Human_physiology`, `Chemistry`, `Lab_apparatus`, `Computer_hardware`, `Machine_Learning`, `Nanotechnology`, `Genetics`, `Microbiology`, `Safety_symbols`, `Scientific_graphs`, `Imaging`, `General_items`, `Animals`, `Viruses`, etc.
  - Use any relative path via `scene.svgAsset` (e.g., `"Chemistry/..."` or `"Human_physiology/..."`).
- **`assets/lottie/` (`302` MIT Lottie JSONs)** — from `useAnimations/react-useanimations`
  - Use any filename stem via `scene.lottie`.
- **`assets/icons/` (`32` SVGs) + `lucide-react` (`1,500+` React icons)** — from `lucide-icons/lucide`.

## 3. Royalty-Free CC0 Audio
- **`assets/sfx/` (`158` CC0 48kHz WAVs + `sounds.json` sync metadata)** — from `wyzowl/sfx-kit`
- **`assets/bgm/` (`8` CC0 loopable music beds)** — from `soundza/soundkit` (`curious_science.mp3`, `hidden_tech.mp3`, `weird_history.mp3`, `human_mind.mp3`, `upbeat_discovery.mp3`, `warm_story.mp3`, `bright_explainer.mp3`, `calm_focus.mp3`).
