#!/usr/bin/env python3
"""Generate the HyperFrames project for ep09-v2 from the TTS props (audio-first timing).

Emits static HTML: index.html (root + media), compositions/{ambience,7 scenes,captions}.html.
Every visual event is anchored to a voice word, an SFX hit, a scene cut or the narration clock.
"""
import json
import math
import shutil
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent          # hf-ep09/
PROPS = ROOT.parent / "out" / "ep09v2_props.json"
SFX_SRC = ROOT.parent / "assets" / "sfx"
FPS = 30
W, H = 1080, 1920

props = json.loads(PROPS.read_text(encoding="utf-8"))
scenes = props["scenes"]
SC = {s["id"]: s for s in scenes}

WORDS = []
for sc in scenes:
    for wt in sc["wordTimings"]:
        WORDS.append({**wt, "scene": sc["id"]})


def w_(text, scene=None, occ=0):
    """Absolute start time of a spoken word (stripped of punctuation)."""
    hits = [
        w for w in WORDS
        if w["word"].strip(".,!?;:'\"").lower() == text.lower()
        and (scene is None or w["scene"] == scene)
    ]
    if not hits:
        raise SystemExit(f"word anchor not found: {text!r} scene={scene}")
    return hits[occ]["start"]


def peak_of(path):
    with wave.open(str(path)) as wf:
        sr, n, ch, sw = wf.getframerate(), wf.getnframes(), wf.getnchannels(), wf.getsampwidth()
        raw = wf.readframes(n)
    arr = np.frombuffer(raw, dtype="<i2" if sw == 2 else "<i4")
    if ch > 1:
        arr = arr.reshape(-1, ch).mean(axis=1)
    idx = int(np.argmax(np.abs(arr)))
    return idx / sr, n / sr


# ---------------------------------------------------------------- SFX map
# picture time -> (file, volume). placement = picture - peak + 1 frame.
CUT_T = [SC[s]["start"] for s in [x["id"] for x in scenes][1:]]
CUT_FILES = [
    "whooshes/whoosh-fast-medium.wav",
    "whooshes/whoosh-fast-soft.wav",
    "whooshes/whoosh-medium-hard.wav",
    "swishes-and-zips/swish-hard.wav",
    "whooshes/whoosh-fast-medium.wav",   # take-rotated pair differs by cut context
    "whooshes/whoosh-slow-medium.wav",
]

SFX = []  # (picture_t, rel_file, volume)
for t, f in zip(CUT_T, CUT_FILES):
    SFX.append((t, f, 0.45))
SFX += [
    (0.02, "whooshes/whoosh-fast-soft.wav", 0.4),          # film opens already moving
    (w_("forty", "hook"), "pops/pop-large-in.wav", 0.5),   # counter slams on the word
    (w_("broken", "broken_eyes"), "notifications/notification-attention-clear.wav", 0.42),
    (w_("Right", "broken_eyes"), "whooshes/whoosh-fast-soft.wav", 0.4),  # layout whip A->B
    (w_("stitches", "stitch"), "swishes-and-zips/zip-in-medium.wav", 0.5),
    (w_("saccadic", "name") + 0.85, "impacts/impact-medium-firm.wav", 0.5),  # title land
    (w_("saccadic", "name") + 0.85, "interface/click-snap-medium.wav", 0.35),
    (w_("forty", "forty"), "pops/pop-large-in.wav", 0.55),  # counter lands 40:00
    (w_("forty", "forty"), "shimmers/shimmer-long-soft.wav", 0.3),
    (SC["guess"]["start"] + 0.1, "risers-and-fallers/faller-1s-soft.wav", 0.4),  # world falls
    (w_("guess", "guess") - 1.1, "risers-and-fallers/riser-1s-strong.wav", 0.45),  # riser INTO
    (w_("guess", "guess"), "impacts/impact-deep-firm.wav", 0.55),                  # the payoff
    (w_("blink", "loop"), "swishes-and-zips/swish-soft.wav", 0.45),   # eyelid closes
    (w_("Follow", "loop"), "pops/pop-medium-in.wav", 0.5),            # follow pill
]

# ------------------------------------------------------------ caption groups
MAX_WORDS = 3  # high energy


def build_groups():
    groups, cur = [], []
    for i, w in enumerate(WORDS):
        if cur:
            gap = w["start"] - cur[-1]["end"]
            if gap >= 0.15 or len(cur) >= MAX_WORDS or w["scene"] != cur[-1]["scene"]:
                groups.append(cur)
                cur = []
        cur.append({**w, "gi": i})
    if cur:
        groups.append(cur)
    return groups


GROUPS = build_groups()

