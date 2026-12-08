export type LayoutType =
  | "hook_reveal"
  | "diagram_focus"
  | "split_compare"
  | "stat_callout"
  | "timeline_step"
  | "payoff_burst"
  | "loop_question";

export type CameraPreset =
  | "push_in"
  | "pull_back"
  | "pan_drift"
  | "orbit_tilt"
  | "zoom_snap";

export interface WordTiming {
  word: string;
  start: number;
  end: number;
}

export interface SceneSpec {
  start: number;
  end: number;
  layout: LayoutType;
  camera: CameraPreset;
  icon: string;
  lottie?: string | null;
  svgAsset?: string | null;
  sfxId?: string | null;
  accentColor?: string;
  secondaryColor?: string;
  kicker: string;
  headline: string;
  stat?: string;
  bullets?: string[];
  voiceover: string;
  wordTimings?: WordTiming[];
}

export interface EpisodeSpec extends Record<string, unknown> {
  id: string;
  slug: string;
  niche: string;
  title: string;
  voice: string;
  bgmFile: string;
  voiceoverAudio?: string | null;
  durationSec: number;
  commentQuestion?: string;
  scenes: SceneSpec[];
}
