"""Regression tests for the offline portrait transfer, using synthetic surfaces."""
import importlib.util
from pathlib import Path

import numpy as np


path = Path(__file__).parents[1] / "experiments/2d_to_3d/studio_surface_fit.py"
spec = importlib.util.spec_from_file_location("studio_surface_fit", path)
fit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fit)


def surface(radius):
    a, z = np.meshgrid(np.linspace(-1.48, 1.48, 54), np.linspace(5.85, 8.18, 60))
    return np.column_stack((radius*np.sin(a.ravel()), -.52-radius*np.cos(a.ravel()), z.ravel()))


def test_identical_surface_stationary_and_input_order_independent():
    source = surface(.9)
    assert np.max(abs(fit.surface_fit(source, source[::-1]))) < 1e-8


def test_fit_reduces_radial_error_and_keeps_contact_zones_fixed():
    source = surface(.9)
    target = surface(.96)
    offsets = fit.surface_fit(source, target, lip_margin=.074)
    assert np.linalg.norm(offsets, axis=1).max() <= .052001
    assert np.allclose(offsets[:, 2], 0)
    x, _, z = source.T
    contacts = ((z < 5.98) | (z > 7.96)
                | ((abs(z-6.604) < .158) & (abs(x) < .306))
                | ((abs(z-7.284) < .079) & (abs(abs(x)-.30) < .17)))
    assert np.allclose(offsets[contacts], 0)
    after = fit.polar(source+offsets)[2]
    assert np.mean(abs(after-.96)) < .05
    assert np.allclose(offsets[:, 0].reshape(60, 54), -offsets[:, 0].reshape(60, 54)[:, ::-1])