# ---------------------------------------------------------------- helpers
def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def js_num(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def caption_html():
    out = []
    for gi, g in enumerate(GROUPS):
        start = max(0.12, g[0]["start"] - 0.04)
        end = g[-1]["end"] + 0.14
        dur = end - start
        spans = []
        for w in g:
            em = " em" if w["word"].strip(".,!?;:'\"").lower() in {
                "forty", "broken", "black", "saccadic", "masking", "guess",
                "blink", "follow", "deletes", "never", "stitches",
            } else ""
            spans.append(
                f'<span id="cw{w["gi"]}" class="w{em}">{esc(w["word"])}</span>'
            )
        out.append(
            f'      <div id="cg{gi}" class="clip g" data-start="{js_num(start)}" '
            f'data-duration="{js_num(dur)}" data-track-index="0">'
            f'{" ".join(spans)}</div>'
        )
    return "\n".join(out)


def caption_js():
    lines = []
    # entrances: land on the word (absolute times; caption tl == composition-wide)
    for gi, g in enumerate(GROUPS):
        end = g[-1]["end"] + 0.14
        for w in g:
            i = w["gi"]
            lines.append(
                f'tl.fromTo("#cw{i}",{{opacity:0,filter:"blur(6px)"}},'
                f'{{opacity:1,filter:"blur(0px)",duration:0.13,ease:"power3.out"}},{js_num(w["start"])});'
            )
            lines.append(
                f'tl.fromTo("#cw{i}",{{scale:1}},{{scale:1.14,duration:0.1,ease:"back.out(2)",immediateRender:false}},{js_num(w["start"])});'
            )
            lines.append(
                f'tl.fromTo("#cw{i}",{{scale:1.14}},{{scale:1,duration:0.18,ease:"power2.out",immediateRender:false}},{js_num(w["start"] + 0.24)});'
            )
        # hard kill of the group
        lines.append(
            f'tl.to("#cg{gi}",{{opacity:0,duration:0.12,ease:"power2.in"}},{js_num(end - 0.12)});'
        )
        lines.append(
            f'tl.set("#cg{gi}",{{opacity:0}},{js_num(end)});'
        )
    return "\n".join("      " + ln for ln in lines)


# ---------------------------------------------------------------- ambience
def ambience_html():
    motes = []
    for i in range(16):
        x = 60 + (i * 137) % 960
        y = 120 + (i * 251) % 1680
        r = 5 + (i % 4) * 3
        col = "var(--cyan)" if i % 2 == 0 else "var(--violet)"
        motes.append(
            f'<div id="m{i}" class="clip mote" data-start="0" data-duration="60" '
            f'style="left:{x}px;top:{y}px;width:{r}px;height:{r}px;background:{col}"></div>'
        )
    # accent tints per scene (crossfade at cuts, colour flood)
    accents = {"hook": "#38BDF8", "broken_eyes": "#38BDF8", "stitch": "#F8FAFC",
               "name": "#A855F7", "forty": "#F59E0B", "guess": "#A855F7", "loop": "#38BDF8"}
    tints = []
    order = [s["id"] for s in scenes]
    for k, sid in enumerate(order):
        st = SC[sid]["start"]
        en = SC[sid]["end"]
        prev = order[k - 1] if k else None
        fade_in = 0.0 if not prev else 0.4
        start_t = 0.0 if not prev else st - 0.15
        vis0 = 0.0 if not prev else 0.0
        tints.append(
            f'<div id="tint-{sid}" class="clip tint" data-start="{js_num(start_t)}" '
            f'data-duration="{js_num(en - start_t + (0.0 if k == len(order)-1 else 0.4))}" '
            f'style="background:radial-gradient(ellipse at 50% 38%, {accents[sid]}22, transparent 72%)"></div>'
        )
    kicks = sorted(set(
        [t for t, _, _ in SFX] + CUT_T
        + [SC[s]["start"] for s in SC]
        + [SC[s]["end"] - 0.02 for s in SC]
    ))

    kick_js = "\n".join(
        f'      tl.fromTo("#kick",{{scale:0.5,opacity:0.5}},{{scale:1.7,opacity:0,duration:0.42,ease:"expo.out",immediateRender:false}},{js_num(t)});'
        for t in kicks if t > 0.05
    )
    tint_js = []
    for k, sid in enumerate(order):
        st = SC[sid]["start"]
        if k:
            tint_js.append(
                f'      tl.to("#tint-{order[k-1]}",{{opacity:0,duration:0.4,ease:"power2.inOut"}},{js_num(st - 0.15)});'
            )
            tint_js.append(
                f'      tl.fromTo("#tint-{sid}",{{opacity:0}},{{opacity:1,duration:0.4,ease:"power2.inOut"}},{js_num(st - 0.15)});'
            )
        else:
            tint_js.append(f'      tl.set("#tint-{sid}",{{opacity:1}},0);')
    # first tint visible from 0: set opacity via fromTo at 0
    tint_js[0] = f'      tl.fromTo("#tint-{order[0]}",{{opacity:0}},{{opacity:1,duration:0.01}},0);'

    mote_js = []
    for i in range(16):
        dx = math.sin(i * 2.4) * 140
        dy = math.cos(i * 1.7) * 180 - 60
        mote_js.append(
            f'      tl.fromTo("#m{i}",{{x:0,y:0}},{{x:{dx:.0f},y:{dy:.0f},duration:60,ease:"none"}},0);'
        )
        mote_js.append(
            f'      tl.fromTo("#m{i}",{{opacity:0.25}},{{opacity:0.75,duration:{3 + i % 5},ease:"sine.inOut",yoyo:true,repeat:{120 // (3 + i % 5)},immediateRender:false}},{(i * 0.7) % 4:.1f});'
        )

    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    .glow {{ position: absolute; border-radius: 50%; filter: blur(130px); opacity: 0.5; }}
    #glowA {{ width: 900px; height: 900px; left: -240px; top: 40px; background: radial-gradient(circle, #38BDF866, transparent 70%); }}
    #glowB {{ width: 980px; height: 980px; right: -300px; bottom: 120px; background: radial-gradient(circle, #A855F766, transparent 70%); }}
    #grid {{ position: absolute; inset: -180px;
      background-image: linear-gradient(rgba(148,163,184,.08) 2px, transparent 2px), linear-gradient(90deg, rgba(148,163,184,.08) 2px, transparent 2px);
      background-size: 96px 96px;
      -webkit-mask-image: radial-gradient(ellipse at 50% 45%, black 28%, transparent 74%); }}
    .mote {{ position: absolute; border-radius: 50%; opacity: .4; }}
    #scan {{ position: absolute; left: 0; top: 0; width: 100%; height: 220px;
      background: linear-gradient(180deg, transparent, rgba(56,189,248,.10), transparent); opacity: .8; }}
    #kick {{ position: absolute; left: 50%; top: 40%; width: 640px; height: 640px; margin: -320px 0 0 -320px;
      border-radius: 50%; border: 4px solid rgba(248,250,252,.6); opacity: 0; }}
    .tint {{ position: absolute; inset: 0; opacity: 0; }}
    #vig {{ position: absolute; inset: 0; box-shadow: inset 0 0 260px rgba(0,0,0,.68); pointer-events: none; }}
  </style>
  <div id="root" data-composition-id="ambience" data-width="{W}" data-height="{H}">
    <div id="glowA" class="clip glow" data-start="0" data-duration="60"></div>
    <div id="glowB" class="clip glow" data-start="0" data-duration="60"></div>
    <div id="grid" class="clip" data-start="0" data-duration="60"></div>
{chr(10).join('    ' + m for m in motes)}
    <div id="scan" class="clip" data-start="0" data-duration="60"></div>
{chr(10).join('    ' + t for t in tints)}
    <div id="kick" class="clip" data-start="0" data-duration="60"></div>
    <div id="vig" class="clip" data-start="0" data-duration="60"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#glowA", {{ x: 0, y: 0 }}, {{ x: 90, y: 130, duration: 30, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
    tl.fromTo("#glowB", {{ x: 0, y: 0 }}, {{ x: -100, y: -70, duration: 30, ease: "sine.inOut", yoyo: true, repeat: 1 }}, 0);
    tl.fromTo("#grid", {{ x: -40, y: 30 }}, {{ x: 60, y: -50, duration: 60, ease: "sine.inOut" }}, 0);
    tl.fromTo("#scan", {{ y: -260 }}, {{ y: 2100, duration: 4, ease: "none", repeat: 14 }}, 0);
{chr(10).join(mote_js)}
{chr(10).join(tint_js)}
{kick_js}
    window.__timelines["ambience"] = tl;
    tl.seek(0);
  </script>
</template>
"""


# ---------------------------------------------------------------- scenes
def scene_wrap(cid, body_css, body_html, js_lines):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    {body_css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
    <div id="{cid}-cam">
      <div id="{cid}-punch">
{body_html}
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join('    ' + l for l in js_lines)}
    window.__timelines["{cid}"] = tl;
    tl.seek(0);
  </script>
</template>
"""


def drift(cid, dur, x0, y0, x1, y1, s0, s1, r0=0, r1=0):
    """Base camera drift (outer) + returns js lines."""
    return [
        f'tl.fromTo("#{cid}-cam", {{scale:{s0},x:{x0},y:{y0},rotate:{r0}}}, '
        f'{{scale:{s1},x:{x1},y:{y1},rotate:{r1},duration:{js_num(dur)},ease:"none"}}, 0);'
    ]


def punch(cid, t, amt=1.07, hold=0.45):
    return [
        f'tl.fromTo("#{cid}-punch", {{scale:1}}, {{scale:{amt},duration:0.15,ease:"power3.out",immediateRender:false}},{js_num(t)});',
        f'tl.fromTo("#{cid}-punch", {{scale:{amt}}}, {{scale:1,duration:{hold},ease:"power2.inOut",immediateRender:false}},{js_num(t + 0.15)});',
    ]


def _vars(d):
    out = []
    for k, v in d.items():
        if isinstance(v, str):
            out.append(f'{k}:"{v}"')
        else:
            out.append(f"{k}:{v}")
    return ",".join(out)


