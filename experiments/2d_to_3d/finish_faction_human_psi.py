"""Fit the authored cast to faction bodies and grade their existing uniform atlases."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from append_agent_psi import append_cast, casting_gesture
from compact_glb import compact
from glb_document import Glb


FACTIONS = {
    "corp_37": ((.88, 1.08, 1.41), .06),
    "corp_samurai": ((1.38, .77, 1.12), .11),
}


def grade_uniform(actor, color):
    texture = actor.doc["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = actor.doc["images"][actor.doc["textures"][texture]["source"]]
    view = actor.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(actor.bin[start:start + view["byteLength"]])) as source:
        pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    luminance = rgb @ np.array([.2126, .7152, .0722])
    saturation = rgb.max(axis=2) - rgb.min(axis=2)
    strength = .76 * np.clip((luminance - 18) / 42, 0, 1) * np.clip((214 - luminance) / 48, 0, 1)
    strength *= 1 - .45 * np.clip((saturation - 44) / 70, 0, 1)
    shaded = rgb + strength[..., None] * (luminance[..., None] * color - rgb)
    pixels[..., :3] = np.rint(np.clip(shaded, 0, 255)).astype(np.uint8)
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    view.update(byteOffset=len(actor.bin), byteLength=encoded.tell())
    actor.bin.extend(encoded.getbuffer())
    image["mimeType"] = "image/png"


def tailor_upper_uniform(actor, taper):
    primitive, = actor.doc["meshes"][0]["primitives"]
    attributes = primitive["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    height = float(position[:, 1].max())
    start, width = height * .60, height * .28
    band = np.clip((position[:, 1] - start) / width, 0, 1)
    scale = 1 - taper * band**2 * (3 - 2 * band)
    slope = -taper * 6 * band * (1 - band) / width
    normal[:, 0] /= scale
    normal[:, 1] -= normal[:, 0] * position[:, 0] * slope
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    position[:, 0] *= scale
    for name, array in (("POSITION", position), ("NORMAL", normal)):
        index = attributes[name]
        actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
        view = actor.doc["bufferViews"][actor.doc["accessors"][index]["bufferView"]]
        view.update(byteOffset=len(actor.bin), byteLength=array.nbytes)
        actor.bin.extend(array.astype("<f4", copy=False).tobytes())
    actor.doc["accessors"][attributes["POSITION"]].update(
        min=position.min(axis=0).tolist(), max=position.max(axis=0).tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    gestures = casting_gesture(Glb(args.source / "enemy_psi.glb"))
    for faction, (color, taper) in FACTIONS.items():
        actor = Glb(args.source / f"enemy_{faction}_commander.glb")
        tailor_upper_uniform(actor, taper)
        grade_uniform(actor, color)
        append_cast(actor, gestures)
        output = args.staging / f"enemy_{faction}_psi.glb"
        actor.save(output)
        output.write_bytes(compact(output.read_bytes())[0])
        print(output.name)


if __name__ == "__main__":
    main()
