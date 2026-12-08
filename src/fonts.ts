import { continueRender, delayRender, staticFile } from "remotion";

/**
 * Loads the local Inter weights (assets/fonts/*.woff2, bundled from @fontsource/inter)
 * before any frame is captured. fonts.gstatic.com is unreachable in the offline
 * render sandbox, so the woff2 files ship with the repo instead.
 */
const WEIGHTS = [400, 600, 700, 800, 900] as const;

let started = false;

export const loadInter = (): void => {
  if (started || typeof document === "undefined") return;
  started = true;

  const handle = delayRender("Loading Inter font faces");

  Promise.all(
    WEIGHTS.map((weight) => {
      const face = new FontFace(
        "Inter",
        `url(${staticFile(`fonts/inter-latin-${weight}-normal.woff2`)}) format("woff2")`,
        { weight: String(weight), style: "normal", display: "block" }
      );
      return face.load().then((loaded) => document.fonts.add(loaded));
    })
  )
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch((err) => {
      console.warn("[fonts] Inter load failed, falling back to system sans:", err);
      continueRender(handle);
    });
};
