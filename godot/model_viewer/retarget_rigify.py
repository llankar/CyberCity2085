"""Transfer the CyberCity Rigify action library to a skinned Mixamo GLB."""

import argparse
import json
from pathlib import Path
import struct
from functools import cached_property

import numpy as np
from scipy.spatial.transform import Rotation, Slerp


CLIPS = {
    "Hard stand": "Idle",
    "Walk (1_24)": "Walk",
    "Run (1_18)": "Run",
    "ShootStudy": "Shoot",
    "MeleeStudy": "Melee",
    "CoverStudy": "CoverStudy",
    "CoverEnterStudy": "CoverEnter",
    "CoverExitStudy": "CoverExit",
    "HitStudy": "Hit",
    "DeathStudy": "Death",
    "PsiCast": "PsiCast",
    "MedicalAidPrototype": "MedicalAid",
}

CORE = {
    "Hips": ("DEF-spine", "Spine"),
    "Spine": ("DEF-spine.001", "Spine1"),
    "Spine1": ("DEF-spine.002", "Spine2"),
    "Spine2": ("DEF-spine.003", "Neck"),
    "Neck": ("DEF-spine.005", "Head"),
    "Head": ("DEF-spine.006", "HeadTop_End"),
}
LIMBS = {
    "Shoulder": ("shoulder", "Arm"),
    "Arm": ("upper_arm", "ForeArm"),
    "ForeArm": ("forearm", "Hand"),
    "Hand": ("hand", "HandMiddle1"),
    "UpLeg": ("thigh", "Leg"),
    "Leg": ("shin", "Foot"),
    "Foot": ("foot", "ToeBase"),
    "ToeBase": ("toe", "Toe_End"),
}
FINGERS = {"Thumb": "thumb", "Index": "f_index", "Middle": "f_middle",
           "Ring": "f_ring", "Pinky": "f_pinky"}


class Glb:
    def __init__(self, path):
        with path.open("rb") as stream:
            magic, version, _ = struct.unpack("<4sII", stream.read(12))
            length, tag = struct.unpack("<I4s", stream.read(8))
            if (magic, version, tag) != (b"glTF", 2, b"JSON"):
                raise ValueError(f"Expected a GLB 2.0 file: {path}")
            self.data = json.loads(stream.read(length))
            length, tag = struct.unpack("<I4s", stream.read(8))
            if tag != b"BIN\0":
                raise ValueError(f"Missing binary data: {path}")
            self.binary = bytearray(stream.read(length))
        self.nodes = self.data["nodes"]
        self.indices = {node["name"]: i for i, node in enumerate(self.nodes) if "name" in node}
        self.parents = {child: i for i, node in enumerate(self.nodes) for child in node.get("children", [])}
        self.rest_rot = [Rotation.from_quat(n.get("rotation", [0, 0, 0, 1])) for n in self.nodes]
        self.rest_pos = np.array([n.get("translation", [0, 0, 0]) for n in self.nodes])

    def accessor(self, index):
        acc = self.data["accessors"][index]
        view = self.data["bufferViews"][acc["bufferView"]]
        components = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[acc["type"]]
        if acc["componentType"] != 5126 or view["buffer"] != 0:
            raise ValueError("Expected floating-point animation data in the GLB buffer")
        offset = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.ndarray((acc["count"], components), dtype="<f4", buffer=self.binary,
                          offset=offset, strides=(view.get("byteStride", components * 4), 4))

    def append(self, values, kind):
        values = np.asarray(values, dtype="<f4")
        offset = len(self.binary)
        self.binary.extend(values.tobytes())
        views = self.data["bufferViews"]
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(self.binary) - offset})
        acc = {"bufferView": len(views) - 1, "componentType": 5126, "count": len(values), "type": kind}
        if kind == "SCALAR":
            acc.update(min=[float(values[0])], max=[float(values[-1])])
        self.data["accessors"].append(acc)
        return len(self.data["accessors"]) - 1

    def pose(self, rotations, positions):
        world = {}

        def visit(index):
            if index not in world:
                rot, pos = rotations[index], positions[index]
                if index in self.parents:
                    parent_rot, parent_pos = visit(self.parents[index])
                    rot, pos = parent_rot * rot, parent_pos + parent_rot.apply(pos)
                world[index] = rot, pos
            return world[index]

        return [visit(i) for i in range(len(self.nodes))]

    @cached_property
    def rest(self):
        return self.pose(self.rest_rot, self.rest_pos)

    def evaluate(self, animation, frame_times):
        rotations = list(self.rest_rot)
        positions = [pos for pos in self.rest_pos]
        for channel in animation["channels"]:
            target = channel["target"]
            path = target["path"]
            if path not in ("rotation", "translation"):
                continue
            index = target["node"]
            sampler = animation["samplers"][channel["sampler"]]
            times = self.accessor(sampler["input"]).ravel()
            values = self.accessor(sampler["output"])
            interpolation = sampler.get("interpolation", "LINEAR")
            if len(times) == 1 or interpolation == "STEP":
                sample = np.searchsorted(times, frame_times, side="right") - 1
                values = values[np.clip(sample, 0, len(times) - 1)]
                if path == "rotation":
                    values = Rotation.from_quat(values)
            elif interpolation != "LINEAR":
                raise ValueError(f"Unsupported animation interpolation: {interpolation}")
            elif path == "rotation":
                values = Slerp(times, Rotation.from_quat(values))(np.clip(frame_times, times[0], times[-1]))
            else:
                values = np.column_stack([np.interp(frame_times, times, column) for column in values.T])
            if path == "rotation":
                rotations[index] = values
            else:
                positions[index] = values
        return self.pose(rotations, positions)

    def write(self, path):
        self.data["buffers"][0]["byteLength"] = len(self.binary)
        payload = json.dumps(self.data, separators=(",", ":"), allow_nan=False).encode()
        payload += b" " * (-len(payload) % 4)
        with path.open("wb") as stream:
            stream.write(struct.pack("<4sIII4s", b"glTF", 2, 28 + len(payload) + len(self.binary),
                                     len(payload), b"JSON"))
            stream.write(payload)
            stream.write(struct.pack("<I4s", len(self.binary), b"BIN\0"))
            stream.write(self.binary)


