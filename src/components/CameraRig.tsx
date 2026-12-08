import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { CameraPreset } from "../types";

interface CameraRigProps {
  preset: CameraPreset;
  sceneDurationFrames: number;
  globalFrame: number;
  totalDurationFrames: number;
  children: React.ReactNode;
}

export const CameraRig: React.FC<CameraRigProps> = ({
  preset,
  sceneDurationFrames,
  globalFrame,
  totalDurationFrames,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(1, sceneDurationFrames);
  const progress = Math.min(1, Math.max(0, frame / dur));

  let scale = 1;
  let tx = 0;
  let ty = 0;
  let rx = 0;
  let ry = 0;

  if (preset === "push_in") {
    scale = interpolate(progress, [0, 1], [0.96, 1.07], {
      easing: Easing.inOut(Easing.sin),
    });
    ty = interpolate(progress, [0, 1], [18, -14]);
  } else if (preset === "pull_back") {
    scale = interpolate(progress, [0, 1], [1.08, 0.97], {
      easing: Easing.inOut(Easing.sin),
    });
    ty = interpolate(progress, [0, 1], [-14, 12]);
  } else if (preset === "pan_drift") {
    scale = 1.03;
    tx = Math.sin(progress * Math.PI) * 24 - 12;
    ty = Math.cos(progress * Math.PI) * 14;
  } else if (preset === "orbit_tilt") {
    scale = interpolate(progress, [0, 1], [0.98, 1.05]);
    rx = Math.sin(progress * Math.PI) * 3.5;
    ry = Math.cos(progress * Math.PI) * -4.0;
  } else if (preset === "zoom_snap") {
    scale =
      progress < 0.14
        ? interpolate(progress / 0.14, [0, 1], [1.16, 1.0], {
            easing: Easing.out(Easing.cubic),
          })
        : interpolate((progress - 0.14) / 0.86, [0, 1], [1.0, 1.05]);
  }

  // Seamless loop tail easing back to neutral over last 0.5s
  const tailFrames = Math.round(0.5 * fps);
  const framesLeft = totalDurationFrames - globalFrame;
  if (framesLeft < tailFrames) {
    const loopFade = Math.max(0, framesLeft / tailFrames);
    scale = 1 + (scale - 1) * loopFade;
    tx *= loopFade;
    ty *= loopFade;
    rx *= loopFade;
    ry *= loopFade;
  }

  const enterOpacity = interpolate(frame, [0, Math.round(0.22 * fps)], [0, 1], {
    extrapolateRight: "clamp",
  });
  const exitOpacity = interpolate(
    frame,
    [Math.max(1, dur - Math.round(0.18 * fps)), dur],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "240px 88px 460px",
        opacity: Math.min(enterOpacity, exitOpacity),
        transform: `perspective(1400px) translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) scale(${scale.toFixed(4)})`,
      }}
    >
      {children}
    </div>
  );
};
