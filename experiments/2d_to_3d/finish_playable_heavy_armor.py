"""Regrade selected actor textures for tactical visibility."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def finish(source, output, profile="heavy"):
    model = Glb(source)
    materials = model.doc["materials"]
    if profile in {"rook", "aegis"}:
        materials = [material for material in materials if material.get("name") == "Material_0"]
    material, = materials
    pbr = material["pbrMetallicRoughness"]
    texture = model.doc["textures"][pbr["baseColorTexture"]["index"]]
    image = model.doc["images"][texture["source"]]
    view = model.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as original:
        pixels = np.array(original.convert("RGBA"))

    rgb = pixels[:, :, :3].astype(np.float32) / 255.0
    red, green, blue = np.moveaxis(rgb, -1, 0)
    # Feather the color selection to preserve chipped edges and painted wear.
    if profile == "standard":
        mask = np.clip((np.minimum(green, blue) - red) * 10, 0, 1)
        graded = np.clip(rgb * [1.0, 1.30, 1.52], 0, 1)
        pbr["metallicFactor"] = .55
    elif profile in {"k9-iff", "titan-iff"}:
        # Keep joints dark while separating the allied armor panels from their hostile donors.
        luminance = rgb @ np.array([.2126, .7152, .0722])
        mask = np.clip((luminance - .19) * 4.5, 0, 1)
        if profile == "k9-iff":
            graded = luminance[:, :, None] * [0.46, 1.28, 1.55] + [.025, .09, .11]
        else:
            graded = luminance[:, :, None] * [1.50, 1.16, .60] + [.13, .07, .018]
        graded = np.clip(graded, 0, 1)
        pbr["metallicFactor"] = .34
    elif profile in {"corp-rail", "samurai-rail"}:
        # Refinish the broad metal panels and retain the colored sensors.
        neutral = rgb.max(axis=2) - rgb.min(axis=2)
        mask = np.clip((.23 - neutral) * 7, 0, 1)
        mask *= np.clip((rgb.mean(axis=2) - .16) * 5, 0, 1)
        tint = [.79, 1.16, 1.41] if profile == "corp-rail" else [1.32, .78, 1.17]
        graded = np.clip(rgb * tint, 0, 1)
        pbr["metallicFactor"] = .40
    elif profile == "novatek":
        # Cool implants and oxidized armor surround warmer exposed tissue.
        neutral = rgb.max(axis=2) - rgb.min(axis=2)
        mask = np.clip((.27 - neutral) * 5, 0, 1)
        mask *= np.clip((rgb.mean(axis=2) - .11) * 4, 0, 1)
        graded = np.clip(rgb * [.78, 1.28, 1.24] + [.005, .042, .046], 0, 1)
        pbr["metallicFactor"] = .29
    elif profile == "buggy":
        mask = np.clip((np.minimum(red, green) - blue - .025) * 9, 0, 1)
        mask *= np.clip((green - .68 * red) * 9, 0, 1)
        graded = np.clip(rgb * [1.42, 1.78, 1.47] + [.035, .065, .045], 0, 1)
        pbr["metallicFactor"] = .24
    elif profile == "infiltrator":
        saturation = rgb.max(axis=2) - rgb.min(axis=2)
        mask = np.clip((.19 - saturation) * 7, 0, 1)
        mask *= np.clip((.66 - rgb.max(axis=2)) * 4, 0, 1)
        graded = np.clip(rgb * [1.06, 1.10, 1.35], 0, 1)
    elif profile == "trench-sniper":
        # Lift the gray-blue fabric and keep warm details and bright trim.
        mask = np.clip((blue - red + .035) * 9, 0, 1)
        mask *= np.clip((.72 - rgb.max(axis=2)) * 4, 0, 1)
        graded = np.clip(rgb * [1.08, 1.32, 1.45] + [.035, .075, .095], 0, 1)
    elif profile == "aegis":
        # Refinish the pale armor as brass while retaining the joints, optics and shield.
        neutral = rgb.max(axis=2) - rgb.min(axis=2)
        mask = np.clip((.27 - neutral) * 5, 0, 1)
        mask *= np.clip((rgb.mean(axis=2) - .36) * 4, 0, 1)
        graded = np.clip(rgb * [1.01, .70, .31], 0, 1)
    elif profile == "rook":
        mask = np.clip((green - np.maximum(red, blue)) * 14, 0, 1)
        mask *= np.clip((.78 - green) * 5, 0, 1)
        graded = np.clip(rgb * [.88, 1.35, 1.20] + [.015, .09, .055], 0, 1)
    elif profile == "cyber-doc":
        # Cool, neutral fabric becomes indigo while existing cyan hardware stays distinct.
        neutral = rgb.max(axis=2) - rgb.min(axis=2)
        mask = np.clip((.14 - neutral) * 9, 0, 1)
        mask *= np.clip((rgb.mean(axis=2) - .24) * 5, 0, 1)
        graded = np.clip(rgb * [.62, .60, .98] + [.035, .025, .09], 0, 1)
    else:
        mask = np.clip((red - green - .035) * 7, 0, 1)
        mask *= np.clip((green - blue - .045) * 7, 0, 1)
        graded = np.clip(rgb * [1.32, 1.09, .90], 0, 1)
        pbr["metallicFactor"] = .55
    pixels[:, :, :3] = np.rint(255 * (rgb + (graded - rgb) * mask[:, :, None]))
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    data = encoded.getvalue()
    image["mimeType"] = "image/png"
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view["byteOffset"] = len(model.bin)
    view["byteLength"] = len(data)
    model.bin.extend(data)
    model.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", choices=("heavy", "standard", "infiltrator", "buggy", "trench-sniper", "rook", "aegis", "cyber-doc", "corp-rail", "samurai-rail", "novatek", "k9-iff", "titan-iff"), default="heavy")
    args = parser.parse_args()
    finish(args.source, args.output, args.profile)