def bone_map(source, target):
    entries = dict(CORE)
    for side, suffix in (("Left", "L"), ("Right", "R")):
        for name, (source_bone, child) in LIMBS.items():
            entries[side + name] = (f"DEF-{source_bone}.{suffix}", side + child)
        for finger, source_bone in FINGERS.items():
            for joint in range(1, 4):
                name = f"{side}Hand{finger}"
                entries[name + str(joint)] = (f"DEF-{source_bone}.{joint:02d}.{suffix}", name + str(joint + 1))
    return {target.indices["mixamorig:" + bone]: (source.indices[source_bone], target.indices["mixamorig:" + child])
            for bone, (source_bone, child) in entries.items()}


def swing_between(first, second):
    first = first / np.linalg.norm(first)
    second = second / np.linalg.norm(second)
    axis = np.cross(first, second)
    magnitude = np.linalg.norm(axis)
    dot = float(first @ second)
    if magnitude < 1e-8:
        if dot > 0:
            return Rotation.identity()
        basis = np.eye(3)[np.argmin(np.abs(first))]
        axis = np.cross(first, basis)
        return Rotation.from_rotvec(axis / np.linalg.norm(axis) * np.pi)
    return Rotation.from_rotvec(axis / magnitude * np.arctan2(magnitude, dot))


def forward_alignment(source, target):
    def lateral(glb, first, second):
        vector = glb.rest[glb.indices[first]][1] - glb.rest[glb.indices[second]][1]
        return vector * [1, 0, 1]

    return swing_between(lateral(source, "DEF-thigh.L", "DEF-thigh.R"),
                         lateral(target, "mixamorig:LeftUpLeg", "mixamorig:RightUpLeg"))


def reference_orientations(source, target, mapping, alignment, reference):
    # Align upper limbs to the donor T pose so its animation can lower them naturally.
    # Preserve the target's leg lengths and bind offsets.
    offsets = {}
    mapped_sources = {index: source_index for index, (source_index, _) in mapping.items()}
    for index, (source_index, child) in mapping.items():
        source_basis = alignment * reference[source_index][0][0]
        neutral = target.rest[index][0]
        name = target.nodes[index]["name"]
        if any(name.endswith(part) for part in ("Arm", "ForeArm", "Hand")) and child in mapped_sources:
            a = target.rest[child][1] - target.rest[index][1]
            b = reference[mapped_sources[child]][1][0] - reference[source_index][1][0]
            neutral = swing_between(a, alignment.apply(b)) * neutral
        offsets[index] = source_basis.inv() * neutral
    return offsets


def add_track(clip, target, animation_input, index, path, values, kind):
    clip["channels"].append({"sampler": len(clip["samplers"]), "target": {"node": index, "path": path}})
    clip["samplers"].append({"input": animation_input, "output": target.append(values, kind),
                             "interpolation": "LINEAR"})


