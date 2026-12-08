# Lessplained Video Kit (`1080x1920 @ 60fps`)

A massive, GitHub-ready **Remotion + Kokoro TTS + CC0 Audio/SVG/Lottie** video library built for **[@Lessplained](https://www.youtube.com/@Lessplained)** and cloud rendering (GitHub Actions or Arena/cloud runners—no local rendering required).

## Library Inventory (See [LIBRARY_INDEX.md](LIBRARY_INDEX.md) · [PREMIUM_COMPONENTS.md](PREMIUM_COMPONENTS.md))
- **`src/library/remocn/`** — **71 premium frame-driven motion components** + 6 core libs ([Remocn](https://remocn.dev), MIT): cinematic text reveals, word-synced captions, camera moves, shader backgrounds, transitions, stats, diagrams — curated for high-quality vertical explainers (see **PREMIUM_COMPONENTS.md** for the catalog & usage rules)
- **`references/shotcraft/`** — **125 cinematic shot recipe cards + 158 tuned Remotion demos + aesthetic rulebook** (video-shotcraft, Apache-2.0): motion recipes distilled from ClickUp/Notion/Figma product films — the "never cheap-looking" quality layer
- **`src/library/ali/`** — **1,000 Remotion templates across 100 families** (`ali-abassi/remotion-templates`, MIT)
- **`src/library/rve/`** — **81 standalone Remotion motion components** (`reactvideoeditor/remotion-templates`)
- **`assets/science-svgs/`** — **498 scientific, chemistry, hardware & human physiology SVGs** (`duerrsimon/bioicons`, CC0/MIT/BSD)
- **`assets/lottie/`** — **302 MIT Lottie JSON animations** (`useAnimations/react-useanimations`)
- **`assets/icons/` + `lucide-react`** — **1,500+ Lucide vector icons**
- **`assets/sfx/`** — **158 CC0 48kHz WAV sound effects + sync metadata** (`wyzowl/sfx-kit`)
- **`assets/bgm/`** — **8 CC0 loopable music beds** (`soundza/soundkit`)
- **`assets/brand/logo.png`** — Official `@Lessplained` YouTube avatar
- **`IDENTITY.md`, `THEME.json`, `TOPICS.json`** — Complete brand rules & non-repeating topic bank
- **`.github/workflows/render.yml`** — Cloud render workflow (Kokoro TTS + Remotion + FFmpeg -> `.mp4` artifacts)

## Bulk Cloud Workflow
1. Push this folder as its own GitHub repository.
2. Give the repo to Arena (or Claude Code) with [PROMPT_FOR_ARENA.md](PROMPT_FOR_ARENA.md) to generate episodes.
3. Run the **Render Lessplained Episodes** workflow in GitHub Actions (or `python3 scripts/cloud_batch_render.py --all` in the cloud) to synthesize Kokoro voiceovers and render `1080x1920 @ 60fps` `.mp4` videos into `public/`.
