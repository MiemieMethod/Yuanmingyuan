"""查询导览与验证分发源码，Python 3.11+。"""
import argparse, csv, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / "catalog" / name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def search(query):
    number = query.upper().removeprefix("G")
    wanted = int(number) if number.isdecimal() else None
    hits = []
    for row in rows("建筑与地物索引.csv"):
        if (wanted is not None and int(row["地物号"]) == wanted) or (
            wanted is None and any(query in row[k] for k in ("主景", "地物或成组构筑"))
        ):
            hits.append(row)
    sources = {}
    if hits:
        numbers = {r["地物号"] for r in hits}
        for row in rows("地物资料定位.csv"):
            if row["地物号"] in numbers:
                sources.setdefault(row["地物号"], []).append(row)
    for r in hits:
        k = r["地物号"]
        print(f'G{int(k):04d}　{r["主景"]} / {r["地物或成组构筑"]}　{r["表现"]}　依据{r["依据"]}')
        print(r["取舍与限度"])
        if r["到访命令"]:
            print(r["到访命令"])
        for ref in sources.get(k, [])[:4]:
            print(f'  资料 {ref["卷册序号"]}　文件页 {ref["文件页"] or "—"}　{ref["定位依据"]}')
        print()
    print(f"共 {len(hits)} 项")


def verify():
    p = ROOT / "model"
    log = json.loads((ROOT / "catalog" / "构建索引.json").read_bytes())
    errors = []
    for path, expected in log["files"].items():
        file = p / path
        if not file.resolve().is_relative_to(p.resolve()) or not file.is_file():
            errors.append(path)
            continue
        with file.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                errors.append(path)
    if errors:
        raise SystemExit("未通过核验\n" + "\n".join(errors))
    print(f'第 {log["version"]} 版　{len(log["files"])} 份模型工程文件通过 SHA-256 核验')


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="圆明三园复原 · 查阅及核验")
    sub = cli.add_subparsers(dest="action", required=True)
    sub.add_parser("查").add_argument("query", metavar="地物号或名称")
    sub.add_parser("核")
    args = cli.parse_args()
    if args.action == "核":
        verify()
    else:
        search(args.query)
