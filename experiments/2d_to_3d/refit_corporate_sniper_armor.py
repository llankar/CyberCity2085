"""Refit the helmets and shoulder plates of the two corporate sniper rigs."""
import argparse
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from glb_document import Glb
from reshape_allied_chassis import smooth_between


def body_primitive(actor):
    primitives = (primitive for mesh in actor.doc["meshes"] for primitive in mesh["primitives"]
                  if "JOINTS_0" in primitive["attributes"])
    return max(primitives, key=lambda primitive:
               actor.doc["accessors"][primitive["attributes"]["POSITION"]]["count"])


def refit(actor, faction):
    attributes = body_primitive(actor)["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    joint_names = [actor.doc["nodes"][index]["name"] for index in actor.doc["skins"][0]["joints"]]
    joint_index = attributes["JOINTS_0"]
    joint_type = actor.doc["accessors"][joint_index]["componentType"]
    joints = np.frombuffer(actor.values(joint_index), {5121: "u1", 5123: "<u2"}[joint_type]).reshape(-1, 4)
    weights = np.frombuffer(actor.values(attributes["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    head = np.sum(weights * (joints == joint_names.index("Head")), axis=1)
    shoulder_ids = [joint_names.index(name) for name in ("clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r")]
    shoulders = np.sum(weights * np.isin(joints, shoulder_ids), axis=1)
    y = position[:, 1]
    plates = shoulders * smooth_between(y, 1.15, 1.45)
    helmet = head * smooth_between(y, 1.46, 1.62)
    if faction == "corp_37":
        # Low, wide sensor housing and broad shoulder plates.
        width = 1 + .26 * plates + .22 * helmet
        y -= .09 * helmet * smooth_between(y, 1.57, 1.80)
    else:
        # Higher helmet crest and narrower faceplate on the Samurai armor.
        width = 1 + .16 * plates - .15 * helmet
        y += .12 * helmet * smooth_between(y, 1.58, 1.80)
    position[:, 0] *= width
    normal[:, 0] /= width
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    for name, data in (("POSITION", position), ("NORMAL", normal)):
        index = actor.add_floats(data.ravel(), len(data), "VEC3")
        attributes[name] = index
        if name == "POSITION":
            actor.doc["accessors"][index].update(min=data.min(0).tolist(), max=data.max(0).tolist())


def finish_plates(actor, faction):
    primitive = body_primitive(actor)
    attributes = primitive["attributes"]
    positions = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
    uv = np.frombuffer(actor.values(attributes["TEXCOORD_0"]), "<f4").reshape(-1, 2)
    index_type = actor.doc["accessors"][primitive["indices"]]["componentType"]
    faces = np.frombuffer(actor.values(primitive["indices"]), {5123: "<u2", 5125: "<u4"}[index_type]).reshape(-1, 3)
    material = actor.doc["materials"][primitive["material"]]["pbrMetallicRoughness"]
    image_index = actor.doc["textures"][material["baseColorTexture"]["index"]]["source"]
    view = actor.doc["bufferViews"][actor.doc["images"][image_index]["bufferView"]]
    start = view.get("byteOffset", 0)
    image = Image.open(io.BytesIO(actor.bin[start:start + view["byteLength"]])).convert("RGBA")
    mask_image = Image.new("L", image.size)
    draw = ImageDraw.Draw(mask_image)
    pixels_uv = np.rint(uv * (np.asarray(image.size) - 1)).astype(int)
    # Limit the refinish to the helmet crown and broad upper plating.
    height = positions[faces, 1].mean(axis=1)
    for face, face_height in zip(faces[height > 1.16], height[height > 1.16]):
        draw.polygon([tuple(point) for point in pixels_uv[face]], fill=255 if face_height > 1.57 else 153)
    mask = np.asarray(mask_image.filter(ImageFilter.GaussianBlur(1)), dtype=np.float32)[:, :, None] / 255
    pixels = np.array(image)
    rgb = pixels[:, :, :3].astype(np.float32)
    value = rgb @ np.array([.2126, .7152, .0722])
    if faction == "corp_37":
        finish = np.clip(value[:, :, None] * [.80, 1.04, 1.18] + [26, 34, 39], 0, 255)
    else:
        finish = np.clip(value[:, :, None] * [1.32, .62, .83] + [34, 10, 19], 0, 255)
    pixels[:, :, :3] = np.rint(rgb + (finish - rgb) * mask).astype(np.uint8)
    encoded = io.BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    view.update(byteOffset=len(actor.bin), byteLength=len(encoded.getbuffer()))
    actor.bin.extend(encoded.getbuffer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("faction", choices=("corp_37", "corp_samurai"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--geometry-only", action="store_true")
    args = parser.parse_args()
    actor = Glb(args.source)
    refit(actor, args.faction)
    if not args.geometry_only:
        finish_plates(actor, args.faction)
    actor.save(args.output)
