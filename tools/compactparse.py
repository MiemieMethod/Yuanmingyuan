"""Extract v70's route instructions, preserving the actual conditions on every step."""

from collections import Counter
from functools import lru_cache
import hashlib, math, re

WORLD = "Yuanmingyuan_1860_v70"
PREFIX = "data/ywalk/functions/"
SOURCE_SHA256 = "2214223aeed02c3a0b2115c222606edc0599808995c5a7fc6fbc85d5490cee99"
LONG = re.compile(
    r"^data/ymy/functions/((?:circuit|crossing|through)/[a-z_]+)/local/(\d+)\.mcfunction$"
)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@lru_cache(None)
def ground(x, y, z):
    px, py, pz = float(x) - 0.5, float(y) * 16, float(z) - 0.5
    assert px.is_integer() and py.is_integer() and pz.is_integer()
    assert 0 <= px < 8192 and 0 <= py < 4096 and 0 <= pz < 4096
    return int(px), int(py), int(pz)


@lru_cache(None)
def limits(span):
    return tuple(map(int, span.split("..")))


@lru_cache(None)
def dot(s):
    # Precision 1/10000 is sufficient for all source particle coordinates,
    # including the rounded offsets above a floor at a multiple of 1/16.
    assert "." not in s or len(s.partition(".")[2]) <= 4
    return round(10000 * float(s))


def decode_lamps(lines, points, first, palette, gate=None):
    cursor = 0
    out = []
    for offset, (x, y, z) in enumerate(points):
        i = first + offset
        initial = lines[cursor].split()
        assert initial[:6] == ["execute", "if", "score", "@s", "ym16_at", "matches"], initial
        assert initial[7] == "positioned" and ground(*initial[8:11]) == (x, y, z), (i, initial)
        assert initial[11:17] == [
            "if",
            "entity",
            "@s[distance=..11]",
            "run",
            "particle",
            "minecraft:dust",
        ]
        low, high = limits(initial[6])
        if gate is not None:
            low, high = max(low, gate[0]), min(high, gate[1])
        assert low <= i <= high
        count = 1 if initial[17] == "1" else 5
        shape = []
        for j in range(count):
            t = initial if j == 0 else lines[cursor + j].split()
            assert t[:17] == initial[:17] and t[24:] == ["0", "0", "0", "0", "1", "force", "@s"], t
            shift = (
                dot(t[21]) - 10000 * x - 5000,
                dot(t[22]) - 625 * y,
                dot(t[23]) - 10000 * z - 5000,
            )
            assert all(-15000 < val < 15000 for val in shift)
            shape.append((" ".join(t[17:21]), *shift))
        cursor += count
        key = tuple(shape)
        out.append([x, y, z, palette.setdefault(key, len(palette) + 1), i - low, high - i])
    assert cursor == len(lines), (cursor, len(lines), lines[-1])
    return out


def decode_find(lines, first, radius):
    out = []
    for offset, row in enumerate(lines):
        t = row.split()
        assert t[:2] == ["execute", "positioned"]
        assert t[5:] == [
            "if",
            "entity",
            f"@s[distance=..{radius}]",
            "run",
            "scoreboard",
            "players",
            "set",
            "@s",
            "ym16_at",
            str(first + offset),
        ], row
        out.append(ground(*t[2:5]))
    return out


