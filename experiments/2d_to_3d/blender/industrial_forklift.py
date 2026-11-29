"""Place a static forklift within its surveyed rectangular footprint."""
import math

import bpy

from create_hardsurface_crate import box


def build_forklift(group, identifier, x, y, w, d, skin, frame):
    vertical = d > w
    length, width = (d,w) if vertical else (w,d)
    group.location = (x,y,0)
    group.rotation_euler.z = math.pi/2 if vertical else 0
    parts = [
        ("counterweight", (-length*.19,0,.28), (length*.27,width*.40,.23), skin),
        ("overhead guard", (-length*.11,0,.93), (length*.21,width*.33,.039), frame),
        ("seat cushion", (-length*.15,0,.55), (length*.09,width*.16,.048), frame),
        ("seat back", (-length*.23,0,.64), (length*.026,width*.16,.10), frame),
        ("lifting carriage", (length*.16,0,.26), (length*.044,width*.32,.064), frame),
    ]
    for side in (-1, 1):
        parts.append(("mast rail", (length*.14,side*width*.245,.58),
                      (length*.039,width*.049,.57), frame))
        for along in (-.29,.07):
            parts.append(("guard post", (length*along,side*width*.294,.71),
                          (length*.026,width*.029,.21), frame))
    parts.extend(("fork", (length*.30,width*side*.19,.09),
                  (length*.19,width*.064,.034), frame) for side in (-1,1))
    for label, position, size, material in parts:
        box(identifier + " " + label, position, size, material).parent = group

    wheel_radius = min(.17, length*.14)
    wheel_depth = width*.14
    for axle in (-.30,.10):
        for side in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=16, radius=wheel_radius, depth=wheel_depth,
                location=(length*axle,width*side*.39,wheel_radius),
                rotation=(math.pi/2,0,0),
            )
            wheel = bpy.context.object
            wheel.name = identifier + " wheel"
            wheel.data.materials.append(frame)
            wheel.parent = group
