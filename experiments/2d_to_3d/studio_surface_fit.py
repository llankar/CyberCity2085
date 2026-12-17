"""Smooth radial correspondence between a solved face and a rigged head.

Inputs are decimetres in the studio coordinate frame (X lateral, -Y front,
Z height). Only the outer radial envelope drives the fit. Keep the same
delta on every expression and preserve contact zones and collar attachments.
"""
import numpy as np


def ramp(a, b, x):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t*t*(3.-2.*t)


def polar(points):
    x, back, height = points.T
    return np.arctan2(np.abs(x), -back-.52), height, np.hypot(x, back+.52)


def envelope(points, grid):
    angle, height, radius = polar(points)
    valid = (height > 5.94) & (height < 8.13) & (points[:, 1] < -.55)
    angle, height, radius = angle[valid], height[valid], radius[valid]
    result = []
    for a, z in grid:
        distance = ((angle-a)/.085)**2 + ((height-z)/.079)**2
        # The outermost samples avoid teeth, internal nostrils and mouth.
        result.append(np.max(radius - .033*distance))
    return np.array(result)


def surface_fit(source, target, *, lip_margin=0.):
    angles = np.linspace(0, 1.46, 26)
    heights = np.linspace(6.11, 7.93, 34)
    grid = np.stack(np.meshgrid(angles, heights), axis=-1).reshape(-1, 2)
    original = envelope(source, grid)
    goal = envelope(target, grid)
    residual = (goal-original).reshape(len(heights), len(angles))
    # Smooth over multiple mesh rings. Limit the displacement to 5.2 mm.
    for _ in range(2):
        pad = np.pad(residual, 1, mode="edge")
        residual = (.5*residual + .125*(pad[1:-1, :-2]+pad[1:-1, 2:]
                                         +pad[:-2, 1:-1]+pad[2:, 1:-1]))
    a, z, radius = polar(source)
    x, back = source[:, 0], source[:, 1]
    row = np.clip((z-heights[0])/(heights[1]-heights[0]), 0, len(heights)-1.001)
    col = np.clip(a/angles[1], 0, len(angles)-1.001)
    i, j = row.astype(int), col.astype(int)
    delta = sum(residual[i+r, j+c]*(1-abs(row-i-r))*(1-abs(col-j-c))
                for r in (0, 1) for c in (0, 1))
    falloff = ramp(5.98, 6.24, z)*ramp(7.96, 7.56, z)*ramp(.64, 1.04, -back)
    eye = ramp(.32, .17, abs(abs(x)-.30))*ramp(.187, .079, abs(z-7.284))
    lips = ramp(.39+lip_margin, .232+lip_margin, abs(x))*ramp(.175+lip_margin, .084+lip_margin, abs(z-6.604))
    shift = .052*np.tanh(delta/.056)*falloff*(1-eye)*(1-lips)
    return np.column_stack((x, back+.52, np.zeros_like(z)))*(shift/np.maximum(radius, .01))[:, None]
