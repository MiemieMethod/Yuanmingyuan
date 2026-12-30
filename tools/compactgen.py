"""Vanilla 1.20.1 navigation with a shared interpreter. No macros, mods, markers or block edits."""

import math
from compactparse import PREFIX

WIDTH = 32
STORAGE = "yr69:nav"
SCORE = "ym16_at"
NS = "yr69"


def num(n):
    return ("%.5f" % n).rstrip("0").rstrip(".")


def rel(n):
    return "~" + (num(n) if n else "")


def pos(p):
    return f"{p[0]}.5 {num(p[1]/16)} {p[2]}.5"


def array(data):
    return "[I;" + ",".join(map(str, data)) + "]"


def call(path):
    return f"function {NS}:{path}"


def sc(name):
    return f"#yr69.{name} {SCORE}"


def get(name, key):
    return f"execute store result score {sc(name)} run data get storage {STORAGE} r.{key}"


def run_at(dx, dy, dz, path):
    return f"positioned {rel(dx)} {rel(dy)} {rel(dz)} run {call(path)}"


def put(files, path, lines, domain=NS):
    f = f"data/{domain}/functions/{path}.mcfunction"
    assert f not in files and lines, f
    files[f] = ("\n".join(lines) + "\n").encode()


def interval(lo, hi):
    return str(lo) if lo == hi else f"{lo}..{hi}"


def index(dispatch, leaf, start, end, score, files, width=8):
    # Bounded branching avoids testing every route for each player.
    size = end - start + 1
    span = 1
    while span * width < size:
        span *= width
    rows = []
    for lo in range(start, end + 1, span):
        hi = min(end, lo + span - 1)
        if lo == hi:
            action = leaf(lo)
        else:
            path = dispatch + "/" + str(lo)
            index(path, leaf, lo, hi, score, files, width)
            action = call(path)
        rows.append(f"execute if score {score} matches {interval(lo,hi)} run {action}")
    put(files, dispatch, rows)


def origin(files, kind, entry):
    # Reconstruct exact world positions from non-negative integers. At every
    # bit the low branch is tried first. All child calls can only subtract.
    bits = [(axis, 1 << p) for axis, power in enumerate((12, 11, 11)) for p in range(power, -1, -1)]
    head = [get(v, v) for v in "xyz"]
    head.append("execute positioned 0.5 0 0.5 run " + call(kind + "/axes/0"))
    put(files, kind + "/locate", head)
    for i, (axis, step) in enumerate(bits):
        key = sc("xyz"[axis])
        path = kind + "/axes/" + str(i)
        nxt = kind + "/axes/" + str(i + 1) if i + 1 < len(bits) else entry
        delta = [0, 0, 0]
        delta[axis] = step / 16 if axis == 1 else step
        put(
            files,
            path,
            [
                f"execute if score {key} matches ..{step-1} run {call(nxt)}",
                f"execute if score {key} matches {step}.. run {call(path+'/shift')}",
            ],
        )
        put(
            files,
            path + "/shift",
            [f"scoreboard players remove {key} {step}", "execute " + run_at(*delta, nxt)],
        )


def shapes(files, palette):
    for i, shape in enumerate(palette, 1):
        rows = []
        for dust, x, y, z in shape:
            at = " ".join(rel(a / 10000) for a in (x, y, z))
            rows.append(f"particle minecraft:dust {dust} {at} 0 0 0 0 1 force @s")
        put(files, f"lamp/{i}", rows)
    index("light", lambda k: call(f"lamp/{k}"), 1, len(palette), sc("color"), files)


