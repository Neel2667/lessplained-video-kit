# Prompt for Arena AI (Generate 10 Episodes in Cloud)

Give Arena AI access to this GitHub repository and paste this prompt:

```text
You are working inside the `lessplained-video-kit` repository for @Lessplained (https://www.youtube.com/@Lessplained).

Before generating anything, read:
- `IDENTITY.md` and `THEME.json` (modern vector style, NO 8-bit, safe zones, retention arc)
- **`PREMIUM_COMPONENTS.md`** (the 71 premium Remocn components, their usage rules, and the 125 cinematic shot recipes in `references/shotcraft/` — use these for any scene that must look high-quality, never cheap)
- `LIBRARY_INDEX.md` and `assets/catalog.json` (1,081 Remotion templates, 498 science/anatomy SVGs, 302 Lottie JSONs, 158 CC0 SFX, 8 CC0 BGM tracks)
- `src/library/ali/SKILL.md` and `src/library/ali/registry.json` (how to compose any of the 1,000 Remotion scene templates)
- `TOPICS.json`, `episodes/schema.json`, and `episodes/ep01.json`

Task:
Create 9 new, completely distinct 60-second episodes (`episodes/ep02.json` through `episodes/ep10.json`) from the unused topics in `TOPICS.json` (and mark them `used: true`).

Rules:
1. Only reference existing IDs/paths in `assets/catalog.json` (`icon`, `lottie`, `svgAsset` under `assets/science-svgs/`, `bgmFile`, `sfxId`, `layout`, `camera`, `voice`).
2. You may also compose custom Remotion scenes using components from `src/library/ali/families/` and `src/library/rve/templates/` when an episode benefits from specialized charts, isometric engineering diagrams, math/science animations, or timelines.
3. Target ~135–155 spoken words across 6 scenes spanning `0.0` to `60.0` seconds.
4. Scene 1 (`0s–5s`) MUST use `hook_reveal` with an immediate curiosity-gap hook; never repeat the same `camera` preset on adjacent scenes.
5. Final scene (`~51s–60s`) MUST use `loop_question` with a comment question, subtle like/subscribe cue, and a final line that connects seamlessly back into Scene 1's opening sentence.
6. Push/commit only the episode files & updates—GitHub Actions (`.github/workflows/render.yml`) handles Kokoro TTS + Remotion 1080x1920 @ 60fps cloud rendering.
```
