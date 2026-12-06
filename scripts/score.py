#!/usr/bin/env python3
"""Score CW Skimmer telnet spots vs truth (same口径 as pileup/score2.py):
hits = extracted ∩ truth; 疑假 = extracted not in truth and not in SCP.
Usage: score.py <spots.log> <truth.txt> <MASTER.SCP>
Truth file format: first line count, second line space-separated callsigns
(any whitespace-separated tokens matching the callsign regex are used).
"""
import re, sys, pathlib

CALL_RE = re.compile(r"\b(?:[A-Z]{1,2}|[0-9][A-Z]{1,2}|[A-Z][0-9])[0-9][A-Z]{1,3}(?:/[A-Z0-9]{1,4})?\b")

def extract(text):
    return sorted(set(m.group(0).split("/")[0] for m in CALL_RE.finditer(text.upper())))

def main():
    log = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore")
    truth_text = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8", errors="ignore")
    truth = extract(truth_text)
    scp = set()
    for line in open(sys.argv[3], encoding="utf-8", errors="ignore"):
        c = line.strip().upper()
        if c:
            scp.add(c)
    spot_lines = [l for l in log.splitlines() if "DX de" in l]
    print(f"spot lines: {len(spot_lines)}")
    calls = [c for c in extract("\n".join(spot_lines)) if c != "BD7BM"]
    tset = set(truth)
    hit = [c for c in calls if c in tset]
    extra = [c for c in calls if c not in tset]
    extra_scp = [c for c in extra if c in scp]
    extra_bad = [c for c in extra if c not in scp]
    print(f"提取 {len(calls)} | 命中 {len(hit)}/{len(truth)}: {' '.join(hit)}")
    print(f"    疑真(SCP有): {len(extra_scp)} {' '.join(extra_scp) or '-'}")
    print(f"    疑假(SCP无): {len(extra_bad)} {' '.join(extra_bad) or '-'}")

if __name__ == "__main__":
    main()
