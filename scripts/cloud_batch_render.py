"""Cloud batch renderer: runs Kokoro TTS + Remotion CLI per episode."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from tts_kokoro import build_episode_props  # noqa: E402


def render_one(ep_path: Path, use_kokoro: bool = True) -> Path:
    ep_data = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = str(ep_data.get("id", ep_path.stem))
    slug = str(ep_data.get("slug", ep_path.stem))

    props_path = ROOT / "out" / f"{ep_id}_props.json"
    build_episode_props(ep_path, props_path, use_kokoro=use_kokoro)

    public_dir = ROOT / "public"
    public_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = public_dir / f"{ep_id}_{slug}.mp4"

    cmd = [
        "npx",
        "remotion",
        "render",
        "LessplainedEpisode",
        str(out_mp4),
        f"--props={props_path}",
    ]
    subprocess.run(cmd, cwd=str(ROOT), check=True)
    print(f"[done] Rendered {out_mp4}")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch render Lessplained episodes in cloud")
    parser.add_argument("--ep", type=Path, help="Single episode JSON")
    parser.add_argument("--all", action="store_true", help="Render all episodes in episodes/")
    parser.add_argument("--no-tts", action="store_true", help="Skip Kokoro synthesis")
    args = parser.parse_args()

    if args.all:
        files = sorted(p for p in (ROOT / "episodes").glob("*.json") if p.name != "schema.json")
    elif args.ep:
        files = [args.ep if args.ep.is_absolute() else ROOT / args.ep]
    else:
        parser.error("Specify --ep <path> or --all")
        return

    for ep_file in files:
        render_one(ep_file, use_kokoro=not args.no_tts)


if __name__ == "__main__":
    main()