def route(load, num, palette):
    show = load(PREFIX + f"show/{num}.mcfunction")
    groups = len(show) // 2
    assert len(show) == groups * 2 + 1 and groups
    points = []
    max_gate = 0
    for k in range(groups):
        mid = show[k].split()
        assert mid[:2] == ["execute", "positioned"]
        assert mid[5:] == [
            "if",
            "entity",
            "@s[distance=..8]",
            "run",
            "function",
            f"ywalk:find/{num}/{k}",
        ]
        gx, gy, gz = map(float, mid[2:5])
        call = show[k + groups].split()
        assert call[:6] == ["execute", "if", "score", "@s", "ym16_at", "matches"]
        assert call[7:] == ["run", "function", f"ywalk:p/{num}/{k}"]
        nodes = decode_find(load(PREFIX + f"find/{num}/{k}.mcfunction"), len(points), "1.65")
        assert 1 <= len(nodes) <= 8
        # The old eight-step dispatch gate must never clip the 1.65 radius.
        for x, y, z in nodes:
            d = math.dist((x + 0.5, y / 16, z + 0.5), (gx, gy, gz)) + 1.65
            assert d <= 8, (num, k, d)
            max_gate = max(d, max_gate)
        points.extend(
            decode_lamps(
                load(PREFIX + f"p/{num}/{k}.mcfunction"),
                nodes,
                len(points),
                palette,
                limits(call[6]),
            )
        )
    last = show[-1].split()
    assert last[:2] == ["execute", "positioned"] and list(ground(*last[2:5])) == points[-1][:3]
    assert last[5:] == [
        "if",
        "entity",
        "@s[distance=..1.23]",
        "run",
        "function",
        f"ywalk:finish/{num}",
    ]
    return [num, points, show[-1]], max_gate


def long_group(load, key, index, palette):
    base = "data/ymy/functions/" + key + "/"
    start = index * 24
    pts = decode_find(load(base + f"local/{index}.mcfunction"), start, "0.94")
    assert 1 <= len(pts) <= 24
    scan = load(base + f"scan/{index}.mcfunction")
    length = len(pts)
    if len(scan) == 2 * (length + 1) and start > 0:
        pts.append(ground(*scan[-1].split()[8:11]))
    lamps = decode_lamps(load(base + f"p/{index}.mcfunction"), pts, start, palette)
    assert len(scan) == 2 * (len(pts) - int(start == 0)), (key, index, len(pts), len(scan))
    for j in range(0, len(scan), 2):
        i = start + j // 2 + int(not start)
        r, s = scan[j].split(), scan[j + 1].split()
        assert (
            r[:6] == ["execute", "if", "score", "@s", "ym16_at", "matches"]
            and r[6] == f"{max(0,i-9)}..{i-1}"
        )
        assert r[7] == "positioned" and ground(*r[8:11]) == pts[i - start]
        assert r[11:] == [
            "if",
            "entity",
            "@s[distance=..0.94]",
            "run",
            "scoreboard",
            "players",
            "set",
            "@s",
            "ym16_time",
            "900",
        ]
        assert s == r[:-2] + ["ym16_at", str(i)]
    return [key, index, lamps, length]


def parse(pack, prefix="", check=lambda: None):
    def load(key):
        return pack.read(prefix + key).decode("utf-8-sig").splitlines()

    routes, itineraries, palette = [], [], {}
    steps = Counter()
    max_gate = 0.0
    for n in range(1, 4867):
        if n % 100 == 0:
            check()
        rec, gate = route(load, n, palette)
        routes.append(rec)
        max_gate = max(gate, max_gate)
        if n % 600 == 0:
            print("routes", n, len(palette), flush=True)
    chunks = sorted(
        (m[1], int(m[2]))
        for path in pack.namelist()
        if path.startswith(prefix) and (m := LONG.fullmatch(path[len(prefix) :]))
    )
    for key, idx in chunks:
        if idx % 64 == 0:
            check()
        itineraries.append(long_group(load, key, idx, palette))
    ranges = Counter()
    for _, seq, *_ in routes + [[q[0], q[2]] for q in itineraries]:
        for p, q in zip(seq, seq[1:]):
            steps[(q[0] - p[0], q[1] - p[1], q[2] - p[2])] += 1
        ranges.update((i[4], i[5]) for i in seq)
    assert sum(len(row[1]) for row in routes) == 1322468
    result = dict(
        routes=routes,
        circuits=itineraries,
        palette=list(palette),
        moves=list(k for k, v in steps.most_common()),
        max_gate=max_gate,
        ranges=list(ranges),
    )
    print(
        "parsed",
        len(routes),
        len(itineraries),
        len(palette),
        len(steps),
        max_gate,
        len(ranges),
        flush=True,
    )
    return result
