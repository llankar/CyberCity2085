"""Generate periodic material data from mathematical height fields, no source images."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

SIZE = 1024
ROOT = Path("godot/combat_missions_ui/cinematics/materials")


def generate():
    rng = np.random.default_rng(2085)
    y, x = np.indices((SIZE, SIZE), dtype=np.float32) / SIZE
    u, v = x * np.pi * 2, y * np.pi * 2

    def noise(sigma):
        layer = gaussian_filter(rng.standard_normal(x.shape), sigma=sigma, mode="wrap")
        return layer / layer.std()

    def write(name, light, roughness, height, wear):
        # Linear RGBA data. The alpha channel is a wear mask, never opacity.
        fields = np.stack([light, roughness, height, wear], axis=-1)
        packed = (np.clip(fields, 0, 1)*255).round().astype(np.uint8)
        Image.fromarray(packed).save(ROOT / ("studio_" + name + ".png"))

    ROOT.mkdir(exist_ok=True)
    grain, flecks, clouds = noise(.55), noise(2.7), noise(36)
    # Twill threads alternate over and under two strands.
    warp = np.cos(112*u+.18*clouds)
    weft = np.cos(112*v+.22*clouds)
    over = np.tanh(3*np.sin(28*(u-v)))
    twill = .24*((1+over)*warp+(1-over)*weft) + .11*grain
    write("twill", .5+.48*twill+.045*clouds, .75-.11*twill, .5+.57*twill, .07+.05*flecks)
    ribs = np.cos(64*u+.19*np.sin(3*v))
    loops = np.cos(121*v+1.6*np.sin(64*u))
    knit = .27*ribs+.14*loops+.066*grain
    write("knit", .5+knit, .86-.12*ribs, .5+knit, .05+.03*grain)
    # Broken creases in pebbled hide and intermittent areas of polish.
    valleys = np.exp(-5*np.abs(noise(13)+.18*flecks))
    hide = .53+.08*flecks+.035*grain-.37*valleys
    polish = np.clip(.46+.25*clouds+.1*flecks,0,1)
    write("hide", hide+.052*clouds, .56-.23*polish+.15*valleys, hide, .18*polish)
    # Fine rolled grain plus isolated scuffs, chipped enamel and abrasion.
    rolled = noise((.6,14))
    scratches = np.zeros_like(x)
    for _ in range(195):
        a,b = rng.integers(0,SIZE,2)
        length = rng.integers(6,106)
        t = np.arange(length)
        angle = rng.uniform(-np.pi,np.pi)
        scratches[(a+t*np.sin(angle)).astype(int)%SIZE,
                  (b+t*np.cos(angle)).astype(int)%SIZE] = np.sin(np.pi*t/length)
    scuff = gaussian_filter(scratches,.65,mode="wrap")
    chips = np.clip((flecks+.45*clouds+.15*grain-2.37)*1.95,0,1)
    wear = np.clip(1.7*scuff+chips,0,1)
    write("alloy", .49+.035*rolled+.05*clouds+.024*grain+.21*wear,
          .38+.055*clouds+.043*rolled-.21*wear, .54-.41*wear+.018*rolled, wear)

    # Oracle's waxed canvas. Flattened yarns, oil-darkened areas and
    # fine pale lines where repeated folding has disturbed the finish.
    fiber = .18*np.cos(153*u+.37*clouds)+.13*np.cos(149*v+.28*clouds)
    oil = .64*noise(22)+.36*noise(67)
    crease = np.exp(-8*np.abs(noise(25)+.08*flecks)) * np.clip(.32-.38*oil,0,1)
    wax = np.clip(.46+.21*oil+.064*flecks-.42*crease,0,1)
    abrasion = np.clip(.6*crease+.085*flecks+.055*grain,0,1)
    write("canvas", .55+.17*fiber+.054*grain-.16*wax+.18*abrasion,
          .78-.38*wax+.14*abrasion, .5+.48*fiber+.065*grain-.17*crease, abrasion)

    # Moulded boot rubber has tiny pits and broad rubbed patches, no yarn.
    pores = np.clip(-1.35-flecks-.3*grain, 0, 1)
    rubbed = np.clip(.34*clouds+.14*flecks+.23, 0, 1)
    write("rubber", .47+.048*grain-.14*pores+.12*rubbed,
          .83-.23*rubbed+.034*grain, .53+.042*grain-.31*pores, rubbed)


if __name__ == "__main__":
    generate()
