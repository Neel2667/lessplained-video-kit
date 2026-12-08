import soundsManifest from "../assets/sfx/sounds.json";

export interface SfxInfo {
  id: string;
  file: string;
  duration: number;
  syncAt: number;
}

const byId = new Map<string, SfxInfo>();

for (const entry of soundsManifest.sounds ?? []) {
  byId.set(entry.id, {
    id: entry.id,
    file: entry.file,
    duration: typeof entry.duration === "number" ? entry.duration : 0.4,
    syncAt: typeof entry.sync?.at === "number" ? entry.sync.at : 0,
  });
}

export function resolveSfx(sfxId?: string | null): SfxInfo | null {
  if (!sfxId) return null;
  return byId.get(sfxId) ?? null;
}