def paths(files, moves, limit):
    # Each depth owns its branch selector. A nested function cannot cause
    # another sibling branch to be taken when Minecraft resumes its caller.
    put(
        files,
        "advance",
        [
            f"scoreboard players operation {sc('diff')} = @s {SCORE}",
            f"scoreboard players operation {sc('diff')} -= {sc('at')}",
            f"execute if score {sc('diff')} matches -9..-1 run scoreboard players set @s ym16_time 900",
            f"execute if score {sc('diff')} matches -9..-1 run scoreboard players operation @s {SCORE} = {sc('at')}",
        ],
    )
    for k in range(WIDTH):
        put(
            files,
            f"emit/{k}",
            [
                get("lo", f"l[{k}]"),
                get("hi", f"h[{k}]"),
                get("color", f"g[{k}]"),
                f"execute if score {sc('offset')} >= {sc('lo')} if score {sc('offset')} <= {sc('hi')} run {call('light')}",
            ],
        )
    for mode, count in (("find", WIDTH), ("draw", WIDTH), ("local", 24), ("scan", 24)):
        for k in range(count):
            path = f"{mode}/s{k}"
            if mode == "draw":
                rows = [
                    f"execute if score {sc('offset')} matches {k-limit[0]}..{k+limit[1]} if entity @s[distance=..11] run {call(f'emit/{k}')}"
                ]
            else:
                if mode == "scan":
                    rows = [f"execute if entity @s[distance=..0.94] run {call('advance')}"]
                else:
                    dist = "1.65" if mode == "find" else "0.94"
                    rows = [
                        f"execute if entity @s[distance=..{dist}] run scoreboard players operation @s {SCORE} = {sc('at')}"
                    ]
                if k + 1 < count:
                    rows.append(f"scoreboard players add {sc('at')} 1")
            if k + 1 < count:
                nxt = f"{mode}/s{k+1}"
                mv = f"m{k}"
                rows.append(get(mv, f"m[{k}]"))

                def branch(i):
                    dx, y, dz = moves[i - 1]
                    return f"execute if score {sc(mv)} matches {i} " + run_at(dx, y / 16, dz, nxt)

                rows += [branch(i) for i in range(1, 5)]
                # The four most common moves are handled inline. Stepped and
                # oblique variants take one more lookup only where required.
                rows.append(f"execute if score {sc(mv)} matches 5.. run {call(path+'/steps')}")
                rare = []
                for start in range(5, len(moves) + 1, 8):
                    high = min(len(moves), start + 7)
                    block = path + "/steps/" + str(start)
                    rare.append(
                        f"execute if score {sc(mv)} matches {interval(start,high)} run {call(block)}"
                    )
                    put(files, block, [branch(i) for i in range(start, high + 1)])
                put(files, path + "/steps", rare)
            put(files, path, rows)


def interpreter(data, files):
    limit = [max(row[k] for row in data["ranges"]) for k in range(2)]
    assert limit[0] <= 16 and limit[1] <= 5
    shapes(files, data["palette"])
    paths(files, data["moves"], limit)
    for mode in ("find", "draw"):
        origin(files, mode, mode + "/s0")
    put(
        files,
        "search",
        [
            f"data modify storage {STORAGE} queue set from storage {STORAGE} seen",
            call("find/pop"),
            f"data modify storage {STORAGE} queue set from storage {STORAGE} seen",
            call("draw/pop"),
        ],
    )
    for mode in ("find", "draw"):
        rows = [
            f"data modify storage {STORAGE} r set from storage {STORAGE} queue[0]",
            get("at", "b"),
        ]
        if mode == "find":
            rows.append(call("find/locate"))
        else:
            rows.extend(
                [
                    f"scoreboard players set {sc('offset')} -100000",
                    f"scoreboard players operation {sc('offset')} = @s {SCORE}",
                    f"scoreboard players operation {sc('offset')} -= {sc('at')}",
                    f"execute if score {sc('offset')} matches {-limit[0]}..{WIDTH-1+limit[1]} run {call('draw/locate')}",
                ]
            )
        rows.extend(
            [
                f"data remove storage {STORAGE} queue[0]",
                f"execute if data storage {STORAGE} queue[0] run {call(mode+'/pop')}",
            ]
        )
        put(files, mode + "/pop", rows)
    keys = ["x", "y", "z", "at", "offset", "diff", "lo", "hi", "color"] + [
        "m" + str(k) for k in range(WIDTH - 1)
    ]
    put(
        files,
        "clear",
        [f"data remove storage {STORAGE} {name}" for name in ("r", "seen", "queue")]
        + [f"scoreboard players reset {sc(q)}" for q in keys],
    )
    index("choose", lambda n: f"function ywalk:show/{n}", 1, 4866, "@s ym16_line", files)


