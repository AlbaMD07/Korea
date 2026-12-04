"""The Korean flag (Taegukgi) painted by its official construction (CLAUDE.md: a white field; the red-over-blue taegeuk,
red on top; geon (3 solid) top left, gam top right, ri bottom left, gon (6 broken) bottom right), full strength
(never desaturated).

Construction, in units of the flag's height H, the hoist at x = 0 (a 3:2 field; a wider cloth keeps the emblem's size
and centres it, the extra width white):
  taegeuk  diameter D = H/2 at the centre; the axis is the diagonal of the 3:2 field (upper left to lower right); red on
           the upper side, with a semicircle of D/4 radius round the point D/4 up the axis (red's head swells down on the
           left) and blue's round the point D/4 down the axis (blue's head swells up on the right)
  trigrams centred on the diagonals 11D/12 from the centre (D/4 off the circle); bars D/2 long and D/12 wide, D/24
           apart, across the diagonal; a broken bar has a D/24 gap in the middle
Checked against Pajko's own flag texture (data/audit, flag_rectangle 100 x 64): see the module's self-test.
"""
import numpy as np

RED, BLUE, BLACK, WHITE = (205, 46, 58), (0, 71, 160), (0, 0, 0), (255, 255, 255)
# bars from the centre outwards: 1 solid, 0 broken
TRIGRAMS = {"geon": (1, 1, 1), "gam": (0, 1, 0), "ri": (1, 0, 1), "gon": (0, 0, 0)}


def paint(h, w, ss=3):
    """(h, w, 3) uint8: the flag over the whole area, hoist at x = 0, supersampled ss x ss."""
    H, W = h * ss, w * ss
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    cx, cy = W / 2, H / 2
    # up is -y in image space; work in math coordinates: u right, v up
    u, v = (x - cx) / H, (cy - y) / H
    D = 0.5
    a = np.arctan2(2.0, 3.0)                              # the 3:2 diagonal's angle
    ax_ = np.array([-np.cos(a), np.sin(a)])               # the axis towards the upper left
    rgb = np.empty((H, W, 3), np.float32); rgb[:] = WHITE
    r = np.hypot(u, v)
    inside = r <= D / 2
    # the side of the axis line: + above it (upper side)
    side = u * ax_[1] * -1 + v * ax_[0] * -1                # cross(axis, p): positive on the axis's left = upper side
    side = -(ax_[0] * v - ax_[1] * u)
    red = side > 0
    c1 = ax_ * D / 4; c2 = -ax_ * D / 4
    in1 = np.hypot(u - c1[0], v - c1[1]) <= D / 4       # up the axis (left): red's head
    in2 = np.hypot(u - c2[0], v - c2[1]) <= D / 4       # down the axis (right): blue's head
    red = (red | in1) & ~in2
    rgb[inside & red] = RED
    rgb[inside & ~red] = BLUE
    # trigrams
    bar_w, gap, length = D / 12, D / 24, D / 2
    for name, (sx, sy) in (("geon", (-1, 1)), ("gam", (1, 1)), ("ri", (-1, -1)), ("gon", (1, -1))):
        d = np.array([sx * np.cos(a), sy * np.sin(a)])  # the diagonal towards this corner
        n = np.array([-d[1], d[0]])                       # across it
        along = u * d[0] + v * d[1]                       # distance from the centre along the diagonal
        across = u * n[0] + v * n[1]
        start = 11 * D / 12 - (3 * bar_w + 2 * gap) / 2
        for k, solid in enumerate(TRIGRAMS[name]):
            lo = start + k * (bar_w + gap)
            band = (along >= lo) & (along < lo + bar_w) & (np.abs(across) <= length / 2)
            if not solid:
                band &= np.abs(across) >= gap / 2
            rgb[band] = BLACK
    out = rgb.reshape(h, ss, w, ss, 3).mean((1, 3))
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ref = np.asarray(Image.open(sys.argv[1]).convert("RGB"), np.float32)
    ours = paint(*ref.shape[:2]).astype(np.float32)
    cls = lambda im: np.argmin(np.stack([((im - np.array(c)) ** 2).sum(-1) for c in (WHITE, BLACK, RED, BLUE)]), 0)  # noqa: E731
    a, b = cls(ref), cls(ours)
    print(f"class agreement with the reference: {(a == b).mean():.3f}; red {np.mean(b[a == 2] == 2):.3f}, blue "
          f"{np.mean(b[a == 3] == 3):.3f}, black {np.mean(b[a == 1] == 1):.3f}")
    Image.fromarray(np.concatenate([ref.astype(np.uint8), ours.astype(np.uint8)], 1)).resize(
        (ref.shape[1] * 12, ref.shape[0] * 6), Image.NEAREST).save(sys.argv[2])