def fx(cid, el, t, dur, frm, to, ease="power3.out", ir=False):
    """fromTo on an inner .fx element. ir=False: from-state in CSS (seek-safe)."""
    f = _vars(frm)
    tt = _vars(to)
    irr = ",immediateRender:false" if not ir else ""
    return f'tl.fromTo("#{el}", {{{f}}}, {{{tt},duration:{js_num(dur)},ease:"{ease}"{irr}}},{js_num(t)});'


def clip(cid, el_id, start, dur, inner, cls="el", style=""):
    st = f' style="{style}"' if style else ""
    return (
        f'<div id="{el_id}" class="clip {cls}" data-start="{js_num(start)}" '
        f'data-duration="{js_num(dur)}"{st}><div class="fx" id="{el_id}-fx">{inner}</div></div>'
    )


def letters(text, prefix):
    out = []
    for i, ch in enumerate(text):
        c = "&nbsp;" if ch == " " else esc(ch)
        out.append(f'<span id="{prefix}{i}" class="lt">{c}</span>')
    return "".join(out)


def scene_hook():
    cid = "sc-hook"
    d = SC["hook"]["end"] - SC["hook"]["start"]
    t_forty = w_("forty", "hook")
    t_sixty = w_("sixty", "hook")
    css = """
    .hero { position: absolute; left: 0; right: 0; top: 430px; text-align: center; }
    #hk-h1 { font-family: 'Archivo Black', Inter, sans-serif; font-size: 116px; line-height: .95; letter-spacing: -2px; color: var(--ink); text-shadow: 0 0 60px rgba(56,189,248,.35); }
    #hk-h1 .cy { color: var(--cyan); }
    #hk-sub { margin-top: 26px; font-size: 52px; font-weight: 900; letter-spacing: 6px; color: var(--muted); text-transform: uppercase; }
    #hk-clock { position: absolute; left: 50%; top: 350px; width: 760px; height: 760px; margin-left: -380px; opacity: .28; }
    #hk-count { position: absolute; left: 50%; top: 840px; transform: translateX(-50%);
      font-family: 'Space Mono', monospace; font-size: 96px; font-weight: 700; color: var(--amber);
      background: rgba(7,11,20,.72); border: 3px solid rgba(245,158,11,.55); border-radius: 18px; padding: 10px 34px; }
    #hk-stamp { position: absolute; left: 50%; top: 780px; transform: translate(-50%,0) rotate(-7deg);
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 84px; color: #FF5A6E; border: 8px solid #FF5A6E;
      padding: 6px 30px; border-radius: 14px; letter-spacing: 4px; }
    """
    html = f"""
      <svg id="hk-clock" class="clip" data-start="0" data-duration="{js_num(d)}" viewBox="0 0 200 200">
        <circle cx="100" cy="100" r="94" fill="none" stroke="#94A3B8" stroke-width="3"/>
        <g stroke="#94A3B8" stroke-width="3">
          <line x1="100" y1="10" x2="100" y2="26"/><line x1="100" y1="174" x2="100" y2="190"/>
          <line x1="10" y1="100" x2="26" y2="100"/><line x1="174" y1="100" x2="190" y2="100"/>
        </g>
        <line id="hk-h1hand" x1="100" y1="100" x2="100" y2="34" stroke="#F8FAFC" stroke-width="7" stroke-linecap="round"/>
        <line id="hk-mhand" x1="100" y1="100" x2="164" y2="100" stroke="#38BDF8" stroke-width="5" stroke-linecap="round"/>
        <circle cx="100" cy="100" r="8" fill="#38BDF8"/>
      </svg>
      <div id="hk-hero" class="hero clip" data-start="0" data-duration="{js_num(d)}">
        <div id="hk-h1"><span class="cy">40</span> MINUTES</div>
        <div id="hk-sub" style="opacity:0">of sight — deleted daily</div>
      </div>
      <div id="hk-count" class="clip" data-layout-allow-overlap data-start="0" data-duration="{js_num(d)}"><div class="fx" id="hk-count-fx">40:00</div></div>
      <div id="hk-stamp" class="clip" data-start="{js_num(t_forty + 0.1)}" data-duration="{js_num(d - t_forty - 0.1)}"><div class="fx" id="hk-stamp-fx" style="opacity:0">DELETED</div></div>
    """
    js = drift(cid, d, 0, 16, -14, -10, 1.13, 1.02, -1.4, 1.2)
    js += [
        f'tl.fromTo("#{cid}-cam", {{scale:1.13}}, {{scale:1.02,duration:{js_num(d)},ease:"none"}}, 0);' if False else "",
        'tl.fromTo("#hk-h1hand", {rotate:0, transformOrigin:"100px 100px"}, {rotate:1080, duration:%s, ease:"none"}, 0);' % js_num(d),
        'tl.fromTo("#hk-mhand", {rotate:0, transformOrigin:"100px 100px"}, {rotate:180, duration:%s, ease:"none"}, 0);' % js_num(d),
        fx(cid, "hk-hero-fx", 0.0, 0.3, {"opacity": 0, "filter": "blur(10px)"}, {"opacity": 1, "filter": "blur(0px)"}),
        fx(cid, "hk-sub-fx", w_("sight", "hook"), 0.25, {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}),
        # counter rips down 40:00 -> 00:00 landing on the word "forty"
        'tl.fromTo("#hk-count", {opacity:0, scale:1.3}, {opacity:1, scale:1, duration:0.3, ease:"back.out(2)"}, 0.15);',
        f'const c1={{}}; tl.fromTo(c1, {{v:2400}}, {{v:0, duration:{js_num(max(0.4, t_forty - 0.55))}, ease:"power2.in", '
        f'onUpdate: () => {{ const s=Math.max(0,Math.round(c1.v)); document.getElementById("hk-count-fx").textContent = '
        f'String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0"); }} }}, 0.55);',
        fx(cid, "hk-count-fx", t_forty, 0.18, {"scale": 1}, {"scale": 1.18}, "power4.out"),
        fx(cid, "hk-count-fx", t_forty + 0.18, 0.4, {"scale": 1.18}, {"scale": 1}, "power2.inOut"),
        fx(cid, "hk-stamp-fx", t_forty + 0.1, 0.22, {"opacity": 0, "scale": 2.4, "rotate": -14},
           {"opacity": 1, "scale": 1, "rotate": -7}, "power4.out"),
    ]
    js += punch(cid, t_sixty, 1.08)
    js += punch(cid, t_forty, 1.10)
    js += punch(cid, SC["hook"]["end"] - 0.5, 1.06, 0.35)
    js = [l for l in js if l]
    return scene_wrap(cid, css, html, js)


