"""Read-only shim: Pajko's exporter writes TerrainRes without EA's per-tile runtime block (8 bytes a tile) and with a
string-offset table that does not count the terminators. KMT's egoformats.terrain (exact, round-trip) rejects it.
This wraps TerrainRes.parse: EA's layout first; otherwise the variant, names read by splitting the blob. Nothing is
written with it (the round-trip guarantee does not hold for the variant). Import it before kuwaitpkg.lint.
"""
import struct
from egoformats import terrain as T

_orig = T.TerrainRes.parse.__func__
VARIANT_SEEN = []


def _parse(cls, d: bytes):
    try:
        return _orig(cls, d)
    except Exception:
        pass
    nt, nm, nr, ns = struct.unpack_from("<4I", d, 0)
    o = 16
    t = cls()
    for i in range(nt):
        c = struct.unpack_from("<4f", d, o); mn = struct.unpack_from("<3fI", d, o + 16); mx = struct.unpack_from("<3fI", d, o + 32)
        t.tiles.append(T.Tile(c[:3], c[3], mn[:3], mx[:3], 0, 0, 0, 0, 0)); o += 48
    for i in range(nt):
        n, f1, f2, col, row = struct.unpack_from("<3I2H", d, o)
        tl = t.tiles[i]; tl.range_count, tl.first_range, tl.first_range2, tl.col, tl.row = n, f1, f2, col, row; o += 16
    raw = [struct.unpack_from("<4I", d, o + 16 * i) for i in range(nr)]; o += 16 * nr
    mats = struct.unpack_from(f"<{nr}I", d, o); o += 4 * nr
    t.ranges = [T.DrawRange(a, b, c, m, p) for (a, b, c, p), m in zip(raw, mats)]
    ms = struct.unpack_from(f"<{8 * nm}i", d, o); o += 32 * nm
    t.material_streams = [[x for x in ms[8 * i:8 * i + 8] if x >= 0] for i in range(nm)]
    t.strides = list(struct.unpack_from(f"<{ns}I", d, o)); o += 4 * ns
    nstr = 1 + ns + nm
    for rt in (8 * nt, 0):
        b = o + rt + 4 * nstr
        if d[b:b + 7] == b"eaid://" and struct.unpack_from("<I", d, o + rt)[0] == 0:
            t.tile_runtime = d[o:o + rt]
            names = [x.decode("utf-8") for x in d[b:].split(b"\0")[:nstr]]
            break
    else:
        raise T.TerrainError("TerrainRes: neither EA's layout nor Pajko's variant")
    t.ib_name, t.vb_names, t.materials = names[0], names[1:1 + ns], names[1 + ns:]
    VARIANT_SEEN.append(t.ib_name)
    return t


T.TerrainRes.parse = classmethod(_parse)
