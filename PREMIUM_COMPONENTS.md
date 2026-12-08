# Premium Component Library — Master Reference

> **Read this before generating any video.** It catalogs every high-quality,
> non-cheap-looking reusable component available in this repo, where it came
> from, and the rules for composing them into studio-grade 1080x1920 @ 60fps
> episodes. Verified by actual renders (see [Validation](#validation)).

---

## 0. TL;DR — the quality stack

| Layer | Source | Where | License | Status |
|---|---|---|---|---|
| **Frame-driven motion components (71)** | [Remocn](https://remocn.dev) — "shadcn for video", 935 components total | `src/library/remocn/components/` | MIT | ✅ vendored, typechecks, rendered |
| **Remocn core libs (6)** | frame-rate / timeline / glide / caption-core / stop-motion / gsh-WebGL | `src/library/remocn/lib/` | MIT | ✅ vendored |
| **Cinematic shot recipes (125 cards)** | [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) — recipes distilled from ClickUp / Notion / Figma / Stripe product films | `references/shotcraft/shots/` | Apache-2.0 | ✅ vendored |
| **Tuned shot implementations (158 TSX)** | video-shotcraft demos + visual system fixtures | `references/shotcraft/demos/` | Apache-2.0 | ✅ vendored (copy-adapt) |
| **Quality rulebook** | video-shotcraft aesthetic rules (R/Q/S/C/P judgment cases) | `references/shotcraft/aesthetic-rules.md` | Apache-2.0 | ✅ vendored |
| **Showcase composition** | proof-of-life: 3 beats rendering real components | `src/library/remocn/Showcase.tsx` | — | ✅ rendered to PNG |

Existing repo assets (from the original kit) remain: **1,000 ali Remotion
templates**, **81 RVE components**, 498 science SVGs, 302 Lottie, 158 CC0 SFX,
8 CC0 BGM — see [LIBRARY_INDEX.md](LIBRARY_INDEX.md).

---

## 1. Golden rules (learned the hard way — do not skip)

1. **Remocn components are 30fps-native.** Their `useSceneFrame()` hook
   auto-converts to your composition fps — at 60fps timings stay identical in
   *seconds*. Never double their frame numbers yourself.
2. **They are full-frame scenes, not inline widgets.** Almost every component
   renders `position:absolute; inset:0` and centers itself. **Sequence them,
   never stack two in one flow** (they overlap at center). Layer *behind* them
   (shaders/backgrounds) or *below* them (absolutely-positioned captions at
   `top: 62%`) instead.
3. **Deterministic only.** Everything uses seeded randomness + `useCurrentFrame`
   — safe for parallel cloud rendering. Do not add `Math.random()`/`Date.now()`
   when adapting demos.
4. **Font rule:** 21 of 71 components call `@remotion/google-fonts` (needs
   network at render time — fine on GitHub Actions, blocked in this offline
   sandbox). The other **49 are font-free** and render anywhere. For offline
   renders pick from the font-free list (marked ⚡ in the catalog).
5. **Backgrounds:** we patched 6 components (`marker-highlight`,
   `shimmer-sweep`, `slot-machine-roll`, `staggered-fade-up`, `tracking-in`,
   `typewriter`) from hardcoded `background:"white"` → `transparent` so they
   compose over our dark `#070B14` brand. Components with intentional scene
   backdrops (`#fdfaf6` paper, `#0B0B0B` studio, shaders) were left as-is.
6. **Natural length matters.** Each component states its designed duration
   (table below, in 30fps frames). Budget your `<Sequence durationInFrames>`
   ≈ natural length × 2 (for 60fps). Under-budgeting clips the animation.
7. **Remotion version:** components require Remotion ≥ 4.0.542
   (`Interactive.create`); repo upgraded from 4.0.534 → **4.0.542**.

---

## 2. Remocn component catalog (71 vendored)

Import path: `src/library/remocn/components/<name>` — each exports a named
component matching its PascalCase title (e.g. `SoftBlurIn`, `CaptionKaraoke`).
Props: `text`/`fontSize`/`color`/`fontWeight`/`speed` are common; `timing`
lets you move/trim/stretch individual elements. Full prop types in each
`index.tsx`.

**Shared libs** (already wired, you generally don't import these directly):
`lib/frame-rate` (30fps timeline adapter), `lib/timeline` (pure-function
schedules + `timing` prop), `lib/glide` (sub-pixel text anti-jitter),
`lib/caption-core` (TikTok-style word grouping), `lib/stop-motion`,
`lib/gsh` (WebGL gradient engine), `lib/remocn-ui` (typewriter helpers).

**Showcase:** `npm run studio` → composition **PremiumShowcase** (9:16/60fps,
3 beats) or render stills: `npx remotion still PremiumShowcase out/x.png --frame=100`.

### How to pick (by scene role → component)

| Scene role in the 60s arc | Reach for |
|---|---|
| `hook_reveal` (0–5s) | `crash-zoom`, `impact-shake`, `soft-blur-in`, `kinetic-morph-text`, `outline-trace`, `split-word` |
| kinetic word-highlighted captions | `caption-karaoke` (colour fill), `caption-marker` (highlighter), `caption-rise`, `caption-word-pop` |
| `diagram_focus` | `exploded-view`, `flow-arrow`, `branch-tree`, `node-trail`, `neural-pulse`, `orbit-lock` |
| `stat_callout` | `rolling-number`, `stat-sequence`, `compact-stat`, `slot-machine-roll`, `bracket-focus` |
| `timeline_step` | `timeline`, `roadmap-timeline`, `three-steps`, `index-list`, `check-list` |
| `split_compare` | `animated-bar-chart`, `benchmark-race`, `leaderboard-climb`, `sankey-flow` |
| scene transitions | `whip-pan`, `push-through`, `focus-pull`, `grain-dissolve`, `wave-wipe`, `iris-wipe`, `lens-zoom`, `zoom-blur` |
| premium backdrop | `shader-mesh-gradient-aurora`, `shader-grain-gradient-nebula`, `shader-warp`, `spotlight`, `backdrop` |
| `payoff_burst` | `radial-burst`, `bloom-ring`, `confetti`, `ink-bloom`, `light-leak` |
| `loop_question` outro | `staggered-fade-up`, `marker-highlight`, `blur-out-up`, `shimmer-sweep` |

### Full catalog

### Typography & text

| Component | Natural length | What it does |
|---|---|---|
| `soft-blur-in` ⚡ | 60f @30 | Per-character fade-in with a gentle blur and upward motion. Apple's signature hero-title reveal. |
| `per-character-rise` ⚡ | 60f @30 | Letters slide up from below with no blur — crisp, deliberate, kinetic. |
| `tracking-in` ⚡ | 90f @30 | Letter-spacing collapses and blur clears with a springy motion. |
| `typewriter` ⚡ | — | Character-by-character text reveal with a deterministic blinking cursor. |
| `shimmer-sweep` ⚡ | 120f @30 | Light shine sweeps across muted text via background-clip:text. |
| `slot-machine-roll` ⚡ | 90f @30 | Vertical reel scrolls characters from one value to another. |
| `split-word` ⚡ | 126f @30 | A huge word splits open and a second word slides into the gap with a gradient band. |
| `word-stack` ⚡ | 140f @30 | Caps words stack in a tight poster, the last one swapped for a serif gradient italic. |
| `kinetic-morph-text` ⚡ | 288f @30 | Letters lift, rotate, and softly reshape into editable phrases with sampled outline trails. |
| `outline-trace` ⚡ | 75f @30 | Every glyph contour draws itself as a stroke, letter by letter, then the fill wipes up inside each letter and the stroke fades into it. |
| `marker-highlight` ⚡ | 90f @30 | Colored marker block draws behind a phrase as the text color shifts. |
| `staggered-fade-up` ⚡ | 90f @30 | Words fade in and slide up one after another with a configurable delay. |
| `spring-scale-in` ⚡ | 60f @30 | Words pop in with a soft overshoot scale, like a physical spring settling into place. |
| `blur-out-up` ⚡ | 90f @30 | Words arrive clean and depart upward with increasing blur for airy exits. |
| `focus-blur-resolve` ⚡ | 90f @30 | A premium focus pull from heavy blur to crisp text, then a soft blur-out exit. |

### Captions (TikTok-style, word-synced)

| Component | Natural length | What it does |
|---|---|---|
| `caption-karaoke` ⚡ | 279f @30 | Transcript captions where each word fills with colour left to right exactly as it is spoken, the whole phrase readable before the voice reaches it. |
| `caption-marker` ⚡ | 279f @30 | Plain captions where the words that matter get a highlighter swipe the moment they are spoken. |
| `caption-rise` ⚡ | 279f @30 | Each word slides up out of a mask at its baseline the moment it is spoken, with no bounce and no scale. |
| `caption-word-pop` ⚡ | 279f @30 | One large word at a time, each popping in on a spring the moment it is spoken. |
| `caption-typewriter` ⚡ | 279f @30 | Each word types out character by character at the pace it is spoken, with a caret that blinks while the speaker pauses. |
| `caption-highlight-box` ⚡ | 279f @30 | A solid box travels behind the word being spoken, sliding from word to word as the voice moves on. |
| `caret` ⚡ | — |  |

### Camera & movement

| Component | Natural length | What it does |
|---|---|---|
| `crash-zoom` | 105f @30 | A calm serif tease crash-zooms into a huge gradient '1 DAY.' with speed lines. |
| `dolly-zoom` ⚡ | 66f @30 | The vertigo shot: a perspective corridor with a red door stretches deeper while the subject in the center holds its exact size. |
| `parallax-depth` ⚡ | 90f @30 | A flat landscape built from depth layers trucks sideways with a gentle push-in, near layers sliding faster than far ones. |
| `macro-pan` | 180f @30 | A serif headline is revealed by a close-up pan across its glyphs, ending on a gradient. |
| `impact-shake` ⚡ | 50f @30 | Heavy content slams in from above with squash, a damped camera jolt, a two-frame RGB split and dust puffs kicking out sideways. |
| `lens-zoom` ⚡ | 112f @30 | A hard cut disguised as a lens punch-in: barrel distortion, zoom blur, chromatic split and camera shake around the splice. |
| `zoom-blur` ⚡ | 114f @30 | A depth punch-in transition that pushes the outgoing scene through the viewer while the incoming one resolves out of blur. |

### Transitions

| Component | Natural length | What it does |
|---|---|---|
| `whip-pan` ⚡ | 114f @30 | A whip-pan transition that flies both scenes through the frame in one move with velocity-based motion blur. |
| `push-through` ⚡ | 112f @30 | A dolly transition that blows the outgoing scene past the camera while the next one approaches from the depth. |
| `focus-pull` ⚡ | 114f @30 | A rack-focus transition that defocuses the outgoing scene into a bright blur and resolves the next one into focus. |
| `grain-dissolve` ⚡ | 116f @30 | A grain-gradient shader transition that disintegrates the outgoing scene into soft grainy shapes and condenses the next scene out of the noise. |
| `iris-wipe` ⚡ | 104f @30 | An old-cartoon iris closes on the subject, holds a beat as a dot, then opens on the next scene. |
| `wave-wipe` ⚡ | 116f @30 | A grain-gradient wave that sweeps up across the frame, covering the outgoing scene and revealing the next one from below. |
| `shared-axis-y` ⚡ | 90f @30 | Per-word hard-cut transition with staircase timing for sharp editorial swaps. |

### Backgrounds & shaders

| Component | Natural length | What it does |
|---|---|---|
| `shader-mesh-gradient-aurora` ⚡ | 150f @30 | Cyan and violet ribbons swirling out of a near-black sky. |
| `shader-grain-gradient-nebula` ⚡ | 150f @30 | Magenta and cyan glow blooming from the corners of deep space. |
| `shader-grain-gradient` ⚡ | 150f @30 | Grainy multi-stop gradient that drifts slowly with film-grain texture over the blend. |
| `shader-mesh-gradient` ⚡ | 150f @30 | WebGL mesh gradient backdrop driven per-frame for deterministic Remotion renders. |
| `shader-warp` ⚡ | 150f @30 | Domain-warped color field that folds and stretches like liquid. |
| `spotlight` ⚡ | — | A soft spotlight cone searches the dark stage, overshoots, and lands on the logo before the house lights lift. |
| `backdrop` ⚡ | — | Configurable full-frame background (color / gradient / image / live component) with Screen Studio-style padding and a rounded, shadowed content frame. |

### Stats & data

| Component | Natural length | What it does |
|---|---|---|
| `rolling-number` | 150f @30 | Odometer where every place rolls at its own speed, new places rising into view, settling exactly on the target value. |
| `stat-sequence` | 170f @30 | Three large stats count up in a row: 10,000+, 99.9% and 4.9. |
| `compact-stat` | 130f @30 | A big 1.2M with a blue-gradient suffix sits above a small caption on a dark ground. |
| `animated-bar-chart` ⚡ | 90f @30 | Bars spring up from the baseline in a staggered cascade. |
| `benchmark-race` | 150f @30 | Lanes race on a shared clock and Remocn finishes first, shown as 12x faster. |
| `leaderboard-climb` | 120f @30 | A launch leaderboard ranks ten products and the highlighted row climbs the table. |

### Diagrams & explainers

| Component | Natural length | What it does |
|---|---|---|
| `exploded-view` ⚡ | 70f @30 | An isometric stack of slabs springs apart with leader lines and labels, holds, then clicks back together. |
| `flow-arrow` | 155f @30 | A dotted gradient arrow zigzags upward beside a 3x growth stat. |
| `branch-tree` | 130f @30 | A tree branches from one component into many leaves, ending on 48 variants. |
| `timeline` | — | Keeps a component's schedule in a pure function of its props: named elements with a start, a length and beats, which a timing prop can move, trim or stretch one by one. |
| `roadmap-timeline` | 190f @30 | A project roadmap timeline drags bars and shows a reschedule toast. |
| `sankey-flow` | 140f @30 | Flows from several sources merge into one target block that reads 12.4k. |
| `orbit-lock` ⚡ | 78f @30 | Three moons ride tilted, shrinking orbits into a red core that bursts into a ring flash and springs the logo into place. |
| `node-trail` | 193f @30 | A prompt node trails dotted lines into a workflow graph: script, scenes, render, publish. |
| `ecosystem-constellation` ⚡ | 240f @30 | A central logo orbited by integration satellites with pulsing data lines. |
| `neural-pulse` | 230f @30 | A neural network fires a prompt through its nodes and resolves into the Remocn logo. |
| `dot-globe` | 210f @30 | A dotted globe spins up while Live in 142 countries counts in beside it. |

### Effects & set-pieces

| Component | Natural length | What it does |
|---|---|---|
| `confetti` ⚡ | — | Deterministic confetti burst for Remotion — seeded particles with gravity, spin, and flutter so every render is identical. Fire it on any frame as a celebratory overlay. |
| `ink-bloom` | 200f @30 | Ink blooms across the page and settles into the Remocn logo. |
| `radial-burst` ⚡ | 120f @30 | Sculptural ribbons twist into a tilted ring and sweep outward through contour echoes for an expressive product introduction. |
| `bloom-ring` | 126f @30 | A ring of light blooms outward from the Remocn mark and replaces the scene. |
| `light-leak` ⚡ | 120f @30 | A warm analog light leak drifts in from an edge and blows the frame out to near-white at the cut, then cools off to reveal the next scene. |
| `scan-reveal` | 142f @30 | A scan line reveals a headline over an underline with a small subtitle below. |
| `bracket-focus` | 120f @30 | Camera-viewfinder brackets focus in on a 1.8s render-time value over a dotted grid. |
| `three-steps` | 150f @30 | Three large gradient numerals light along a connecting line: Install, Compose, Render. |
| `check-list` ⚡ | 360f @30 | A handwritten checklist that writes itself out in full, then ticks and strikes through every done item, one at a time. |
| `index-list` | 130f @30 | A numbered feature index where hairline rows highlight one by one with an arrow. |
| `handwrite` | — | Handwritten text laid down letter by letter on a quantized stop-motion clock, each glyph keeping its own slant and baseline wobble. |

⚡ = font-free (renders offline, 49 of 71). Unmarked components load Google Fonts at render time (fine on GitHub Actions; blocked in this offline sandbox).

Legend: `f @30` = natural length in 30fps frames (×2 for our 60fps sequences).

---

## 3. video-shotcraft — cinematic shot recipes (125 cards + 158 demos)

**This is the "not cheap looking" secret sauce.** Each recipe card in
`references/shotcraft/shots/<category>/<name>.md` documents a shot that was
polished through multiple rework rounds against real product films
(ClickUp, Notion, Figma, Slack, Raycast, Superhuman...). A card contains:

- **意图** — why the shot exists and what it replaces
- **动效核心** — the exact motion mechanics (easing curves, log-space scaling,
  transform-origin pinning, counter-compensation layers)
- **参数表** — tuned values with "调节手感" (what changes when you tweak)
- **已知坑** — failure modes that read as fake if you get them wrong

Categories (card counts): `typography/` 22, `ui-entrance/` 21, `effects/` 15,
`transition/` 15, `opening/` 11, `interaction/` 11, `camera/` 10, `rhythm/` 8,
`outro/` 6, `data/` 5.

**Demos** in `references/shotcraft/demos/` are the tuned Remotion
implementations (30fps, deterministic, export `<NAME>_DURATION`). Copy a demo
+ its `_fixtures/` imports (`Look.tsx` = 8 palettes + type scale + stage
lighting; `Polish.tsx` = EASE table, SpeedBlur, Grain, Vignette, Backdrop;
`Brand.tsx`, `Fixtures.tsx`, `Motion.tsx`, `PageCam2D.tsx`) and re-skin for
Lessplained. Notes:

- Demos are 1920×1080-native — adapt layout for 1080×1920 (scale type up,
  restack columns → rows).
- ~14 demos need `staticFile('textures/live/*.png')` screenshots — those
  texture files were **not** vendored (they're shotcraft's own product shots);
  skip those demos or supply your own screenshots.
- 4 demos use `@remotion/motion-blur` (not installed): `DroneDiveLanding`,
  `CraneRiseReveal`, `Fracture`, `MagicianCardFlourish` — install it only if
  you adopt one.
- The demos are **reference implementations**: read the card first, then copy
  the exact easing/parameters — don't blindly import across categories.

**Quality rulebook** (read before final renders):
- `references/shotcraft/aesthetic-rules.md` — R (rhythm), Q (texture/camera/
  composition), S (sound), C (copy), P (process) judgment cases with
  self-check questions. E.g. *R2: uniform linear motion reads as cheap PPT —
  everything needs acceleration + stagger; R3: slower than you think; Q3: no
  noise-jitter; R4: ≤3 full-screen impacts per video.*
- `references/shotcraft/music-beat-sync.md`, `sound-design.md`,
  `sfx-sourcing.md` — audio polish.
- `references/shotcraft/pipeline.md`, `final-review.md` — production flow.

---

## 4. External sources — for pulling MORE components later

When the 71 vendored aren't enough, pull from these (all checked2026-12):

### Video/Remotion-native (frame-driven — safe for rendering)
| Source | What | How to get more |
|---|---|---|
| **[Remocn](https://remocn.dev)** (MIT, 935 comps) | the rest of the catalog: shaders, camera/physics shots, AI-screen sims, captions, icons, 5 full templates | `npx shadcn@latest add @remocn/<name>` (registry) or clone `github.com/Remocn/remocn` and copy from `registry/remocn/` like we did; MCP: `https://remocn.dev/mcp` (free, no key) |
| **[Remotion Elements](https://remotion.dev/elements)** (official, ~45) | captions, charts, maps, backgrounds, YouTube elements | Remotion Studio → Browse Elements |
| **[RemotionUI](https://github.com)** (~250, MIT) | scenes, transitions, data viz, device frames | `npx remotion-ui@latest add <name>` + local MCP |
| **[snapcn](https://snapcn.dev)** (62 free) | product-demo shots: screen recordings, phone/laptop frames, cursors, terminals | `npx shadcn@latest add @snapcn/<name>` (Pro tier paid) |
| **[video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft)** (Apache-2.0) | new shot cards/demos | `git pull` the repo — already vendored here |
| **[reactvideoeditor/remotion-templates](https://github.com/reactvideoeditor/remotion-templates)** (81) | charts, transitions, logo reveals | already vendored as `src/library/rve/` |
| **[ali-abassi/remotion-templates](https://github.com/ali-abassi/remotion-templates)** (1,000) | 100 families incl. science/math/isometric | already vendored as `src/library/ali/` |
| **[RenderComp free](https://github.com/RenderComp/free-remotion-templates)** (50, MIT) | logo reveals, titles, loops | clone repo, copy `src/components/` |
| **[Onda](https://github.com)** (70 comps + 18 transitions, MIT) | general Remotion library | npm / GitHub |
| **[cliphou.se](https://github.com)** (MIT-0) | editable text/color templates | clone |
| **[HyperFrames](https://github.com/heygen-com)** (Apache-2.0, ~450 blocks) | HTML/GSAP-based alternative renderer — only if leaving Remotion | GitHub |

### Web motion libraries (adapt the *design*, re-implement frame-driven)
These are **browser-time** libraries (hover/scroll/WAAPI) — they do NOT render
correctly in Remotion as-is. Use them as design references or port patterns:

| Source | What | Notes |
|---|---|---|
| **[React Bits](https://reactbits.dev)** (215 free, MIT+CommonsClause) | SplitText, BlurText, DecryptText, Aurora/Silk/LiquidChrome shaders, SpotlightCard, ParticleText | registry: `npx shadcn@latest add @react-bits/<Name>-TS-TW`; port easing/look to `useCurrentFrame` |
| **[21st.dev](https://21st.dev)** (12,000+) | marketplace of 45+ motion libraries (Aceternity 89, Magic UI 64, Kokonut 61, Motion Primitives 39...) | browse live previews, copy TSX, re-implement frame-driven |
| **[Motion / Framer Motion](https://motion.dev)** (MIT core) | springs, layout, gestures — `npm i motion`, import `motion/react` | time-based: use for *reference values* (spring configs, easings); Motion+ (€299) has 570 examples incl. splitText/Ticker |
| **[GSAP](https://gsap.com)** (free since Apr 2025 incl. SplitText, MorphSVG, ScrollTrigger) | `npm i gsap` — all formerly-paid plugins now free | in Remotion, drive via `gsap.timeline({paused:true}).progress(frame/fps)` — never let it self-run |
| **[lucide-react](https://lucide.dev)** (ISC) | 1,500+ icons | already a dependency |
| **[Fancy Components](https://21st.dev/@danielpetho/library/fancy-components)** (35, MIT) | Number Ticker, Letter Swap, Breathing Text, Image Trail | copy-paste TSX |
| **Evil Charts / cult ui / SmoothUI / Eldora UI** (21st.dev) | animated charts & micro-interactions | browse 21st.dev/community/libraries |

### Audio/asset upgrades (when video needs more than the kit ships)
- **React Bits Sound Lab** — 200 UI/video sounds (tune + install WAV/MP3).
- **Freesound** — SFX search; video-shotcraft has download tools in its repo.
- **LottieFiles** — more Lottie JSONs beyond the 302 vendored.

---

## 5. Validation (2026-12-08)

- `npx tsc --noEmit` → **0 errors** (71 components + 6 libs + showcase).
- `npx remotion bundle` → builds clean.
- Rendered stills with headless Chromium (`@sparticuz/chromium`):
  - beat 1 `frame=100` — WebGL aurora shader + SoftBlurIn title ✅
  - beat 2 `frame=220/290` — StaggeredFadeUp + MarkerHighlight on dark ✅
  - beat 3 `frame=420` — Nebula grain shader + SlotMachineRoll ✅
- Known offline limitation: Google-Fonts components time out in this sandbox
  (fonts.gstatic.com blocked); GitHub Actions renders have network access.

## 6. License compliance

- Remocn → **MIT** (vendored with copyright retained in file headers; see
  `src/library/remocn/`).
- video-shotcraft → **Apache-2.0** (`references/shotcraft/LICENSE-video-shotcraft`,
  attribution in `references/shotcraft/shots/ATTRIBUTION.md`).
- @paper-design/shaders → **Apache-2.0** (npm dependency).
- GSAP/React Bits/Motion etc. NOT vendored — licenses noted above apply if
  pulled later.