def scene_broken():
    cid = "sc-broken"
    st, en = SC["broken_eyes"]["start"], SC["broken_eyes"]["end"]
    d = en - st
    t_right = w_("Right", "broken_eyes") - st
    t_broken = w_("broken", "broken_eyes") - st
    _bl, _t, _k = [], t_right + 0.45, 0
    while _t < d - 0.4:
        _t += 0.30 if _k % 3 else 0.34
        if _t >= d - 0.4:
            break
        _bl.append(_t)
        _k += 1
    n_sac = _k
    css = """
    #be-eye { position: absolute; left: 50%; top: 420px; width: 640px; height: 640px; margin-left: -320px; }
    #be-stamp { position: absolute; left: 50%; top: 790px; transform: translateX(-50%) rotate(-5deg);
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 76px; color: #FF5A6E; border: 7px solid #FF5A6E;
      padding: 4px 26px; border-radius: 12px; letter-spacing: 3px; }
    #be-feed { position: absolute; left: 150px; top: 380px; width: 780px; height: 900px;
      background: #0B1220; border: 4px solid #334155; border-radius: 26px; overflow: hidden; }
    #be-feed .bar { position: absolute; left: 0; top: 0; width: 100%; height: 64px; background: #111A2E;
      display: flex; align-items: center; padding: 0 24px; gap: 14px; font: 700 30px Inter; color: #94A3B8; letter-spacing: 4px; }
    #be-dot { width: 20px; height: 20px; border-radius: 50%; background: #FF5A6E; }
    #be-scene { position: absolute; left: 0; top: 64px; width: 100%; bottom: 0;
      background: linear-gradient(160deg, #123 0%, #1b4 30%, #2674d8 65%, #7c3aed 100%); }
    #be-sun { position: absolute; right: 90px; top: 90px; width: 130px; height: 130px; border-radius: 50%; background: #FDE68A; }
    #be-hill { position: absolute; left: -60px; bottom: -140px; width: 620px; height: 420px; border-radius: 50%; background: #065F46; }
    #be-black { position: absolute; left: 0; top: 64px; width: 100%; bottom: 0; background: #000; opacity: 0; }
    #be-meter { position: absolute; right: 30px; top: 100px; width: 46px; bottom: 40px; display: flex; flex-direction: column-reverse; gap: 10px; }
    .be-mb { width: 100%; height: 34px; background: #38BDF8; border-radius: 6px; opacity: .25; }
    #be-sac { position: absolute; left: 30px; bottom: 36px; font: 900 44px Inter; color: #F8FAFC; letter-spacing: 2px; }
    """
    html = f"""
      <div id="be-eye" class="clip" data-start="0" data-duration="{js_num(t_right + 0.3)}">
        <div class="fx" id="be-eye-fx" style="position:absolute;inset:0">
          <svg viewBox="0 0 400 400" style="width:100%;height:100%">
            <ellipse cx="200" cy="200" rx="190" ry="130" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="6"/>
            <g id="be-ball">
              <circle cx="200" cy="200" r="86" fill="#38BDF8"/>
              <circle cx="200" cy="200" r="52" fill="#0F172A"/>
              <circle cx="226" cy="174" r="16" fill="#F8FAFC"/>
            </g>
            <path d="M40 300 Q200 380 360 300" fill="none" stroke="#94A3B8" stroke-width="10" stroke-linecap="round"/>
          </svg>
        </div>
      </div>
      <div id="be-stamp" class="clip" data-layout-allow-overlap data-start="{js_num(t_broken - 0.03)}" data-duration="{js_num(t_right - t_broken + 0.5)}"><div class="fx" id="be-stamp-fx" style="opacity:0">BROKEN</div></div>
      <div id="be-feed" class="clip" data-start="{js_num(t_right)}" data-duration="{js_num(d - t_right)}">
        <div class="fx" id="be-feed-fx" style="position:absolute;inset:0">
          <div class="bar"><span id="be-dot"></span> LIVE FEED <span style="margin-left:auto" id="be-sacn">SACCADE {n_sac}</span></div>
          <div id="be-scene"><div id="be-sun"></div><div id="be-hill"></div></div>
          <div id="be-black"></div>
          <div id="be-meter">
            <div class="be-mb" id="bmb0"></div><div class="be-mb" id="bmb1"></div><div class="be-mb" id="bmb2"></div>
            <div class="be-mb" id="bmb3"></div><div class="be-mb" id="bmb4"></div><div class="be-mb" id="bmb5"></div>
          </div>
          <div id="be-sac">VISION: OFF</div>
        </div>
      </div>
    """
    js = drift(cid, d, 18, -12, -16, 14, 1.12, 1.02, 1.2, -1.0)
    # eye tremor: rapid saccade jitters (continuous)
    js.append('tl.fromTo("#be-eye-fx", {x:0}, {x:16, duration:0.09, ease:"power1.inOut", yoyo:true, repeat:%d}, 0);'
              % int((t_right + 0.3) / 0.09))
    js.append('tl.fromTo("#be-ball", {x:-40}, {x:44, duration:0.55, ease:"power2.inOut", yoyo:true, repeat:%d}, 0.2);'
              % int((t_right + 0.3) / 0.55))
    js.append('tl.fromTo("#be-eye-fx", {rotate:-2}, {rotate:2, duration:0.7, ease:"sine.inOut", yoyo:true, repeat:%d, immediateRender:false}, 0.01);'
              % int((t_right + 0.3) / 0.7))
    js.append(fx(cid, "be-stamp-fx", t_broken, 0.2, {"opacity": 0, "scale": 2.2, "rotate": -12},
             {"opacity": 1, "scale": 1, "rotate": -5}, "power4.out"))
    js.append(fx(cid, "be-feed-fx", t_right, 0.32, {"opacity": 0, "x": 480, "filter": "blur(12px)"},
             {"opacity": 1, "x": 0, "filter": "blur(0px)"}, "power4.out"))
    # blackout cadence (precomputed): vision off ~ every 0.3s, meter + counter react
    js.append('tl.set("#be-black", {opacity:1}, %s);' % js_num(t_right + 0.45))
    for k, t in enumerate(_bl):
        js.append('tl.set("#be-black", {opacity:1}, %s);' % js_num(t))
        js.append('tl.set("#be-black", {opacity:0}, %s);' % js_num(t + 0.07))
        js.append('tl.to("#bmb%d", {opacity:1, scaleY:1.6, duration:0.05, ease:"power2.out"}, %s);' % (k % 6, js_num(t)))
        js.append('tl.to("#bmb%d", {opacity:.25, scaleY:1, duration:0.2, ease:"power2.out"}, %s);' % (k % 6, js_num(t + 0.07)))
    js += punch(cid, t_broken, 1.09)
    js += punch(cid, t_right, 1.10)
    js += punch(cid, w_("jiggling", "broken_eyes") - st, 1.05)
    js += punch(cid, d - 0.6, 1.06, 0.4)
    return scene_wrap(cid, css, html, js)


