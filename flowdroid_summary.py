
import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

SIG = re.compile(r"<([\w$.]+): ([\w$.\[\]]+) ([\w$<>]+)\(([^)]*)\)>")


def api_of(statement):
    found = SIG.findall(statement or "")
    return f"{found[-1][0]}.{found[-1][2]}" if found else (statement or "")[:80]


def summarize(xml_path, sink_regex=None, source_regex=None):
    root = ET.parse(xml_path).getroot()
    pairs, pairs_raw, methods = Counter(), Counter(), defaultdict(set)
    seen = set()
    total = 0
    all_flows = 0
    sink_re = re.compile(sink_regex) if sink_regex else None
    source_re = re.compile(source_regex) if source_regex else None
    for res in root.iter("Result"):
        sink = res.find("Sink")
        if sink is None:
            continue
        sink_api = api_of(sink.get("Statement"))
        for src in res.iter("Source"):
            src_api = api_of(src.get("Statement"))
            all_flows += 1
            if sink_re and not sink_re.search(sink_api):
                continue
            if source_re and not source_re.search(src_api):
                continue
            total += 1
            key = (src_api, sink_api)
            pairs_raw[key] += 1
            ident = (src.get("Statement"), src.get("Method"), sink.get("Statement"), sink.get("Method"))
            if ident in seen:        
                continue
            seen.add(ident)
            pairs[key] += 1
            methods[key].add(sink.get("Method") or "")
    return {
        "file": Path(xml_path).name,
        "flows_all_reported_by_flowdroid": all_flows,
        "filters": {"sink_regex": sink_regex, "source_regex": source_regex},
        "flows_total": total,                
        "flows_distinct": len(seen),         
        "unique_pairs": len(pairs),
        "pairs": [{"source": s, "sink": k, "count": n, "count_raw": pairs_raw[(s, k)],
                   "enclosing_methods_sample": sorted(methods[(s, k)])[:3]}
                  for (s, k), n in pairs.most_common()],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xml")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--sink-regex", default=None)
    ap.add_argument("--source-regex", default=None)
    args = ap.parse_args()
    s = summarize(args.xml, args.sink_regex, args.source_regex)
    text = json.dumps(s, indent=2)
    if args.out:
        Path(args.out).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
