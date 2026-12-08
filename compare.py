#!/usr/bin/env python3
"""
compare.py - merge per-APK reports (from manifest_report.py) into Markdown tables for the report.

Usage:  python compare.py out/ -o out/comparison.md
"""
import argparse
import itertools
import json
from pathlib import Path


def load(outdir):
    reps = []
    for p in sorted(Path(outdir).glob("*.json")):
        d = json.loads(p.read_text())
        if "permissions" in d and "package" in d:
            d["_id"] = p.stem
            reps.append(d)
    return reps


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a | b) else 1.0


def build(reps):
    ids = [r["_id"] for r in reps]
    parts = []
    parts.append("## Identification\n" + table(
        ["", *ids],
        [["package", *[r["package"] for r in reps]],
         ["app name", *[r.get("app_name") for r in reps]],
         ["version", *[f'{r.get("version_name")} ({r.get("version_code")})' for r in reps]],
         ["min / target SDK", *[f'{r.get("min_sdk")} / {r.get("target_sdk")}' for r in reps]],
         ["size (bytes)", *[r["size_bytes"] for r in reps]],
         ["SHA-256", *[r["sha256"][:16] + "..." for r in reps]],
         ["signing v1/v2/v3", *[("/".join("Y" if r["signing"].get(k) else "-" for k in ("v1", "v2", "v3")))
                                for r in reps]],
         ["dex files / native libs", *[f'{len(r["archive"]["dex_files"])} / {r["archive"]["native_lib_count"]}'
                                       for r in reps]]]))
    cats = sorted({c for r in reps for c in r["permission_categories"]})
    parts.append("## Permission categories (number of permissions)\n" + table(
        ["category", *ids],
        [[c, *[len(r["permission_categories"].get(c, [])) or "-" for r in reps]] for c in cats]))
    flags = ["has_launcher_activity", "boot_receiver", "sms_received_receiver",
             "call_state_or_outgoing_receiver", "overlay_permission"]
    lists = ["accessibility_service", "notification_listener", "device_admin_receiver"]
    rows = [[f, *["yes" if r["indicators"][f] else "no" for r in reps]] for f in flags]
    rows += [[f, *[len(r["indicators"][f]) or "no" for r in reps]] for f in lists]
    rows += [["exported_components (effective, incl. default for intent-filters)", *[r["indicators"]["exported_components"] for r in reps]]]
    rows += [["exported_components (explicit android:exported=true)",
              *[r["indicators"].get("exported_components_explicit", "n/a") for r in reps]]]
    parts.append("## Manifest indicators\n" + table(["indicator", *ids], rows))
    parts.append("## Other platform permissions (not in the categories above)\n" + table(
        ["", *ids],
        [["permissions", *[", ".join(p.rsplit(".", 1)[-1] for p in r.get("uncategorized_platform_permissions", [])) or "-"
                           for r in reps]]]))
    parts.append("## Components (count)\n" + table(
        ["type", *ids],
        [[k, *[len(r["components"][k]) for r in reps]] for k in ("activity", "service", "receiver", "provider")]))
    pair_rows = [[f"{a['_id']} vs {b['_id']}", f"{jaccard(a['permissions'], b['permissions']):.2f}"]
                 for a, b in itertools.combinations(reps, 2)]
    parts.append("## Permission-set similarity (Jaccard)\n" + table(["pair", "similarity"], pair_rows))
    return "\n\n".join(parts) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outdir")
    ap.add_argument("-o", "--output", default=None)
    args = ap.parse_args()
    md = build(load(args.outdir))
    target = Path(args.output or Path(args.outdir) / "comparison.md")
    target.write_text(md)
    print(md)
    print(f"[+] written to {target}")


if __name__ == "__main__":
    main()