def scene_stitch():
    cid = "sc-stitch"
    st, en = SC["stitch"]["start"], SC["stitch"]["end"]
    d = en - st
    t_no = w_("No", "stitch") - st
    t_black = w_("Black", "stitch") - st
    t_z = w_("stitches", "stitch") - st
    css = """
    #st-strip { position: absolute; left: -60px; top: 640px; width: 1200px; height: 420px; }
    .st-cell { position: absolute; top: 60px; width: 240px; height: 300px; border-radius: 14px; border: 5px solid #334155;
      background: linear-gradient(150deg, #0EA5E9, #7C3AED); }
    .st-hole { position: absolute; width: 26px; height: 26px; border-radius: 6px; background: #334155; }
    #st-gap { position: absolute; left: 480px; top: 60px; width: 240px; height: 300px; border-radius: 14px;
      border: 5px dashed #EF4444; background: #000; }
    #st-seam1, #st-seam2 { position: absolute; top: 40px; width: 8px; height: 340px; background: #F8FAFC;
      box-shadow: 0 0 30px #38BDF8, 0 0 60px #38BDF8; opacity: 0; }
    #st-seam1 { left: 470px; } #st-seam2 { left: 716px; }
    #st-word { position: absolute; left: 0; right: 0; top: 420px; text-align: center;
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 132px; color: var(--ink); letter-spacing: 2px; }
    #st-chip { position: absolute; left: 50%; top: 1140px; transform: translateX(-50%);
      font: 900 54px Inter; color: #10B981; border: 4px solid #10B981; background: rgba(7,11,20,.8);
      padding: 10px 34px; border-radius: 999px; letter-spacing: 3px; }
    """
    cells = ""
    xs = [0, 250, 730, 980]
    grads = ["linear-gradient(150deg,#0EA5E9,#7C3AED)", "linear-gradient(150deg,#F59E0B,#EF4444)",
             "linear-gradient(150deg,#10B981,#0EA5E9)", "linear-gradient(150deg,#A855F7,#EC4899)"]
    for i, x in enumerate(xs):
        cells += f'<div class="st-cell clip" id="stc{i}" data-start="0" data-duration="{js_num(d)}" style="left:{x}px;background:{grads[i]}"></div>'
    holes = ""
    for i in range(10):
        x = 10 + i * 130
        holes += f'<div class="st-hole clip" id="sth{i}" data-start="0" data-duration="{js_num(d)}" style="left:{x}px;top:16px"></div>'
        holes += f'<div class="st-hole clip" id="sthb{i}" data-start="0" data-duration="{js_num(d)}" style="left:{x}px;top:374px"></div>'
    html = f"""
      <div id="st-strip" class="clip" data-start="0" data-duration="{js_num(d)}">
        <div class="fx" id="st-strip-fx" style="position:absolute;inset:0">
          {cells}{holes}
          <div id="st-gap"></div>
          <div id="st-seam1"></div><div id="st-seam2"></div>
        </div>
      </div>
      <div id="st-word" class="clip" data-start="{js_num(t_no)}" data-duration="{js_num(t_z - t_no + 0.4)}">
        <div class="fx" id="st-word-fx" style="opacity:0">NO PICTURE.</div>
      </div>
      <div id="st-chip" class="clip" data-start="{js_num(t_z + 0.1)}" data-duration="{js_num(d - t_z - 0.1)}">
        <div class="fx" id="st-chip-fx" style="opacity:0">GAP: 0 FRAMES</div>
      </div>
    """
    js = [
        # whip in from the left, then slow drift
        f'tl.fromTo("#{cid}-cam", {{x:-520, scale:1.22, rotate:2}}, {{x:0, scale:1.06, rotate:0, duration:0.42, ease:"power4.out"}}, 0);',
        f'tl.fromTo("#{cid}-cam", {{x:0, y:0}}, {{x:-40, y:12, duration:{js_num(d - 0.42)}, ease:"sine.inOut"}}, 0.42);',
        f'tl.fromTo("#{cid}-punch", {{scale:1}}, {{scale:1.05,duration:{js_num(d)},ease:"none"}}, 0);',
        # strip slides
        'tl.fromTo("#st-strip-fx", {x:180}, {x:-140, duration:%s, ease:"none"}, 0);' % js_num(d),
        fx(cid, "st-word-fx", t_no, 0.16, {"opacity": 0, "scale": 1.6, "filter": "blur(8px)"},
           {"opacity": 1, "scale": 1, "filter": "blur(0px)"}, "power4.out"),
        # black slam on "Black."
        'tl.to("#st-word-fx", {scale:1.25, duration:0.1, ease:"power3.in"}, %s);' % js_num(t_black),
        'tl.to("#st-word-fx", {scale:1, duration:0.3, ease:"back.out(2)"}, %s);' % js_num(t_black + 0.1),
        # seams zip the gap shut
        'tl.set("#st-seam1", {opacity:1}, %s);' % js_num(t_z - 0.12),
        'tl.set("#st-seam2", {opacity:1}, %s);' % js_num(t_z - 0.12),
        'tl.fromTo("#st-seam1", {y:-380}, {y:380, duration:0.34, ease:"power2.in"}, %s);' % js_num(t_z - 0.12),
        'tl.fromTo("#st-seam2", {y:380}, {y:-380, duration:0.34, ease:"power2.in"}, %s);' % js_num(t_z - 0.12),
        'tl.set("#st-seam1", {opacity:0}, %s);' % js_num(t_z + 0.24),
        'tl.set("#st-seam2", {opacity:0}, %s);' % js_num(t_z + 0.24),
        'tl.to("#st-gap", {scaleX:0, duration:0.2, ease:"power3.in"}, %s);' % js_num(t_z),
        fx(cid, "st-chip-fx", t_z + 0.22, 0.3, {"opacity": 0, "y": 60, "scale": 0.7},
           {"opacity": 1, "y": 0, "scale": 1}, "back.out(2.2)"),
    ]
    js += punch(cid, t_z, 1.10)
    js += punch(cid, d - 0.5, 1.05, 0.35)
    return scene_wrap(cid, css, html, js)


def scene_name():
    cid = "sc-name"
    st, en = SC["name"]["start"], SC["name"]["end"]
    d = en - st
    t_sac = w_("saccadic", "name") - st
    t_del = w_("deletes", "name") - st
    css = """
    #nm-title { position: absolute; left: 0; right: 0; top: 430px; text-align: center;
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 118px; line-height: 1.02; color: var(--ink); letter-spacing: 1px; }
    #nm-title .v { color: var(--violet); }
    .lt { display: inline-block; opacity: 0; }
    #nm-ed { position: absolute; left: 120px; top: 800px; width: 840px; height: 300px;
      background: #0B1220; border: 4px solid #334155; border-radius: 22px; }
    #nm-ed .hd { height: 56px; background: #111A2E; border-radius: 18px 18px 0 0; display: flex; align-items: center;
      padding: 0 22px; font: 700 30px Inter; color: #94A3B8; letter-spacing: 3px; }
    #nm-track { position: absolute; left: 24px; right: 24px; top: 84px; height: 74px; background: #1E293B; border-radius: 12px; }
    .nm-seg { position: absolute; top: 0; height: 100%; border-radius: 12px; }
    .nm-x { position: absolute; top: 97px; font: 900 40px Inter; color: #EF4444; opacity: 0; }
    #nm-leg { position: absolute; left: 24px; top: 186px; font: 700 30px Inter; color: #94A3B8; letter-spacing: 2px; }
    """
    segs = ""
    seg_defs = [(0, 14, "#EF4444", "s0"), (18, 12, "#EF4444", "s1"), (34, 16, "#EF4444", "s2"),
                (54, 10, "#EF4444", "s3"), (68, 14, "#10B981", "k0"), (86, 12, "#10B981", "k1")]
    for left, width, col, sid in seg_defs:
        segs += f'<div class="nm-seg" id="nm-{sid}" style="left:{left}%;width:{width}%;background:{col}"></div>'
    xs = ""
    for i, (left, *_rest) in enumerate(seg_defs[:4]):
        xs += f'<div class="nm-x" id="nmx{i}" style="left:{left}%">✕</div>'
    html = f"""
      <div id="nm-title" class="clip" data-start="{js_num(t_sac)}" data-duration="{js_num(d - t_sac)}">
        <div class="fx" id="nm-title-fx" style="opacity:1">{letters("SACCADIC", "nlt0")}<br><span class="v">{letters("MASKING", "nlt1")}</span></div>
      </div>
      <div id="nm-ed" class="clip" data-layout-allow-overlap data-start="{js_num(max(0, t_sac - 0.2))}" data-duration="{js_num(d - max(0, t_sac - 0.2))}">
        <div class="fx" id="nm-ed-fx" style="position:absolute;inset:0;opacity:0">
          <div class="hd">BLINK EDITOR — VISION.TIMELINE</div>
          <div id="nm-track">{segs}</div>
          {xs}
          <div id="nm-leg">red = deleted · green = kept</div>
        </div>
      </div>
    """
    js = drift(cid, d, -14, 10, 16, -12, 1.02, 1.12, -0.8, 1.0)  # slow push-in
    # per-letter slam on the word "saccadic"
    for i in range(8):
        js.append(fx(cid, f"nlt0{i}", t_sac + i * 0.085, 0.14,
                     {"opacity": 0.25, "filter": "blur(6px)", "y": -26},
                     {"opacity": 1, "filter": "blur(0px)", "y": 0}, "power3.out"))
    for i in range(7):
        js.append(fx(cid, f"nlt1{i}", t_sac + 0.72 + i * 0.085, 0.14,
                     {"opacity": 0.25, "filter": "blur(6px)", "y": -26},
                     {"opacity": 1, "filter": "blur(0px)", "y": 0}, "power3.out"))
    js.append(fx(cid, "nm-ed-fx", max(0.0, t_sac - 0.1), 0.3, {"opacity": 0, "y": 90}, {"opacity": 1, "y": 0}, "power4.out"))
    # red segments get cut on "deletes"
    for i in range(4):
        tt = t_del + i * 0.16
        js.append(f'tl.to("#nm-s{i}", {{scaleX:0, transformOrigin:"left center", duration:0.22, ease:"power3.in"}},{js_num(tt)});')
        js.append(fx(cid, f"nmx{i}", tt + 0.18, 0.2, {"opacity": 0, "scale": 2}, {"opacity": 1, "scale": 1}, "back.out(3)"))
    js += punch(cid, t_sac + 0.85, 1.10)
    js += punch(cid, t_del, 1.06)
    js += punch(cid, d - 0.5, 1.05, 0.35)
    return scene_wrap(cid, css, html, js)


