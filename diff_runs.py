import argparse
import json
from pathlib import Path


def pairs(path):
    d = json.loads(Path(path).read_text())
    return d, {(p["source"], p["sink"]): p["count"] for p in d["pairs"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a")
    ap.add_argument("b")
    args = ap.parse_args()
    da, a = pairs(args.a)
    db, b = pairs(args.b)
    only_a, only_b, both = sorted(set(a) - set(b)), sorted(set(b) - set(a)), sorted(set(a) & set(b))
    print(f"A = {Path(args.a).name}: distinct flows={da.get('flows_distinct', da['flows_total'])}, pairs={len(a)}")
    print(f"B = {Path(args.b).name}: distinct flows={db.get('flows_distinct', db['flows_total'])}, pairs={len(b)}")
    print(f"pairs in both: {len(both)} | only in A: {len(only_a)} | only in B: {len(only_b)}")
    print("B contains every pair of A:", "YES" if not only_a else "NO")
    for title, items, src in (("ONLY IN A", only_a, a), ("ONLY IN B", only_b, b)):
        if items:
            print(f"\n-- {title}")
            for s, k in items:
                print(f"   {s} -> {k}  (x{src[(s, k)]})")
    changed = [(k, a[k], b[k]) for k in both if a[k] != b[k]]
    if changed:
        print("\n-- same pair, different distinct count (A -> B)")
        for (s, k), x, y in changed:
            print(f"   {s} -> {k}: {x} -> {y}")


if __name__ == "__main__":
    main()
