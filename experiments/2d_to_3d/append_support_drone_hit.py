"""Add a short, recoverable airframe stagger without interrupting the rotors."""
import argparse
from copy import deepcopy
from pathlib import Path

from scipy.spatial.transform import Rotation

from glb_document import Glb


def append_hit(model):
    animations = model.doc["animations"]
    if any(clip["name"] == "Hit" for clip in animations):
        raise ValueError("Hit already present")
    hit = deepcopy(next(clip for clip in animations if clip["name"] == "Shoot"))
    hit["name"] = "Hit"
    times = (0.0, 0.06, 0.15, 0.32, 0.48, 2 / 3)
    time_accessor = model.add_floats(times, len(times))
    model.doc["accessors"][time_accessor].update(min=[times[0]], max=[times[-1]])
    translation = [(0, 0, 0), (0.10, -0.07, 0.06), (0.08, -0.10, 0.03),
                   (-0.025, 0.02, 0), (0, 0, 0), (0, 0, 0)]
    attitude = [(0, 0, 0), (9, -6, -19), (6, -4, -13),
                (-2, 1, 5), (0, 0, 0), (0, 0, 0)]
    for channel in hit["channels"]:
        target = channel["target"]
        if model.doc["nodes"][target["node"]]["name"] != "TreatmentFlight":
            continue
        is_rotation = target["path"] == "rotation"
        values = Rotation.from_euler("xyz", attitude, degrees=True).as_quat() if is_rotation else translation
        sampler = hit["samplers"][channel["sampler"]]
        sampler.update(input=time_accessor, interpolation="LINEAR",
                       output=model.add_floats([value for key in values for value in key],
                                               len(times), "VEC4" if is_rotation else "VEC3"))
    animations.append(hit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write the candidate GLB on E:")
    model = Glb(args.source)
    append_hit(model)
    model.save(args.output)