def scene_forty():
    cid = "sc-forty"
    st, en = SC["forty"]["start"], SC["forty"]["end"]
    d = en - st
    t_forty = w_("forty", "forty") - st
    t_gone = w_("gone", "forty") - st
    css = """
    #fo-box { position: absolute; left: 50%; top: 560px; transform: translateX(-50%);
      font-family: 'Space Mono', monospace; font-weight: 700; font-size: 200px; color: var(--amber);
      text-shadow: 0 0 70px rgba(245,158,11,.45); letter-spacing: 4px; }
    #fo-lab { position: absolute; left: 0; right: 0; top: 430px; text-align: center;
      font: 900 46px Inter; letter-spacing: 10px; color: #94A3B8; }
    #fo-tally { position: absolute; left: 150px; right: 150px; top: 900px; display: flex; flex-wrap: wrap; gap: 12px; justify-content: center; }
    .fo-t { width: 48px; height: 48px; border-radius: 50% 50% 50% 6px; background: #F59E0B; opacity: 0; }
    #fo-stamp { position: absolute; left: 50%; top: 1090px; z-index: 5; transform: translateX(-50%) rotate(-6deg);
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 110px; color: #FF5A6E;
      border: 9px solid #FF5A6E; padding: 2px 34px; border-radius: 16px; letter-spacing: 5px; }
    """
    tally = "".join(f'<div class="fo-t" id="fot{i}"></div>' for i in range(24))
    html = f"""
      <div id="fo-lab" class="clip" data-start="0" data-duration="{js_num(d)}">
        <div class="fx" id="fo-lab-fx" style="opacity:0">SIGHT BUDGET — TODAY</div>
      </div>
      <div id="fo-box" class="clip" data-start="0" data-duration="{js_num(d)}">
        <div class="fx" id="fo-box-fx" style="opacity:0">00:00</div>
      </div>
      <div id="fo-tally" class="clip" data-start="0" data-duration="{js_num(d)}">{tally}</div>
      <div id="fo-stamp" class="clip" data-start="{js_num(t_gone + 0.1)}" data-duration="{js_num(d - t_gone - 0.1)}">
        <div class="fx" id="fo-stamp-fx" style="opacity:0">GONE.</div>
      </div>
    """
    js = drift(cid, d, 12, -14, -12, 16, 1.16, 1.03, 1.6, -1.4)  # orbit-ish
    js.append(fx(cid, "fo-lab-fx", 0.1, 0.25, {"opacity": 0, "y": -30}, {"opacity": 1, "y": 0}))
    js.append(fx(cid, "fo-box-fx", 0.2, 0.3, {"opacity": 0, "scale": 1.4}, {"opacity": 1, "scale": 1}, "back.out(2)"))
    # counter races to 40:00 landing on the word "forty"
    js.append(
        f'const c2={{}}; tl.fromTo(c2, {{v:0}}, {{v:2400, duration:{js_num(max(0.5, t_forty - 0.55))}, ease:"power2.out", '
        f'onUpdate: () => {{ const s=Math.round(c2.v); document.getElementById("fo-box-fx").textContent = '
        f'String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0"); }} }}, 0.55);'
    )
    js.append(fx(cid, "fo-box-fx", t_forty, 0.16, {"scale": 1}, {"scale": 1.22}, "power4.out"))
    js.append(fx(cid, "fo-box-fx", t_forty + 0.16, 0.42, {"scale": 1.22}, {"scale": 1}, "power2.inOut"))
    # blinks tally in, one every 0.28s
    for i in range(24):
        tt = 0.5 + i * 0.26
        if tt > d:
            break
        js.append(fx(cid, f"fot{i}", tt, 0.22, {"opacity": 0, "scale": 0.3, "rotate": -30},
                     {"opacity": 1, "scale": 1, "rotate": 0}, "back.out(2.6)"))
    js.append(fx(cid, "fo-stamp-fx", t_gone + 0.12, 0.22, {"opacity": 0, "scale": 2.6, "rotate": -16},
             {"opacity": 1, "scale": 1, "rotate": -6}, "power4.out"))
    js += punch(cid, t_forty, 1.11)
    js += punch(cid, t_gone, 1.07)
    js += punch(cid, d - 0.5, 1.05, 0.35)
    return scene_wrap(cid, css, html, js)


