"""Generate one experimental Hunyuan mesh per combat atlas on E:."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

from PIL import Image

import run_hunyuan_shape


def extract_idle(metadata_path: Path, project: Path, destination: Path) -> None:
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    width, height = metadata["frame_size"]
    directions = metadata["directions"].split(",")
    frame = metadata["animations"]["idle"]["rows"][directions.index("SE")][0]
    with Image.open(project / metadata["texture"]) as atlas:
        columns = atlas.width // width
        row, column = divmod(frame, columns)
        left, top = column * width, row * height
        sprite = atlas.crop((left, top, left + width, top + height)).convert("RGBA")
    bounds = sprite.getbbox()
    if bounds is None:
        raise ValueError(f"Empty reference for {metadata_path.stem}")
    sprite.crop(bounds).save(destination)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=Path)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--representatives", action="store_true")
    parser.add_argument("--actor", help="Run only the atlas with this ID")
    parser.add_argument("--paint", action="store_true", help="Texture existing meshes with local Paint weights")
    parser.add_argument("--prepaint-mesh", action="store_true", help="Use the Blender-reduced prepaint/optimized.glb")
    args = parser.parse_args()
    if args.actor and args.representatives:
        parser.error("--actor and --representatives are mutually exclusive")
    if args.prepaint_mesh and not args.paint:
        parser.error("--prepaint-mesh requires --paint")
    lab = Path(os.environ["LAB"]).resolve()
    if lab != Path("/mnt/e/CyberCity2085-3d-lab"):
        raise ValueError("Actor generation must use the lab on E:")
    references = lab / "sources/actor_catalogue"
    output = lab / "generated/actor_catalogue"
    references.mkdir(parents=True, exist_ok=True)
    atlases = sorted((args.project / "assets/combat_visual/animations").glob("*.json"))
    if args.actor:
        atlases = [path for path in atlases if path.stem == args.actor]
    if not atlases:
        raise ValueError("No combat atlases found")
    if args.representatives:
        atlases = [
            next(path for path in atlases if path.stem.startswith(prefix + "_"))
            for prefix in ("agent", "enemy", "robot", "power", "vehicle")
        ]
    failures = []
    for metadata in atlases[:args.limit]:
        reference = references / f"{metadata.stem}.png"
        target = output / metadata.stem
        try:
            if args.paint:
                from run_hunyuan_paint168 import main as paint

                painted = target / ("paint_reduced" if args.prepaint_mesh else "paint")
                report = painted / "result.json"
                mesh = target / ("prepaint/optimized.glb" if args.prepaint_mesh else "mesh.glb")
                cleaned = target / "prepaint/cleanup_review/clean.glb"
                if args.prepaint_mesh and cleaned.is_file():
                    mesh = cleaned
                if report.exists():
                    evidence = json.loads(report.read_text(encoding="utf-8"))
                    texture = painted / "colour.png"
                    output_mesh = painted / "mesh.glb"
                    if (
                        evidence.get("status") == "PASS"
                        and texture.is_file()
                        and output_mesh.is_file()
                        and evidence.get("source_sha256") == hashlib.sha256(mesh.read_bytes()).hexdigest()
                        and evidence.get("reference_sha256") == hashlib.sha256(reference.read_bytes()).hexdigest()
                        and evidence.get("glb_sha256") == hashlib.sha256(output_mesh.read_bytes()).hexdigest()
                    ):
                        print(f"Reused textured {metadata.stem}", flush=True)
                        continue
                    raise RuntimeError(f"Preserve and inspect existing texture result: {report}")
                paint_environment = (
                    {"CYBERCITY_PAINT_COMPILED_INPAINT": "1"} if args.prepaint_mesh else {}
                )
                with patch.object(sys, "argv", [
                    "run_hunyuan_paint168", "--local-only", "--mesh", str(mesh),
                    "--reference", str(reference), "--output", str(painted), "--label", metadata.stem,
                ]), patch.dict(os.environ, paint_environment):
                    paint()
                continue
            extract_idle(metadata, args.project, reference)
            print(f"Generating {metadata.stem}", flush=True)
            with patch.object(sys, "argv", [
                "run_hunyuan_shape", "rook", "--reference", str(reference),
                "--output", str(target),
            ]):
                run_hunyuan_shape.main()
        except Exception as exc:
            failures.append(metadata.stem)
            print(f"{metadata.stem}: {exc}", file=sys.stderr, flush=True)
    if failures:
        raise RuntimeError(f"Failed actors: {', '.join(failures)}")


if __name__ == "__main__":
    main()
