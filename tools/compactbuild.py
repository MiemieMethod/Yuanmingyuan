"""Build the compact v69 world from the published full v69 archive, without extracting private files."""

from pathlib import Path
import argparse
import gzip
import hashlib
import io
import json
import re
import struct
import zipfile
from compactparse import PREFIX, WORLD, SOURCE_SHA256, parse, sha
from compactgen import generate, NS, WIDTH

PACK = "datapacks/three_gardens/"
PACK_ZIP = "datapacks/three_gardens.zip"
REMOVED = (PREFIX + "find/", PREFIX + "p/")
NAME = "Yuanmingyuan_Java_1.20.1_v69_compact.zip"


def emit(z, name, data, level=5):
    info = zipfile.ZipInfo(name, date_time=(2026, 12, 30, 0, 0, 0))
    info.create_system = 0
    info.external_attr = 32
    z.writestr(
        info,
        data,
        compress_type=zipfile.ZIP_DEFLATED if level else zipfile.ZIP_STORED,
        compresslevel=level,
    )


def level(data):
    # Keep the original gameplay settings and use the standard untouched End fight state.
    raw = gzip.decompress(data)

    def text(s):
        b = s.encode()
        return struct.pack(">H", len(b)) + b

    def change(key, a, b):
        nonlocal raw
        old = key + text(a)
        assert raw.count(old) == 1, a
        raw = raw.replace(old, key + text(b))

    change(text("vanilla"), "file/three_gardens", "file/three_gardens.zip")
    change(
        text("LevelName"),
        "圆明园三园 · 第六十九版 · 圆明三园复原",
        "圆明园三园 · 第六十九版 · 轻装",
    )
    head = b"\x0a\0\0\x0a\0\4Data"
    assert raw.startswith(head) and text("DragonFight") not in raw
    dragon = b"\x0a" + text("DragonFight")
    for label, value in (("NeedsStateScanning", 1), ("DragonKilled", 0), ("PreviouslyKilled", 0)):
        dragon += b"\x01" + text(label) + bytes([value])
    raw = head + dragon + b"\x00" + raw[len(head) :]
    with io.BytesIO() as buf:
        with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as out:
            out.write(raw)
        return buf.getvalue()


def build_pack(z, prefix, table, check=lambda: None):
    new = generate(table, z.read(prefix + PREFIX + "pulse.mcfunction"), check)
    deleted = 0
    same = 0
    replaced = 0
    originals = set()
    files = {}
    for i, k in enumerate(z.namelist()):
        if not k.startswith(prefix):
            continue
        if i % 1024 == 0:
            check()
        f = k[len(prefix) :]
        assert f not in originals
        originals.add(f)
        if f.startswith(REMOVED):
            deleted += 1
            continue
        if f in new:
            replaced += 1
            continue
        b = z.read(k)
        if b"ywalk:find/" in b or b"ywalk:p/" in b:
            raise ValueError(f)
        files[f] = b
        same += 1
    assert len(originals) == 390126 and deleted == 334908
    assert replaced == 4866 + 1 + 3 * len(table["circuits"])
    assert all(f.startswith("data/" + NS + "/functions/") for f in set(new) - originals)
    files.update(new)
    del new
    functions = {}
    ref = re.compile(r"(?:^|[ /])function ([a-z0-9_.-]+):([a-z0-9_./-]+)", re.M)
    calls = set()
    for path, b in files.items():
        if not path.endswith(".mcfunction"):
            assert path == "pack.mcmeta"
            continue
        _, ns, dir_name, f = path.split("/", 3)
        assert dir_name == "functions"
        name = ns + ":" + f[:-11]
        assert name not in functions
        lines = b.decode("utf-8-sig").splitlines()
        functions[name] = sum(
            bool(line.strip()) and not line.lstrip().startswith("#") for line in lines
        )
        calls.update(a + ":" + v for a, v in ref.findall("\n".join(lines)))
    assert not (calls - set(functions)), sorted(calls - set(functions))[:8]
    for i in range(1, 4867):
        assert all(
            f"ywalk:{k}/{i}" in functions
            for k in ("go", "restart", "show", "finish", "begin", "light", "renew")
        )
    h = hashlib.sha256()
    for k in sorted(functions):
        h.update(f"{k}\t{functions[k]}\n".encode())
    details = dict(
        width=WIDTH,
        deleted=deleted,
        unchanged=same,
        replaced=replaced,
        added=len(files) - same - replaced,
        functions=len(functions),
        commands=sum(functions.values()),
        calls=len(calls),
        digest=h.hexdigest(),
    )
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as out:
        for idx, key in enumerate(sorted(files)):
            if idx % 1024 == 0:
                check()
            emit(out, key, files[key])
    with zipfile.ZipFile(archive) as test:
        assert test.namelist() == sorted(files)
        for k in files:
            assert test.read(k) == files[k]
    details["bytes"] = archive.getbuffer().nbytes
    details["sha256"] = hashlib.sha256(archive.getbuffer()).hexdigest()
    return archive.getvalue(), details


def build_world(z, stream, packed, check=lambda: None):
    entries = {}
    outer = WORLD + "_compact/"
    changed = []
    count = 0
    with zipfile.ZipFile(stream, "w") as result:
        for k in z.namelist():
            assert k.startswith(WORLD + "/")
            rel = k[len(WORLD) + 1 :]
            if rel.startswith(PACK):
                continue
            assert not rel.startswith("datapacks/")
            b = z.read(k)
            if rel == "level.dat":
                b = level(b)
                changed.append(rel)
            if count % 128 == 0:
                check()
            entries[outer + rel] = hashlib.sha256(b).digest()
            emit(result, outer + rel, b, 6)
            count += 1
        emit(result, outer + PACK_ZIP, packed, 0)
        entries[outer + PACK_ZIP] = hashlib.sha256(packed).digest()
    assert changed == ["level.dat"] and len(entries) == 3687
    with zipfile.ZipFile(stream) as test:
        assert test.namelist() == list(entries)
        for k, h in entries.items():
            assert hashlib.sha256(test.read(k)).digest() == h
    return dict(same=count - len(changed), modified=changed, entries=len(entries))


def main():
    if not __debug__:
        raise RuntimeError("Use Python without -O so that all checks run.")
    cli = argparse.ArgumentParser(description="Rebuild v69 with compact vanilla navigation.")
    cli.add_argument("source", type=Path)
    cli.add_argument("--output", type=Path, default=Path(NAME))
    args = cli.parse_args()
    if not args.source.is_file() or sha(args.source) != SOURCE_SHA256:
        raise SystemExit("Expected the unmodified v69 Java archive.")
    out = args.output
    partial = out.with_suffix(".partial")
    if out.exists() or partial.exists():
        raise FileExistsError(out)
    with zipfile.ZipFile(args.source) as z:
        root = WORLD + "/" + PACK
        table = parse(z, root)
        packed, details = build_pack(z, root, table)
        print(json.dumps(details, indent=2))
        with partial.open("x+b") as f:
            result = build_world(z, f, packed)
        if out.exists():
            raise FileExistsError(out)
        partial.rename(out)
        print(json.dumps(result, indent=2))
        print(sha(out), out)


if __name__ == "__main__":
    main()