def encode(points, start, mv, drawing=True, absolute=True):
    assert 1 <= len(points) <= WIDTH
    codes = [mv[(q[0] - p[0], q[1] - p[1], q[2] - p[2])] for p, q in zip(points, points[1:])] + [0]
    parts = []
    if absolute:
        x, y, z = points[0][:3]
        parts.append(f"x:{x},y:{y},z:{z},b:{start}")
    parts.append("m:" + array(codes))
    if drawing:
        parts.extend(
            [
                "g:" + array(p[3] for p in points),
                "l:" + array(i - p[4] for i, p in enumerate(points)),
                "h:" + array(i + p[5] for i, p in enumerate(points)),
            ]
        )
    return "{" + ",".join(parts) + "}"


def gate(points):
    p = [(x + 0.5, y / 16, z + 0.5) for x, y, z, *_ in points]
    center = tuple((min(q) + max(q)) / 2 for q in zip(*p))
    radius = math.ceil((11 + max(math.dist(center, q) for q in p)) * 1000 + 1) / 1000
    fmt = [num(i) for i in center]
    # Minecraft treats an integer absolute X or Z as a block centre.
    for axis in (0, 2):
        if "." not in fmt[axis]:
            fmt[axis] += ".0"
    return " ".join(fmt), num(radius)


def rewrite_pulse(old):
    rows = old.decode("utf-8-sig").splitlines()
    prefix = "execute as @a[scores={ym16_line="
    mid = ",ym16_time=1..}] at @s if dimension minecraft:overworld run function "
    originals = [prefix + str(i) + mid + "ywalk:show/" + str(i) for i in range(1, 4867)]
    idx = rows.index(originals[0])
    assert rows[idx : idx + len(originals)] == originals
    rows[idx : idx + len(originals)] = [prefix + "1..4866" + mid + NS + ":choose"]
    return ("\n".join(rows) + "\n").encode()


def generate(data, pulse, check=lambda: None):
    files = {}
    interpreter(data, files)
    moves = {tuple(delta): i for i, delta in enumerate(data["moves"], 1)}
    files[PREFIX + "pulse.mcfunction"] = rewrite_pulse(pulse)
    for route, seq, end in data["routes"]:
        rows = [f"data modify storage {STORAGE} seen set value []"]
        for i in range(0, len(seq), WIDTH):
            group = seq[i : i + WIDTH]
            at, dist = gate(group)
            body = encode(group, i, moves)
            rows.append(
                f"execute positioned {at} if entity @s[distance=..{dist}] run data modify storage {STORAGE} seen append value {body}"
            )
        rows += [
            f"execute if data storage {STORAGE} seen[0] run {call('search')}",
            call("clear"),
            end,
        ]
        put(files, f"show/{route}", rows, "ywalk")
        if route % 128 == 0:
            check()
    for key, k, lights, local_count in data["circuits"]:
        start = k * 24
        for directory, mode, offset, seq in [
            ("p", "draw", start, lights),
            ("local", "local", start, lights[:local_count]),
            ("scan", "scan", max(1, start), lights[1:] if start == 0 else lights),
        ]:
            body = encode(seq, offset, moves, mode == "draw", False)
            rows = [f"data modify storage {STORAGE} r set value " + body]
            if mode == "draw":
                rows += [
                    f"scoreboard players set {sc('offset')} -100000",
                    f"scoreboard players operation {sc('offset')} = @s {SCORE}",
                    f"scoreboard players remove {sc('offset')} {offset}",
                ]
            else:
                rows.append(f"scoreboard players set {sc('at')} {offset}")
            rows.extend([f"execute positioned {pos(seq[0])} run {call(mode+'/s0')}", call("clear")])
            put(files, f"{key}/{directory}/{k}", rows, "ymy")
    return files