def scene_guess():
    cid = "sc-guess"
    st, en = SC["guess"]["start"], SC["guess"]["end"]
    d = en - st
    t_not = w_("video", "guess") - st
    t_guess = w_("guess", "guess") - st
    css = """
    #gu-real { position: absolute; left: 150px; top: 400px; width: 780px; height: 560px; border-radius: 28px; overflow: hidden;
      background: linear-gradient(165deg, #38BDF8 0%, #10B981 45%, #F59E0B 100%); border: 5px solid #F8FAFC; }
    #gu-sun2 { position: absolute; right: 80px; top: 70px; width: 140px; height: 140px; border-radius: 50%; background: #FEF3C7; }
    #gu-hill2 { position: absolute; left: -80px; bottom: -170px; width: 640px; height: 460px; border-radius: 50%; background: #065F46; }
    #gu-wire { position: absolute; left: 150px; top: 400px; width: 780px; height: 560px; border-radius: 28px;
      border: 4px dashed #A855F7; background: rgba(168,85,247,.07); }
    #gu-wire .wl { position: absolute; border: 3px solid #C084FC; border-radius: 8px; }
    #gu-hud { position: absolute; left: 150px; top: 1000px; width: 780px;
      font: 700 40px 'Space Mono', monospace; color: #C084FC; letter-spacing: 2px; }
    #gu-big { position: absolute; left: 0; right: 0; top: 1180px; text-align: center;
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 104px; color: var(--ink); }
    #gu-big .strike { position: relative; color: #94A3B8; }
    #gu-big .g { color: var(--violet); }
    #gu-lag { position: absolute; left: 150px; top: 330px; font: 700 34px 'Space Mono', monospace; color: #F8FAFC;
      background: rgba(7,11,20,.75); border: 3px solid #A855F7; padding: 6px 20px; border-radius: 10px; letter-spacing: 3px; }
    """
    wires = ""
    for i, (l, t, w, h) in enumerate([(30, 40, 300, 180), (400, 60, 320, 140), (60, 280, 420, 220),
                                       (520, 260, 200, 240), (300, 460, 380, 70)]):
        wires += f'<div class="wl" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px"></div>'
    html = f"""
      <div id="gu-real" class="clip" data-start="0" data-duration="{js_num(d)}">
        <div class="fx" id="gu-real-fx" style="position:absolute;inset:0">
          <div id="gu-sun2"></div><div id="gu-hill2"></div>
        </div>
      </div>
      <div id="gu-wire" class="clip" data-start="0" data-duration="{js_num(d)}">
        <div class="fx" id="gu-wire-fx" style="position:absolute;inset:0;opacity:0">{wires}</div>
      </div>
      <div id="gu-lag" class="clip" data-start="{js_num(0.6)}" data-duration="{js_num(d - 0.6)}"><div class="fx" id="gu-lag-fx" style="opacity:0">PREDICTION · LAG ~100 ms</div></div>
      <div id="gu-hud" class="clip" data-start="{js_num(0.8)}" data-duration="{js_num(d - 0.8)}">
        <div class="fx" id="gu-hud-fx" style="opacity:0">// brain renders what it expects…</div>
      </div>
      <div id="gu-big" class="clip" data-start="{js_num(t_not - 0.05)}" data-duration="{js_num(d - t_not + 0.05)}">
        <div class="fx" id="gu-big-fx" style="opacity:0">NOT A VIDEO.<br><span class="g">A GUESS.</span></div>
      </div>
    """
    js = drift(cid, d, -16, -12, 18, 14, 1.04, 1.14, -1.2, 1.4)
    # reality dissolves into wireframe
    js.append(fx(cid, "gu-real-fx", 0.4, 1.1, {"opacity": 1, "scale": 1}, {"opacity": 0.12, "scale": 0.96}, "power2.inOut"))
    js.append(fx(cid, "gu-wire-fx", 0.7, 1.2, {"opacity": 0, "rotateX": 40, "scale": 1.1},
             {"opacity": 1, "rotateX": 0, "scale": 1}, "power3.out"))
    js.append(fx(cid, "gu-lag-fx", 0.6, 0.3, {"opacity": 0, "x": -60}, {"opacity": 1, "x": 0}))
    js.append('tl.fromTo("#gu-wire-fx", {rotate:-1.5}, {rotate:1.5, duration:%s, ease:"sine.inOut"}, 0);' % js_num(d))
    js += punch(cid, t_guess, 1.12)
    js += punch(cid, t_not, 1.06)
    js += punch(cid, d - 0.5, 1.05, 0.35)
    return scene_wrap(cid, css, html, js)


