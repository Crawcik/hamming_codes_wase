"""Render a manim scene and convert the result to a GIF.

Usage:
    python render_gif.py <file.py> <SceneName> [--fps N] [--width PX] [--output PATH]

Example:
    python render_gif.py data_bits_intro.py DataBitsIntro --fps 20 --width 960
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
MEDIA_DIR = PROJECT_DIR / "media"
GIF_DIR = MEDIA_DIR / "gifs"


def parse_args():
    parser = argparse.ArgumentParser(description="Render a manim scene to GIF.")
    parser.add_argument("file", type=Path, help="Python file with the scene")
    parser.add_argument("scene", help="Name of the scene class")
    parser.add_argument("--fps", type=int, default=30, help="GIF frame rate")
    parser.add_argument("--width", type=int, default=None,
                        help="GIF width in px (default: video width)")
    parser.add_argument("--output", type=Path, default=None,
                        help="Output GIF path (default: media/gifs/<Scene>.gif)")
    return parser.parse_args()


def find_executable(name):
    venv_path = PROJECT_DIR / ".venv" / "bin" / name
    if venv_path.exists():
        return str(venv_path)
    found = shutil.which(name)
    if found is None:
        sys.exit(f"Error: '{name}' not found.")
    return found


def run(command):
    print("$ " + " ".join(command))
    result = subprocess.run(command, cwd=PROJECT_DIR)
    if result.returncode != 0:
        sys.exit(f"Error: command failed with code {result.returncode}.")


def render_scene(scene_file, scene_name):
    manim = find_executable("manim")
    run([manim, "render", str(scene_file), scene_name])


def find_video(scene_file, scene_name):
    videos_dir = MEDIA_DIR / "videos" / scene_file.stem
    candidates = list(videos_dir.glob(f"*/{scene_name}.mp4"))
    if not candidates:
        sys.exit(f"Error: no rendered video for '{scene_name}' in {videos_dir}.")
    return max(candidates, key=lambda path: path.stat().st_mtime)


def build_filters(fps, width):
    filters = [f"fps={fps}"]
    if width is not None:
        filters.append(f"scale={width}:-1:flags=lanczos")
    base = ",".join(filters)
    return (f"{base},split[a][b];"
            f"[a]palettegen=stats_mode=diff[p];"
            f"[b][p]paletteuse=dither=sierra2_4a")


def convert_to_gif(video_path, gif_path, fps, width):
    ffmpeg = find_executable("ffmpeg")
    gif_path.parent.mkdir(parents=True, exist_ok=True)
    run([ffmpeg, "-y", "-loglevel", "error", "-i", str(video_path),
         "-filter_complex", build_filters(fps, width),
         "-loop", "0", str(gif_path)])


def main():
    args = parse_args()
    scene_file = args.file.resolve()
    if not scene_file.exists():
        sys.exit(f"Error: file '{args.file}' does not exist.")

    gif_path = args.output or GIF_DIR / f"{args.scene}.gif"

    render_scene(scene_file, args.scene)
    video_path = find_video(scene_file, args.scene)
    convert_to_gif(video_path, gif_path, args.fps, args.width)
    print(f"GIF saved to: {gif_path}")


if __name__ == "__main__":
    main()