def correct_grip_thumbs(target, world, frame_count, clip_name):
    """Keep the thumbs beside the index fingers on the target's own gloves."""
    overrides = {}
    if clip_name not in ("Shoot", "Melee"):
        return overrides
    for side in ("Left", "Right"):
        prefix = f"mixamorig:{side}Hand"
        thumb = [target.indices[prefix + f"Thumb{joint}"] for joint in range(1, 5)]
        index_root, index_middle, middle_root = (
            target.indices[prefix + name] for name in ("Index1", "Index2", "Middle1")
        )
        thumb_offsets = target.rest_pos[thumb]
        glove_width = np.linalg.norm(target.rest_pos[index_root] - target.rest_pos[middle_root])
        radial = target.rest_pos[index_root] - target.rest_pos[middle_root]
        radial /= glove_width
        hand = target.indices[prefix]
        index_rotation = world(hand).inv() * world(index_root)
        fraction = 0.30 if clip_name == "Shoot" else 0.60
        contact = (target.rest_pos[index_root]
                   + fraction * index_rotation.apply(target.rest_pos[index_middle])
                   + radial * glove_width * 0.42)
        # Solve in the wrist's local frame. Start from the bind rotations so
        # the donor's thumb twist does not carry into the skinned glove.
        joint_limits = np.deg2rad([48.0, 42.0, 46.0])
        keys = [[] for _ in thumb[:3]]
        for frame in range(frame_count):
            local = [target.rest_rot[index] for index in thumb[:3]]
            for _ in range(8):
                for joint in (2, 1, 0):
                    rotations = [Rotation.identity()]
                    points = [thumb_offsets[0]]
                    for part, rotation in enumerate(local):
                        rotations.append(rotations[-1] * rotation)
                        points.append(points[-1] + rotations[-1].apply(thumb_offsets[part + 1]))
                    actual = points[-1] - points[joint]
                    desired = contact[frame] - points[joint]
                    if min(np.linalg.norm(actual), np.linalg.norm(desired)) < 1e-8:
                        continue
                    parent = rotations[joint]
                    correction = swing_between(parent.inv().apply(actual), parent.inv().apply(desired))
                    step = correction.as_rotvec()
                    step *= min(0.65, np.deg2rad(18.0) / max(np.linalg.norm(step), 1e-8))
                    rest = target.rest_rot[thumb[joint]]
                    relative = (rest.inv() * Rotation.from_rotvec(step) * local[joint]).as_rotvec()
                    relative *= min(1.0, joint_limits[joint] / max(np.linalg.norm(relative), 1e-8))
                    local[joint] = rest * Rotation.from_rotvec(relative)
            for joint, rotation in enumerate(local):
                keys[joint].append(rotation.as_quat())
        overrides.update({index: np.asarray(values) for index, values in zip(thumb, keys)})
    return overrides


def transfer(source, target):
    originals = {clip["name"]: clip for clip in source.data["animations"]}
    mapping = bone_map(source, target)
    alignment = forward_alignment(source, target)
    reference = source.evaluate(originals["T_pose"], np.array([0.0]))
    offsets = reference_orientations(source, target, mapping, alignment, reference)
    dst_hips = target.indices["mixamorig:Hips"]
    src_hips = mapping[dst_hips][0]
    scale = target.rest[dst_hips][1][1] / reference[src_hips][1][0, 1]
    result = []
    for original, name in CLIPS.items():
        animation = originals[original]
        duration = max(float(source.accessor(sampler["input"])[-1, 0]) for sampler in animation["samplers"])
        duration = max(duration, 1.0 / 30.0)
        times = np.linspace(0, duration, max(2, round(duration * 30) + 1))
        frames = source.evaluate(animation, times)
        clip = {"name": name, "samplers": [], "channels": []}
        animation_input = target.append(times, "SCALAR")
        desired = {}

        def world(index):
            if index not in desired:
                if index in mapping:
                    desired[index] = alignment * frames[mapping[index][0]][0] * offsets[index]
                elif index in target.parents:
                    desired[index] = world(target.parents[index]) * target.rest_rot[index]
                else:
                    desired[index] = target.rest_rot[index]
            return desired[index]

        grip_keys = correct_grip_thumbs(target, world, len(times), name)
        for index in mapping:
            parent = world(target.parents[index])
            keys = grip_keys.get(index)
            if keys is None:
                keys = (parent.inv() * world(index)).as_quat()
            # Keep neighboring keys in the same quaternion hemisphere.
            signs = np.where(np.sum(keys[1:] * keys[:-1], axis=1) < 0, -1.0, 1.0)
            keys[1:] *= np.cumprod(signs)[:, np.newaxis]
            add_track(clip, target, animation_input, index, "rotation", keys, "VEC4")
        displacement = alignment.apply(frames[src_hips][1] - reference[src_hips][1][0]) * scale
        if name in ("Walk", "Run"):
            # Godot moves the actor along its route; preserve the gait's vertical motion.
            displacement[:, 2] -= np.linspace(displacement[0, 2], displacement[-1, 2], len(times))
            displacement[:, 0] -= displacement[:, 0].mean()
        hips = target.rest_pos[dst_hips] + world(target.parents[dst_hips]).inv().apply(displacement)
        add_track(clip, target, animation_input, dst_hips, "translation", hips, "VEC3")
        result.append(clip)
    target.data["animations"] = result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rigify_source", type=Path)
    parser.add_argument("mixamo_target", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() in (args.rigify_source.resolve(), args.mixamo_target.resolve()):
        parser.error("Choose an output path distinct from both inputs")
    source = Glb(args.rigify_source)
    target = Glb(args.mixamo_target)
    transfer(source, target)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    target.write(args.output)
    print(f"{len(CLIPS)} clips: {', '.join(CLIPS.values())}")


if __name__ == "__main__":
    main()