def scene_loop():
    cid = "sc-loop"
    st, en = SC["loop"]["start"], SC["loop"]["end"]
    d = en - st
    t_never = w_("never", "loop") - st
    t_blink = w_("blink", "loop") - st
    t_follow = w_("Follow", "loop") - st
    css = """
    #lp-line { position: absolute; left: 90px; right: 90px; top: 480px; text-align: center;
      font-family: 'Archivo Black', Inter, sans-serif; font-size: 96px; line-height: 1.08; color: var(--ink); }
    #lp-line .cy { color: var(--cyan); }
    #lp-lid-t { position: absolute; left: -5%; top: -60%; width: 110%; height: 60%; background: #04070F;
      border-radius: 0 0 55% 55%; transform: translateY(0); }
    #lp-lid-b { position: absolute; left: -5%; bottom: -60%; width: 110%; height: 60%; background: #04070F;
      border-radius: 55% 55% 0 0; transform: translateY(0); }
    #lp-pill { position: absolute; left: 50%; top: 860px; transform: translateX(-50%);
      white-space: nowrap; display: flex; align-items: center; gap: 18px; background: #F8FAFC; color: #0F172A;
      font: 900 52px Inter; padding: 18px 44px; border-radius: 999px; box-shadow: 0 0 60px rgba(56,189,248,.5); }
    #lp-pill .dot2 { width: 26px; height: 26px; border-radius: 50%; background: #38BDF8; }
    #lp-handle { position: absolute; left: 0; right: 0; top: 1010px; text-align: center;
      font: 700 40px Inter; color: #94A3B8; letter-spacing: 6px; }
    #lp-clock { position: absolute; left: 50%; top: 420px; width: 560px; height: 560px; margin-left: -280px; }
    """
    html = f"""
      <div id="lp-clock" class="clip" data-start="{js_num(d - 2.2)}" data-duration="2.2">
        <div class="fx" id="lp-clock-fx" style="opacity:0">
          <svg id="lp-clock-svg" viewBox="0 0 200 200" style="width:100%;height:100%">
            <circle cx="100" cy="100" r="94" fill="none" stroke="#38BDF8" stroke-width="4" stroke-dasharray="18 12"/>
            <line x1="100" y1="100" x2="100" y2="34" stroke="#F8FAFC" stroke-width="7" stroke-linecap="round"/>
            <line x1="100" y1="100" x2="156" y2="128" stroke="#38BDF8" stroke-width="5" stroke-linecap="round"/>
          </svg>
        </div>
      </div>
      <div id="lp-line" class="clip" data-start="0" data-duration="{js_num(min(d, t_blink + 1.3))}">
        <div class="fx" id="lp-line-fx" style="opacity:0">YOU'LL <span class="cy">NEVER</span> CATCH<br>YOUR OWN BLINK.</div>
      </div>
      <div id="lp-lids" class="clip" data-start="{js_num(t_blink)}" data-duration="{js_num(d - t_blink)}" style="position:absolute;inset:0;overflow:hidden">
        <div id="lp-lid-t"></div><div id="lp-lid-b"></div>
      </div>
      <div id="lp-pill" class="clip" data-start="{js_num(t_follow - 0.05)}" data-duration="{js_num(d - t_follow + 0.05)}">
        <div class="fx" id="lp-pill-fx" style="opacity:0;display:flex;align-items:center;gap:18px">
          <span class="dot2"></span> FOLLOW @Lessplained
        </div>
      </div>
      <div id="lp-handle" class="clip" data-start="{js_num(t_follow + 0.15)}" data-duration="{js_num(d - t_follow - 0.15)}">
        <div class="fx" id="lp-handle-fx" style="opacity:0">more lies your senses tell →</div>
      </div>
    """
    js = drift(cid, d, 14, 12, -10, -8, 1.10, 1.0, -1.0, 0.8)
    js.append(fx(cid, "lp-line-fx", 0.1, 0.28, {"opacity": 0, "y": 60, "filter": "blur(8px)"},
             {"opacity": 1, "y": 0, "filter": "blur(0px)"}, "power4.out"))
    js.append(fx(cid, "lp-line-fx", t_never, 0.16, {"scale": 1}, {"scale": 1.08}, "power4.out"))
    js.append(fx(cid, "lp-line-fx", t_never + 0.16, 0.34, {"scale": 1.08}, {"scale": 1}, "power2.inOut"))
    # eyelids slam shut on "blink"
    js.append(f'tl.fromTo("#lp-lid-t", {{yPercent:0}}, {{yPercent:166, duration:0.13, ease:"power3.in", immediateRender:false}},{js_num(t_blink)});')
    js.append(f'tl.fromTo("#lp-lid-b", {{yPercent:0}}, {{yPercent:-166, duration:0.13, ease:"power3.in", immediateRender:false}},{js_num(t_blink)});')
    js.append(f'tl.fromTo("#lp-lid-t", {{yPercent:166}}, {{yPercent:0, duration:0.18, ease:"power3.out", immediateRender:false}},{js_num(t_blink + 0.34)});')
    js.append(f'tl.fromTo("#lp-lid-b", {{yPercent:-166}}, {{yPercent:0, duration:0.18, ease:"power3.out", immediateRender:false}},{js_num(t_blink + 0.34)});')
    js.append(fx(cid, "lp-pill-fx", t_follow, 0.3, {"opacity": 0, "scale": 0.4},
             {"opacity": 1, "scale": 1}, "back.out(2.4)"))
    js.append(fx(cid, "lp-handle-fx", t_follow + 0.2, 0.3, {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, "power3.out"))
    js.append(fx(cid, "lp-clock-fx", d - 2.0, 0.8, {"opacity": 0, "scale": 0.85, "rotate": -20},
             {"opacity": 0.4, "scale": 1, "rotate": 0}, "power2.out"))
    js.append('tl.fromTo("#lp-clock-svg", {rotate:0}, {rotate:360, duration:2.2, ease:"none"}, %s);' % js_num(d - 2.2))
    js += punch(cid, t_blink, 1.12)
    js += punch(cid, t_follow, 1.07)
    return scene_wrap(cid, css, html, js)


# ---------------------------------------------------------------- index
def index_html():
    scene_hosts = []
    order = [s["id"] for s in scenes]
    for k, sid in enumerate(order):
        sc = SC[sid]
        slug = "broken" if sid == "broken_eyes" else sid
        scene_hosts.append(
            f'    <div id="host-{sid}" data-composition-id="sc-{slug}" '
            f'data-composition-src="compositions/sc-{slug}.html" '
            f'data-start="{js_num(sc["start"])}" data-duration="{js_num(sc["end"] - sc["start"])}" '
            f'data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>'
        )
    sfx_tags = []
    for i, (pic, rel, vol) in enumerate(SFX):
        path = SFX_SRC / rel
        peak, dur = peak_of(path)
        start = max(0.0, pic - peak + 1.0 / FPS)
        sfx_tags.append(
            f'    <audio id="sfx{i}" src="assets/sfx/{rel}" class="clip" data-start="{js_num(start)}" '
            f'data-duration="{js_num(dur)}" data-volume="{vol}" data-track-index="5"></audio>'
        )
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/gsap.min.js"></script>
    <style>
      :root {{
        --ground: #070B14; --ink: #F8FAFC; --cyan: #38BDF8; --violet: #A855F7;
        --amber: #F59E0B; --green: #10B981; --muted: #94A3B8;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: var(--ground); }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: Inter, sans-serif; color: var(--ink); }}
      .host {{ position: absolute; inset: 0; }}
      #captions {{ z-index: 40; }}
      #root > [data-composition-id^="sc-"] {{ z-index: 20; }}
      #ambience {{ z-index: 10; }}
      #captions .g {{ position: absolute; left: 90px; right: 90px; bottom: 672px; text-align: center;
        font-size: 66px; font-weight: 900; letter-spacing: 1px; color: var(--ink);
        text-shadow: 0 4px 30px rgba(0,0,0,.8); overflow: visible; }}
      #captions .w {{ display: inline-block; margin: 0 10px; transform-origin: center bottom; opacity: 0; }}
      #captions .w.em {{ color: var(--cyan); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="60"
         data-width="{W}" data-height="{H}">
      <div id="ambience" class="host" data-composition-id="ambience"
           data-composition-src="compositions/ambience.html"
           data-start="0" data-duration="60" data-track-index="0" data-track-kind="graphics"
           data-width="{W}" data-height="{H}"></div>
{chr(10).join(scene_hosts)}
      <div id="captions" class="host" data-composition-id="captions"
           data-composition-src="compositions/captions.html"
           data-start="0" data-duration="60" data-track-index="2" data-track-kind="captions"
           data-width="{W}" data-height="{H}"></div>

      <audio id="voice" src="assets/voice.wav" class="clip"
             data-start="0" data-duration="60" data-volume="1" data-track-index="3"></audio>
      <audio id="music" src="assets/bgm.mp3" class="clip"
             data-start="0" data-duration="59.98" data-volume="0.14" data-track-index="4" data-timeline-role="music"></audio>
{chr(10).join(sfx_tags)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
      window.__timelines["main"].seek(0);
    </script>
  </body>
</html>
"""


def captions_html():
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .g {{ position: absolute; left: 90px; right: 90px; bottom: 672px; text-align: center;
      font-size: 66px; font-weight: 900; letter-spacing: 1px; color: var(--ink);
      text-shadow: 0 4px 30px rgba(0,0,0,.8); overflow: visible; }}
    .w {{ display: inline-block; margin: 0 10px; transform-origin: center bottom; opacity: 0; }}
    .w.em {{ color: var(--cyan); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{caption_html()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{caption_js()}
    window.__timelines["captions"] = tl;
    tl.seek(0);
  </script>
</template>
"""


def main():
    (ROOT / "compositions").mkdir(exist_ok=True)
    dst = ROOT / "assets" / "sfx"
    if not (dst / "sounds.json").exists():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(SFX_SRC, dst)
    (ROOT / "index.html").write_text(index_html(), encoding="utf-8")
    (ROOT / "compositions" / "ambience.html").write_text(ambience_html(), encoding="utf-8")
    (ROOT / "compositions" / "captions.html").write_text(captions_html(), encoding="utf-8")
    (ROOT / "compositions" / "sc-hook.html").write_text(scene_hook(), encoding="utf-8")
    (ROOT / "compositions" / "sc-broken.html").write_text(scene_broken(), encoding="utf-8")
    (ROOT / "compositions" / "sc-stitch.html").write_text(scene_stitch(), encoding="utf-8")
    (ROOT / "compositions" / "sc-name.html").write_text(scene_name(), encoding="utf-8")
    (ROOT / "compositions" / "sc-forty.html").write_text(scene_forty(), encoding="utf-8")
    (ROOT / "compositions" / "sc-guess.html").write_text(scene_guess(), encoding="utf-8")
    (ROOT / "compositions" / "sc-loop.html").write_text(scene_loop(), encoding="utf-8")
    print(f"built: {len(scenes)} scenes, {len(GROUPS)} caption groups, {len(SFX)} sfx")
    for pic, rel, vol in SFX:
        print(f"  sfx pic={pic:6.2f}  {rel}")


if __name__ == "__main__":
    main()
